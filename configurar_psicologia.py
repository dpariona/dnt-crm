import os
import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from apps.tenancy.models import Empresa
from apps.accounts.models import Usuario, Membresia
from apps.catalog.models import Categoria, Producto
from apps.assistant.models import Intencion

empresa = Empresa.objects.get(slug="demo-psicologia")
empresa.estado = "activa"
empresa.save()

# Membresía
admin = Usuario.objects.filter(is_superuser=True).first()
Membresia.objects.update_or_create(
    usuario=admin, empresa=empresa,
    defaults={"rol": "admin_empresa", "activa": True},
)

# Catálogo
cat_clinica, _ = Categoria.all_objects.update_or_create(
    empresa=empresa, nombre="Psicología clínica", defaults={"activa": True}
)
cat_pareja, _ = Categoria.all_objects.update_or_create(
    empresa=empresa, nombre="Terapia de pareja", defaults={"activa": True}
)

servicios = [
    (cat_clinica, "Terapia individual", 80.00, "Sesión de 50 minutos"),
    (cat_clinica, "Evaluación psicológica", 120.00, "Informe incluido"),
    (cat_pareja, "Terapia de pareja", 100.00, "Sesión conjunta"),
]
for cat, nombre, precio, desc in servicios:
    Producto.all_objects.update_or_create(
        empresa=empresa, nombre=nombre,
        defaults={"categoria": cat, "tipo": "servicio", "precio": precio, "activo": True, "descripcion": desc},
    )

# Intenciones
intenciones = [
    ("Saludo", "hola, buenas, buenos dias, buenas tardes, buenas noches", "¡Hola! Bienvenido a {empresa}. ¿En qué puedo ayudarte?", "texto", 5),
    ("Consulta de catálogo", "precio, precios, cuanto cuesta, costo, tarifa, catalogo, servicios, productos", "Estos son nuestros servicios:\n{catalogo}", "catalogo", 20),
    ("Agendar cita", "cita, agendar, reservar, turno, hora, llamar, contactar", "¡Claro! Vamos a agendar tu cita en {empresa}.", "capturar_cita", 40),
    ("Hablar con asesor", "asesor, humano, persona, atencion, soporte", "Entendido. Un asesor de {empresa} te contactará pronto.", "derivar_humano", 30),
]
for nombre, palabras, resp, tipo, prio in intenciones:
    Intencion.all_objects.update_or_create(
        empresa=empresa, nombre=nombre,
        defaults={"palabras_clave": palabras, "respuesta": resp, "tipo_accion": tipo, "prioridad": prio, "activa": True},
    )

print("✅ Demo Psicología configurada correctamente.")