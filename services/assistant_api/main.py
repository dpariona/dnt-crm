import os
import sys
import re
import unicodedata
from pathlib import Path
from datetime import datetime, timedelta, time as dt_time
from difflib import SequenceMatcher
from urllib.parse import quote
from typing import List, Optional, Dict, Any

BASE_DIR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BASE_DIR))

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

import django
django.setup()

from django.utils import timezone
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from apps.tenancy.models import Empresa
from apps.tenancy.context import set_current_empresa_id
from apps.assistant.models import (
    Intencion,
    Conversacion,
    Mensaje,
    PreguntaFrecuente,
    TareaAsistente,
)
from apps.catalog.models import Producto, Categoria
from apps.crm.models import Prospecto, Cita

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
    opciones: List[str] = []
    whatsapp_url: Optional[str] = None


def normalizar(texto: str) -> str:
    texto = texto.lower().strip()
    texto = "".join(
        c for c in unicodedata.normalize("NFD", texto)
        if unicodedata.category(c) != "Mn"
    )
    return re.sub(r"\s+", " ", texto)


def normalizar_telefono(tel: str) -> str:
    return re.sub(r"\D", "", tel or "")


def construir_whatsapp_url(telefono: str, mensaje: str) -> Optional[str]:
    digitos = normalizar_telefono(telefono)
    if len(digitos) < 6:
        return None
    # Si es número peruano de 9 dígitos, agregamos código de país 51
    if len(digitos) == 9 and not digitos.startswith("51"):
        digitos = "51" + digitos
    return f"https://wa.me/{digitos}?text={quote(mensaje)}"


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
    if aciertos == 0:
        return 0.0
    base = min(len(palabras), 4)
    return min(1.0, aciertos / max(1, base))


def similitud_texto(a: str, b: str) -> float:
    if not a or not b:
        return 0.0
    a_n, b_n = normalizar(a), normalizar(b)
    seq = SequenceMatcher(None, a_n, b_n).ratio()
    tokens_a = set(a_n.split())
    tokens_b = set(b_n.split())
    union = tokens_a | tokens_b
    jaccard = (len(tokens_a & tokens_b) / len(union)) if union else 0.0
    return max(seq, jaccard)


def icono_producto(p) -> str:
    if getattr(p, "icono", ""):
        return p.icono
    return "🛠️" if p.tipo == "servicio" else "📦"


def texto_catalogo(categoria=None) -> str:
    qs = (
        Producto.objects.filter(activo=True)
        .select_related("categoria")
        .order_by("categoria__nombre", "nombre")
    )
    if categoria is not None:
        qs = qs.filter(categoria=categoria)

    if not qs.exists():
        return "Por el momento no tenemos productos ni servicios activos en esta categoría."

    lineas = []
    for p in qs:
        cat = f" [{p.categoria.nombre}]" if p.categoria else ""
        lineas.append(f"{icono_producto(p)} {p.nombre}{cat}: S/ {p.precio:.2f}")
    return "\n".join(lineas)


def categorias_disponibles():
    return list(Categoria.objects.filter(activa=True).order_by("nombre"))


def guardar_mensaje(empresa, conv, remitente, contenido, intencion="", confianza=None):
    return Mensaje.all_objects.create(
        empresa=empresa,
        conversacion=conv,
        remitente=remitente,
        contenido=contenido,
        intencion_detectada=intencion or "",
        confianza=confianza,
    )


def obtener_o_crear_prospecto(empresa, nombre, telefono, etapa, monto=0):
    tel_norm = normalizar_telefono(telefono)
    prospecto = None
    if tel_norm:
        for p in Prospecto.all_objects.filter(empresa=empresa).exclude(telefono=""):
            if normalizar_telefono(p.telefono) == tel_norm:
                prospecto = p
                break

    orden = ["nuevo", "contactado", "calificado", "propuesta", "ganado", "perdido"]

    if prospecto:
        if nombre:
            prospecto.nombre = nombre
        if telefono:
            prospecto.telefono = telefono
        if etapa in orden and prospecto.etapa in orden:
            if orden.index(etapa) > orden.index(prospecto.etapa):
                prospecto.etapa = etapa
        elif etapa:
            prospecto.etapa = etapa
        if monto:
            prospecto.monto_estimado = monto
        prospecto.save()
        return prospecto, False

    prospecto = Prospecto.all_objects.create(
        empresa=empresa,
        nombre=nombre or "Contacto Chat",
        telefono=telefono or "",
        etapa=etapa,
        monto_estimado=monto or 0,
    )
    return prospecto, True


