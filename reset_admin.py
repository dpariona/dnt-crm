import os
import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from apps.accounts.models import Usuario, Membresia
from apps.tenancy.models import Empresa

# 1. Crear o resetear el usuario admin
user, created = Usuario.objects.get_or_create(
    username="admin",
    defaults={"email": "dnt.hp1@gmail.com"},
)
user.email = "dnt.hp1@gmail.com"
user.set_password("admin1234")
user.is_active = True
user.is_staff = True
user.is_superuser = True
user.save()
print("✅ Usuario 'admin' listo con contraseña: admin1234")

# 2. Crear o activar la empresa Demo SAC
empresa, _ = Empresa.objects.update_or_create(
    slug="demo-sac",
    defaults={
        "nombre": "Demo SAC",
        "estado": "activa",
        "email_contacto": "contacto@demo.pe",
    },
)
print("✅ Empresa lista:", empresa.nombre, "| Estado:", empresa.estado)

# 3. Crear la membresía del usuario con la empresa
Membresia.objects.update_or_create(
    usuario=user,
    empresa=empresa,
    defaults={"rol": "admin_empresa", "activa": True},
)
print("✅ Membresía lista: admin -> Demo SAC")