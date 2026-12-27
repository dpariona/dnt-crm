import os
import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from apps.tenancy.models import Empresa
from apps.accounts.models import Usuario, Membresia
from apps.crm.models import Cliente
from apps.catalog.models import Categoria, Producto
from apps.assistant.models import Intencion

empresa, _ = Empresa.objects.update_or_create(
    slug="demo-sac",
    defaults={
        "nombre": "Demo SAC",
        "estado": "activa",
        "email_contacto": "contacto@demo.pe",
    },
)

admin = Usuario.objects.filter(is_superuser=True).first()
if admin:
    Membresia.objects.update_or_create(
        usuario=admin,
        empresa=empresa,
        defaults={"rol": "admin_empresa", "activa": True},
    )

Cliente.all_objects.update_or_create(
    empresa=empresa,
    nombre="Empresa Inmobiliaria Beta",
    defaults={
        "documento": "20123456789",
        "email": "contacto@beta.com",
        "telefono": "999888777",
        "estado": "activo",
    },
)

cat_odonto, _ = Categoria.all_objects.update_or_create(
    empresa=empresa, nombre="Odontología general", defaults={"activa": True}
)
cat_estetica, _ = Categoria.all_objects.update_or_create(
    empresa=empresa, nombre="Estética dental", defaults={"activa": True}
)

productos = [
    (cat_odonto, "Evaluación dental.", 20.00),
    (cat_odonto, "Limpieza dental", 40.00),
    (cat_odonto, "Aplicación de flúor", 50.00),
    (cat_odonto, "Profilaxis", 50.00),
    (cat_estetica, "Blanqueamiento dental", 40.00),
    (cat_estetica, "Carillas dentales", 40.00),
]
for cat, nombre, precio in productos:
    Producto.all_objects.update_or_create(
        empresa=empresa,
        nombre=nombre,
        defaults={
            "categoria": cat,
            "tipo": "servicio",
            "precio": precio,
            "activo": True,
            "descripcion": nombre,
        },
    )

intenciones = [
    (
        "Saludo",
        "hola, buenas, buenos dias, buenas tardes, buenas noches, saludos",
        "¡Hola! Bienvenido a {empresa}. ¿En qué puedo ayudarte hoy?",
        "texto",
        5,
    ),
    (
        "Consulta de catálogo",
        "precio, precios, cuanto cuesta, cuanto vale, costo, tarifa, catalogo, servicios, productos, ofrecen",
        "Estos son nuestros productos y servicios disponibles:\n{catalogo}",
        "catalogo",
        20,
    ),
    (
        "Hablar con asesor",
        "asesor, humano, persona, hablar con alguien, atencion, soporte",
        "Entendido. Un asesor de {empresa} se pondrá en contacto contigo a la brevedad.",
        "derivar_humano",
        30,
    ),
]
for nombre, palabras, respuesta, tipo, prioridad in intenciones:
    Intencion.all_objects.update_or_create(
        empresa=empresa,
        nombre=nombre,
        defaults={
            "palabras_clave": palabras,
            "respuesta": respuesta,
            "tipo_accion": tipo,
            "prioridad": prioridad,
            "activa": True,
        },
    )

print("✅ Datos restaurados correctamente para Demo SAC.")