def parsear_fecha(texto: str):
    t = normalizar(texto)
    hoy = timezone.localdate()

    if "pasado manana" in t:
        return hoy + timedelta(days=2)
    if "manana" in t:
        return hoy + timedelta(days=1)
    if t == "hoy" or "hoy" in t.split():
        return hoy

    dias_semana = {
        "lunes": 0, "martes": 1, "miercoles": 2, "jueves": 3,
        "viernes": 4, "sabado": 5, "domingo": 6,
    }
    for nombre, idx in dias_semana.items():
        if nombre in t:
            delta = (idx - hoy.weekday()) % 7
            if delta == 0:
                delta = 7
            return hoy + timedelta(days=delta)

    for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y"):
        try:
            return datetime.strptime(texto.strip(), fmt).date()
        except ValueError:
            continue
    return None


def slots_disponibles(empresa, fecha) -> List[datetime]:
    bloques = []
    horas = [(9, 0), (9, 30), (10, 0), (10, 30), (11, 0), (11, 30),
             (15, 0), (15, 30), (16, 0), (16, 30), (17, 0), (17, 30)]
    tz = timezone.get_current_timezone()

    citas_existentes = Cita.all_objects.filter(
        empresa=empresa,
        fecha_hora_inicio__date=fecha,
        estado__in=[Cita.Estado.PENDIENTE, Cita.Estado.CONFIRMADA],
    )

    for h, m in horas:
        inicio = timezone.make_aware(datetime.combine(fecha, dt_time(h, m)), tz)
        if inicio <= timezone.now():
            continue
        fin = inicio + timedelta(minutes=30)
        solapa = False
        for c in citas_existentes:
            if inicio < c.fecha_hora_fin and fin > c.fecha_hora_inicio:
                solapa = True
                break
        if not solapa:
            bloques.append(inicio)
    return bloques


def buscar_producto(texto: str, productos):
    t_norm = normalizar(texto)
    lista = list(productos)
    if t_norm.isdigit():
        idx = int(t_norm) - 1
        if 0 <= idx < len(lista):
            return lista[idx]
    for p in lista:
        nombre_norm = normalizar(p.nombre)
        if nombre_norm in t_norm or t_norm in nombre_norm:
            return p
    tokens = set(t_norm.split())
    mejor = None
    mejor_score = 0
    for p in lista:
        p_tokens = set(normalizar(p.nombre).split())
        score = len(tokens & p_tokens)
        if score > mejor_score:
            mejor_score = score
            mejor = p
    return mejor if mejor_score > 0 else None


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/assistant/landing/{empresa_slug}")
def landing_info(empresa_slug: str):
    empresa = Empresa.objects.filter(
        slug=empresa_slug, estado__in=["activa", "prueba"]
    ).first()
    if not empresa:
        raise HTTPException(status_code=404, detail="Empresa no encontrada")

    set_current_empresa_id(empresa.id)
    productos = (
        Producto.objects.filter(activo=True)
        .select_related("categoria")
        .order_by("categoria__nombre", "nombre")
    )
    categorias = categorias_disponibles()

    data_productos = [
        {
            "id": p.id,
            "tipo": p.tipo,
            "nombre": p.nombre,
            "descripcion": p.descripcion,
            "precio": str(p.precio),
            "categoria": p.categoria.nombre if p.categoria else None,
            "icono": icono_producto(p),
        }
        for p in productos
    ]

    return {
        "empresa": {
            "nombre": empresa.nombre,
            "slug": empresa.slug,
            "descripcion": empresa.descripcion or "Catálogo de productos y servicios con atención personalizada.",
            "telefono": empresa.telefono or "",
            "email": empresa.email_contacto or "",
        },
        "categorias": [{"id": c.id, "nombre": c.nombre} for c in categorias],
        "productos": data_productos,
    }


