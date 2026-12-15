import os
import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from apps.tenancy.models import Empresa
from apps.assistant.models import Intencion

empresa = Empresa.objects.get(slug="demo-sac")

intenciones_data = [
    {
        "nombre": "Saludo",
        "palabras_clave": "hola, buenas, buenos dias, buenas tardes, buenas noches, saludos",
        "respuesta": "¡Hola! Bienvenido a {empresa}. ¿En qué puedo ayudarte hoy?",
        "tipo_accion": Intencion.TipoAccion.TEXTO,
        "prioridad": 5,
    },
    {
        "nombre": "Consulta de catálogo",
        "palabras_clave": "precio, precios, cuanto cuesta, cuanto vale, costo, tarifa, catalogo, servicios, productos, ofrecen",
        "respuesta": "Estos son nuestros productos y servicios disponibles:\n{catalogo}",
        "tipo_accion": Intencion.TipoAccion.CATALOGO,
        "prioridad": 20,
    },
    {
        "nombre": "Hablar con asesor",
        "palabras_clave": "asesor, humano, persona, hablar con alguien, atencion, soporte",
        "respuesta": "Entendido. Un asesor de {empresa} se pondrá en contacto contigo a la brevedad.",
        "tipo_accion": Intencion.TipoAccion.DERIVAR_HUMANO,
        "prioridad": 30,
    },
]

for data in intenciones_data:
    obj, created = Intencion.all_objects.update_or_create(
        empresa=empresa,
        nombre=data["nombre"],
        defaults={
            "palabras_clave": data["palabras_clave"],
            "respuesta": data["respuesta"],
            "tipo_accion": data["tipo_accion"],
            "prioridad": data["prioridad"],
            "activa": True,
        },
    )
    print(("Creada:" if created else "Actualizada:"), obj.nombre)

print("Listo. Total intenciones para", empresa.nombre, ":", Intencion.all_objects.filter(empresa=empresa).count())