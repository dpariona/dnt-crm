import os
import sys
import re
import unicodedata
from pathlib import Path
from typing import List, Optional

# Añadir la raíz del proyecto Django al PYTHONPATH
BASE_DIR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BASE_DIR))

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

import django
django.setup()

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from apps.tenancy.models import Empresa
from apps.tenancy.context import set_current_empresa_id
from apps.assistant.models import Intencion, Conversacion, Mensaje
from apps.catalog.models import Producto

app = FastAPI(title="DNT CRM AI - Motor Conversacional (Reglas)")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class ChatRequest(BaseModel):
    empresa_slug: str
    sesion_id: str
    mensaje: str
    canal: str = "web"


class ChatResponse(BaseModel):
    respuesta: str
    intencion: Optional[str] = None
    confianza: float = 0.0
    derivar_humano: bool = False


def normalizar(texto: str) -> str:
    texto = texto.lower().strip()
    texto = "".join(
        c for c in unicodedata.normalize("NFD", texto)
        if unicodedata.category(c) != "Mn"
    )
    return re.sub(r"\s+", " ", texto)


def calcular_confianza(mensaje_norm: str, palabras: List[str]) -> float:
    if not palabras:
        return 0.0
    tokens = set(mensaje_norm.split())
    aciertos = 0
    for p in palabras:
        p_norm = normalizar(p)
        if not p_norm:
            continue
        if " " in p_norm:
            if p_norm in mensaje_norm:
                aciertos += 1
        elif p_norm in tokens or p_norm in mensaje_norm:
            aciertos += 1
    return aciertos / len(palabras)


def texto_catalogo() -> str:
    productos = Producto.objects.filter(activo=True).order_by("nombre")
    if not productos.exists():
        return "Por el momento no tenemos productos ni servicios activos en el catálogo."
    lineas = []
    for p in productos:
        cat = f" [{p.categoria.nombre}]" if p.categoria else ""
        lineas.append(f"• {p.nombre}{cat}: S/ {p.precio:.2f}")
    return "\n".join(lineas)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/assistant/chat", response_model=ChatResponse)
def chat(req: ChatRequest):
    empresa = Empresa.objects.filter(slug=req.empresa_slug, estado="activa").first()
    if not empresa:
        raise HTTPException(status_code=404, detail="Empresa no encontrada o inactiva")

    set_current_empresa_id(empresa.id)

    conv, _ = Conversacion.all_objects.get_or_create(
        empresa=empresa,
        sesion_id=req.sesion_id,
        defaults={"canal": req.canal},
    )

    Mensaje.all_objects.create(
        empresa=empresa,
        conversacion=conv,
        remitente="usuario",
        contenido=req.mensaje,
    )

    mensaje_norm = normalizar(req.mensaje)
    intenciones = Intencion.objects.filter(activa=True).order_by("-prioridad")

    mejor = None
    mejor_score = 0.0
    UMBRAL = 0.2

    for intencion in intenciones:
        score = calcular_confianza(mensaje_norm, intencion.lista_palabras())
        if score > mejor_score:
            mejor_score = score
            mejor = intencion

    if not mejor or mejor_score < UMBRAL:
        respuesta = (
            f"Hola, soy el asistente virtual de {empresa.nombre}. "
            "No entendí tu consulta. Puedes preguntarme por precios, servicios o escribir 'asesor' para hablar con una persona."
        )
        Mensaje.all_objects.create(
            empresa=empresa,
            conversacion=conv,
            remitente="bot",
            contenido=respuesta,
            confianza=mejor_score,
        )
        return ChatResponse(respuesta=respuesta, confianza=mejor_score)

    derivar = False
    if mejor.tipo_accion == Intencion.TipoAccion.CATALOGO:
        respuesta = mejor.respuesta.format(
            empresa=empresa.nombre, catalogo=texto_catalogo()
        )
    elif mejor.tipo_accion == Intencion.TipoAccion.DERIVAR_HUMANO:
        derivar = True
        respuesta = mejor.respuesta.format(empresa=empresa.nombre)
    else:
        respuesta = mejor.respuesta.format(empresa=empresa.nombre)

    Mensaje.all_objects.create(
        empresa=empresa,
        conversacion=conv,
        remitente="bot",
        contenido=respuesta,
        intencion_detectada=mejor.nombre,
        confianza=round(mejor_score, 2),
    )

    return ChatResponse(
        respuesta=respuesta,
        intencion=mejor.nombre,
        confianza=round(mejor_score, 2),
        derivar_humano=derivar,
    )

@app.get("/assistant/landing/{empresa_slug}")
def landing_info(empresa_slug: str):
    empresa = Empresa.objects.filter(
        slug=empresa_slug, estado__in=["activa", "prueba"]
    ).first()
    if not empresa:
        raise HTTPException(status_code=404, detail="Empresa no encontrada")

    set_current_empresa_id(empresa.id)
    productos = Producto.objects.filter(activo=True).select_related("categoria").order_by("nombre")

    data_productos = [
        {
            "id": p.id,
            "tipo": p.tipo,
            "nombre": p.nombre,
            "descripcion": p.descripcion,
            "precio": str(p.precio),
            "categoria": p.categoria.nombre if p.categoria else None,
        }
        for p in productos
    ]

    return {
        "empresa": {"nombre": empresa.nombre, "slug": empresa.slug},
        "productos": data_productos,
    }