@app.post("/assistant/chat", response_model=ChatResponse)
def chat(req: ChatRequest):
    empresa = Empresa.objects.filter(
        slug=req.empresa_slug, estado__in=["activa", "prueba"]
    ).first()
    if not empresa:
        raise HTTPException(status_code=404, detail="Empresa no encontrada o inactiva")

    set_current_empresa_id(empresa.id)

    conv, _ = Conversacion.all_objects.get_or_create(
        empresa=empresa,
        sesion_id=req.sesion_id,
        defaults={"canal": req.canal},
    )

    guardar_mensaje(empresa, conv, "usuario", req.mensaje)
    mensaje_norm = normalizar(req.mensaje)
    productos = Producto.objects.filter(activo=True).order_by("nombre")

    # ============================================================
    # COMANDOS UNIVERSALES
    # ============================================================
    if mensaje_norm in {"ver catalogo", "catalogo", "precios", "ver servicios"}:
        conv.estado_actual = ""
        conv.datos_temporales = {}
        conv.save()
        cats = categorias_disponibles()
        if not cats:
            resp = f"Este es el catálogo de {empresa.nombre}:\n\n{texto_catalogo()}"
            opciones = ["Agendar cita", "Hablar con asesor"]
        else:
            resp = (
                f"Estos son los productos y servicios de {empresa.nombre}. "
                "Elige una categoría para ver sus productos o 'Ver todos' para ver el catálogo completo:"
            )
            opciones = ["Ver todos"] + [c.nombre for c in cats][:6]
        guardar_mensaje(empresa, conv, "bot", resp, intencion="Consulta de catálogo", confianza=1.0)
        return ChatResponse(
            respuesta=resp,
            intencion="Consulta de catálogo",
            confianza=1.0,
            opciones=opciones,
        )

    if not conv.estado_actual:
        if mensaje_norm in {"ver todos", "todos", "todos los servicios", "todo el catalogo", "ver todo"}:
            resp = f"Catálogo completo de {empresa.nombre}:\n\n{texto_catalogo()}"
            guardar_mensaje(empresa, conv, "bot", resp, intencion="Consulta de catálogo (todos)", confianza=1.0)
            return ChatResponse(
                respuesta=resp,
                intencion="Consulta de catálogo (todos)",
                confianza=1.0,
                opciones=["Agendar cita", "Hablar con asesor"],
            )

        for c in categorias_disponibles():
            if normalizar(c.nombre) == mensaje_norm or normalizar(c.nombre) in mensaje_norm:
                resp = f"Productos y servicios de {c.nombre}:\n\n{texto_catalogo(categoria=c)}"
                guardar_mensaje(empresa, conv, "bot", resp, intencion=f"Consulta de catálogo ({c.nombre})", confianza=1.0)
                return ChatResponse(
                    respuesta=resp,
                    intencion=f"Consulta de catálogo ({c.nombre})",
                    confianza=1.0,
                    opciones=["Ver todos", "Agendar cita", "Hablar con asesor"],
                )

    if mensaje_norm in {"hablar con asesor", "asesor", "hablar con alguien", "atencion humana"}:
        conv.estado_actual = "asesor_nombre"
        conv.datos_temporales = {"motivo_inicial": req.mensaje}
        conv.save()
        resp = "Claro. Para que un asesor te contacte, ¿cuál es tu nombre completo?"
        guardar_mensaje(empresa, conv, "bot", resp, intencion="Solicitud de asesor", confianza=1.0)
        return ChatResponse(
            respuesta=resp,
            intencion="Solicitud de asesor",
            confianza=1.0,
        )

    if mensaje_norm in {"agendar cita", "agendar", "quiero una cita", "reservar cita"}:
        if not productos.exists():
            resp = "Aún no tenemos servicios cargados en el catálogo para agendar."
            guardar_mensaje(empresa, conv, "bot", resp, intencion="Agendar cita")
            return ChatResponse(respuesta=resp, intencion="Agendar cita", confianza=1.0)
        conv.estado_actual = "cita_servicio"
        conv.datos_temporales = {}
        conv.save()
        opciones = [p.nombre for p in productos][:6]
        resp = f"¡Claro! Vamos a registrar tu solicitud en {empresa.nombre}.\n¿Qué servicio te interesa? Elige una opción:"
        guardar_mensaje(empresa, conv, "bot", resp, intencion="Agendar cita", confianza=1.0)
        return ChatResponse(respuesta=resp, intencion="Agendar cita", confianza=1.0, opciones=opciones)

    # ============================================================
    # FLUJOS GUIADOS
    # ============================================================
    if conv.estado_actual:
        if mensaje_norm in {"cancelar", "salir", "olvidalo", "no gracias"}:
            conv.estado_actual = ""
            conv.datos_temporales = {}
            conv.save()
            resp = "He cancelado el proceso. ¿En qué más puedo ayudarte?"
            guardar_mensaje(empresa, conv, "bot", resp, intencion="Captura cancelada")
            return ChatResponse(
                respuesta=resp,
                intencion="Captura cancelada",
                confianza=1.0,
                opciones=["Ver catálogo", "Agendar cita", "Hablar con asesor"],
            )

        datos: Dict[str, Any] = dict(conv.datos_temporales or {})

        # Flujo asesor
        if conv.estado_actual == "asesor_nombre":
            if len(req.mensaje.strip()) < 2:
                resp = "Por favor escribe tu nombre completo."
                return ChatResponse(respuesta=resp, intencion="Nombre inválido", confianza=0.5)
            datos["nombre"] = req.mensaje.strip()
            conv.datos_temporales = datos
            conv.estado_actual = "asesor_telefono"
            conv.save()
            resp = f"Gracias, {datos['nombre']}. ¿Cuál es tu número de celular o WhatsApp?"
            guardar_mensaje(empresa, conv, "bot", resp, intencion="Capturando teléfono asesor")
            return ChatResponse(respuesta=resp, intencion="Capturando teléfono asesor", confianza=1.0)

        if conv.estado_actual == "asesor_telefono":
            tel = re.sub(r"\D", "", req.mensaje)
            if len(tel) < 6:
                resp = "El número parece incompleto. Escribe tu celular (ej. 987654321)."
                return ChatResponse(respuesta=resp, intencion="Teléfono inválido", confianza=0.5)
            datos["telefono"] = req.mensaje.strip()

            obtener_o_crear_prospecto(
                empresa,
                datos.get("nombre"),
                datos.get("telefono"),
                Prospecto.Etapa.CONTACTADO,
            )
            TareaAsistente.all_objects.create(
                empresa=empresa,
                tipo=TareaAsistente.Tipo.DERIVACION,
                titulo=f"Solicitud de asesor: {datos.get('nombre', '')}",
                descripcion=(
                    f"Cliente solicitó asesor desde chat ({conv.sesion_id}). "
                    f"Nombre: {datos.get('nombre')} | Teléfono: {datos.get('telefono')} | "
                    f"Motivo inicial: {datos.get('motivo_inicial', '')}"
                ),
                conversacion=conv,
            )
            conv.contacto_nombre = datos.get("nombre", "")
            conv.contacto_telefono = datos.get("telefono", "")
            conv.estado_actual = ""
            conv.datos_temporales = {}
            conv.save()

            resp = (
                f"Listo, {datos['nombre']}. He registrado tu solicitud y un asesor de "
                f"{empresa.nombre} te contactará al {datos['telefono']} a la brevedad."
            )
            guardar_mensaje(empresa, conv, "bot", resp, intencion="Asesor solicitado", confianza=1.0)
            return ChatResponse(
                respuesta=resp,
                intencion="Asesor solicitado",
                confianza=1.0,
                derivar_humano=True,
                opciones=["Ver catálogo", "Agendar cita"],
            )

        # Flujo cita
        if conv.estado_actual == "cita_servicio":
            prod = buscar_producto(req.mensaje, productos)
            if not prod:
                opciones = [p.nombre for p in productos][:6]
                resp = "No identifiqué ese servicio. Elige uno de la lista:"
                guardar_mensaje(empresa, conv, "bot", resp, intencion="Servicio no encontrado")
                return ChatResponse(respuesta=resp, intencion="Servicio no encontrado", confianza=0.5, opciones=opciones)
            datos["servicio_id"] = prod.id
            datos["servicio_nombre"] = prod.nombre
            datos["precio"] = float(prod.precio)
            conv.datos_temporales = datos
            conv.estado_actual = "cita_fecha"
            conv.save()
            opciones = ["Mañana", "Pasado mañana", "Lunes", "Martes", "Miércoles", "Jueves", "Viernes"]
            resp = f"Excelente, servicio: {prod.nombre} (S/ {prod.precio:.2f}). ¿Para qué fecha deseas la cita?"
            guardar_mensaje(empresa, conv, "bot", resp, intencion="Capturando fecha")
            return ChatResponse(respuesta=resp, intencion="Capturando fecha", confianza=1.0, opciones=opciones)

        if conv.estado_actual == "cita_fecha":
            fecha = parsear_fecha(req.mensaje)
            if not fecha:
                resp = "No entendí la fecha. Escribe por ejemplo: 'Mañana', 'Lunes' o '2026-12-30'."
                guardar_mensaje(empresa, conv, "bot", resp, intencion="Fecha inválida")
                return ChatResponse(respuesta=resp, intencion="Fecha inválida", confianza=0.5,
                                    opciones=["Mañana", "Pasado mañana", "Lunes", "Martes"])
            slots = slots_disponibles(empresa, fecha)
            if not slots:
                resp = "No hay horarios disponibles para esa fecha. Prueba con otro día."
                guardar_mensaje(empresa, conv, "bot", resp, intencion="Sin horarios")
                return ChatResponse(respuesta=resp, intencion="Sin horarios", confianza=1.0,
                                    opciones=["Mañana", "Pasado mañana", "Lunes", "Martes"])
            datos["fecha"] = fecha.isoformat()
            datos["slots"] = [s.isoformat() for s in slots]
            conv.datos_temporales = datos
            conv.estado_actual = "cita_hora"
            conv.save()
            opciones = [s.strftime("%H:%M") for s in slots][:6]
            resp = f"Horarios disponibles para el {fecha.strftime('%d/%m/%Y')}: elige uno:"
            guardar_mensaje(empresa, conv, "bot", resp, intencion="Capturando hora")
            return ChatResponse(respuesta=resp, intencion="Capturando hora", confianza=1.0, opciones=opciones)

        if conv.estado_actual == "cita_hora":
            slots_iso = datos.get("slots", [])
            elegido = None
            m = re.search(r"(\d{1,2}:\d{2})", req.mensaje)
            if m:
                hora_txt = m.group(1).zfill(5)
                for iso in slots_iso:
                    dt = datetime.fromisoformat(iso)
                    if dt.strftime("%H:%M") == hora_txt:
                        elegido = iso
                        break
            elif mensaje_norm.isdigit():
                idx = int(mensaje_norm) - 1
                if 0 <= idx < len(slots_iso):
                    elegido = slots_iso[idx]
            if not elegido:
                opciones = [datetime.fromisoformat(i).strftime("%H:%M") for i in slots_iso][:6]
                resp = "Elige uno de los horarios disponibles:"
                guardar_mensaje(empresa, conv, "bot", resp, intencion="Hora inválida")
                return ChatResponse(respuesta=resp, intencion="Hora inválida", confianza=0.5, opciones=opciones)
            datos["inicio_iso"] = elegido
            dt_ini = datetime.fromisoformat(elegido)
            datos["fin_iso"] = (dt_ini + timedelta(minutes=30)).isoformat()
            conv.datos_temporales = datos
            conv.estado_actual = "cita_nombre"
            conv.save()
            resp = f"Perfecto, {dt_ini.strftime('%d/%m/%Y %H:%M')}. ¿Cuál es tu nombre completo?"
            guardar_mensaje(empresa, conv, "bot", resp, intencion="Capturando nombre")
            return ChatResponse(respuesta=resp, intencion="Capturando nombre", confianza=1.0)

        if conv.estado_actual == "cita_nombre":
            if len(req.mensaje.strip()) < 2:
                resp = "Por favor escribe tu nombre completo."
                return ChatResponse(respuesta=resp, intencion="Nombre inválido", confianza=0.5)
            datos["nombre"] = req.mensaje.strip()
            conv.datos_temporales = datos
            conv.estado_actual = "cita_telefono"
            conv.save()
            resp = "Gracias. ¿Cuál es tu número de teléfono o WhatsApp?"
            guardar_mensaje(empresa, conv, "bot", resp, intencion="Capturando teléfono")
            return ChatResponse(respuesta=resp, intencion="Capturando teléfono", confianza=1.0)

        if conv.estado_actual == "cita_telefono":
            tel = re.sub(r"\D", "", req.mensaje)
            if len(tel) < 6:
                resp = "El número parece incompleto. Escribe tu teléfono (ej. 987654321)."
                return ChatResponse(respuesta=resp, intencion="Teléfono inválido", confianza=0.5)
            datos["telefono"] = req.mensaje.strip()
            conv.datos_temporales = datos
            conv.estado_actual = "cita_confirmar"
            conv.save()
            dt_ini = datetime.fromisoformat(datos["inicio_iso"])
            resp = (
                f"Revisa tus datos:\n"
                f"• Servicio: {datos['servicio_nombre']}\n"
                f"• Fecha y hora: {dt_ini.strftime('%d/%m/%Y %H:%M')}\n"
                f"• Nombre: {datos['nombre']}\n"
                f"• Teléfono: {datos['telefono']}\n\n"
                f"¿Confirmas la reserva?"
            )
            guardar_mensaje(empresa, conv, "bot", resp, intencion="Confirmando cita")
            return ChatResponse(respuesta=resp, intencion="Confirmando cita", confianza=1.0,
                                opciones=["Sí, confirmar", "No, cancelar"])

        if conv.estado_actual == "cita_confirmar":
            if mensaje_norm.startswith(("si", "sí", "confirm", "ok", "de acuerdo", "dale")):
                inicio = datetime.fromisoformat(datos["inicio_iso"])
                fin = datetime.fromisoformat(datos["fin_iso"])
                prospecto, _ = obtener_o_crear_prospecto(
                    empresa,
                    datos.get("nombre"),
                    datos.get("telefono"),
                    Prospecto.Etapa.CALIFICADO,
                    datos.get("precio", 0),
                )
                Cita.all_objects.create(
                    empresa=empresa,
                    titulo=f"{datos.get('servicio_nombre', 'Cita')} - {datos.get('nombre', '')}",
                    fecha_hora_inicio=inicio,
                    fecha_hora_fin=fin,
                    estado=Cita.Estado.CONFIRMADA,
                    notas=f"Reservada desde chat ({conv.sesion_id}). Tel: {datos.get('telefono', '')}",
                    prospecto=prospecto,
                )
                TareaAsistente.all_objects.create(
                    empresa=empresa,
                    tipo=TareaAsistente.Tipo.CITA,
                    titulo=f"Cita confirmada: {datos.get('servicio_nombre', 'Servicio')} - {datos.get('nombre', '')}",
                    descripcion=(
                        f"Cliente: {datos.get('nombre')} | Tel: {datos.get('telefono')} | "
                        f"Inicio: {inicio.isoformat()} | Servicio: {datos.get('servicio_nombre')}"
                    ),
                    conversacion=conv,
                )
                conv.contacto_nombre = datos.get("nombre", "")
                conv.contacto_telefono = datos.get("telefono", "")
                conv.estado_actual = ""
                conv.datos_temporales = {}
                conv.save()

                resp = (
                    f"✅ ¡Cita confirmada, {datos['nombre']}! Te esperamos el "
                    f"{inicio.strftime('%d/%m/%Y')} a las {inicio.strftime('%H:%M')} "
                    f"para {datos['servicio_nombre']}."
                )
                wa_texto = (
                    f"¡Hola {datos['nombre']}! Confirmamos tu cita en {empresa.nombre} "
                    f"para el {inicio.strftime('%d/%m/%Y')} a las {inicio.strftime('%H:%M')} "
                    f"para {datos['servicio_nombre']}. ¡Te esperamos!"
                )
                whatsapp_url = construir_whatsapp_url(datos.get("telefono", ""), wa_texto)

                guardar_mensaje(empresa, conv, "bot", resp, intencion="Cita confirmada", confianza=1.0)
                return ChatResponse(
                    respuesta=resp,
                    intencion="Cita confirmada",
                    confianza=1.0,
                    opciones=["Ver catálogo", "Hablar con asesor"],
                    whatsapp_url=whatsapp_url,
                )
            else:
                conv.estado_actual = ""
                conv.datos_temporales = {}
                conv.save()
                resp = "Entendido, cancelé la reserva. ¿Deseas agendar en otro horario?"
                guardar_mensaje(empresa, conv, "bot", resp, intencion="Reserva cancelada")
                return ChatResponse(respuesta=resp, intencion="Reserva cancelada", confianza=1.0,
                                    opciones=["Agendar cita", "Ver catálogo"])

    # ============================================================
    # FAQ
    # ============================================================
    faqs = PreguntaFrecuente.objects.filter(activa=True).order_by("-prioridad")
    mejor_faq = None
    mejor_faq_score = 0.0
    for faq in faqs:
        score_kw = calcular_confianza(mensaje_norm, faq.lista_palabras())
        score_sim = similitud_texto(req.mensaje, faq.pregunta) * 0.7
        score = max(score_kw, score_sim)
        if score > mejor_faq_score:
            mejor_faq_score = score
            mejor_faq = faq

    if mejor_faq and mejor_faq_score >= 0.45:
        resp = mejor_faq.respuesta
        guardar_mensaje(
            empresa, conv, "bot", resp,
            intencion=f"FAQ: {mejor_faq.pregunta}",
            confianza=round(mejor_faq_score, 2),
        )
        return ChatResponse(
            respuesta=resp,
            intencion=f"FAQ: {mejor_faq.pregunta}",
            confianza=round(mejor_faq_score, 2),
            opciones=["Ver catálogo", "Agendar cita", "Hablar con asesor"],
        )

    # ============================================================
    # INTENCIONES
    # ============================================================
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
        resp = (
            f"Hola, soy el asistente virtual de {empresa.nombre}. "
            "Puedo mostrarte nuestro catálogo, agendar una cita o derivarte con un asesor."
        )
        guardar_mensaje(empresa, conv, "bot", resp, confianza=mejor_score)
        return ChatResponse(
            respuesta=resp,
            confianza=mejor_score,
            opciones=["Ver catálogo", "Agendar cita", "Hablar con asesor"],
        )

    derivar = False
    catalogo_txt = texto_catalogo() if mejor.tipo_accion == Intencion.TipoAccion.CATALOGO else ""

    if mejor.tipo_accion == Intencion.TipoAccion.CAPTURAR_CITA:
        if not productos.exists():
            resp = "Aún no tenemos servicios cargados en el catálogo para agendar. Un asesor te contactará."
            guardar_mensaje(empresa, conv, "bot", resp, intencion=mejor.nombre)
            return ChatResponse(respuesta=resp, intencion=mejor.nombre, confianza=1.0, derivar_humano=True)
        conv.estado_actual = "cita_servicio"
        conv.datos_temporales = {}
        conv.save()
        opciones = [p.nombre for p in productos][:6]
        resp = mejor.respuesta.format(empresa=empresa.nombre).strip()
        if "servicio" not in normalizar(resp):
            resp = resp + "\n¿Qué servicio te interesa? Elige una opción:"
        guardar_mensaje(empresa, conv, "bot", resp, intencion=mejor.nombre, confianza=round(mejor_score, 2))
        return ChatResponse(
            respuesta=resp,
            intencion=mejor.nombre,
            confianza=round(mejor_score, 2),
            opciones=opciones,
        )

    if mejor.tipo_accion == Intencion.TipoAccion.DERIVAR_HUMANO:
        conv.estado_actual = "asesor_nombre"
        conv.datos_temporales = {"motivo_inicial": req.mensaje}
        conv.save()
        resp = "Claro. Para que un asesor te contacte, ¿cuál es tu nombre completo?"
        guardar_mensaje(empresa, conv, "bot", resp, intencion=mejor.nombre, confianza=round(mejor_score, 2))
        return ChatResponse(respuesta=resp, intencion=mejor.nombre, confianza=round(mejor_score, 2))

    if mejor.tipo_accion == Intencion.TipoAccion.CATALOGO:
        opciones = ["Agendar cita", "Hablar con asesor"]
    else:
        opciones = ["Ver catálogo", "Agendar cita", "Hablar con asesor"]

    resp = mejor.respuesta.format(empresa=empresa.nombre, catalogo=catalogo_txt)
    guardar_mensaje(empresa, conv, "bot", resp, intencion=mejor.nombre, confianza=round(mejor_score, 2))

    return ChatResponse(
        respuesta=resp,
        intencion=mejor.nombre,
        confianza=round(mejor_score, 2),
        derivar_humano=derivar,
        opciones=opciones,
    )