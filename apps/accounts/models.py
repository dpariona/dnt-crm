from django.contrib.auth.models import AbstractUser
from django.db import models


class Usuario(AbstractUser):
    """Identidad global. No pertenece a ninguna empresa por sí misma.

    Los permisos dentro de una empresa se gestionan vía Membresia.
    Los permisos de plataforma DNT se gestionan vía is_superuser / is_staff.
    """

    email = models.EmailField("email", unique=True)
    telefono = models.CharField(max_length=30, blank=True)
    cargo = models.CharField(max_length=100, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Usuario"
        verbose_name_plural = "Usuarios"
        ordering = ["first_name", "last_name", "username"]

    def __str__(self):
        nombre = self.get_full_name()
        return f"{nombre} ({self.username})" if nombre else self.username

    @property
    def nombre_display(self):
        return self.get_full_name() or self.username


class Membresia(models.Model):
    """Vínculo entre un Usuario y una Empresa con un rol específico.

    Un usuario puede tener varias membresías (una por empresa).
    """

    class Rol(models.TextChoices):
        ADMIN_EMPRESA = "admin_empresa", "Administrador de empresa"
        SUPERVISOR = "supervisor", "Supervisor"
        VENDEDOR = "vendedor", "Vendedor / Asesor"
        EMPLEADO = "empleado", "Empleado"
        OPERADOR_MARKETING = "operador_marketing", "Operador de marketing"
        OPERADOR_ASISTENTE = "operador_asistente", "Operador del asistente"

    usuario = models.ForeignKey(
        Usuario, on_delete=models.CASCADE, related_name="membresias"
    )
    empresa = models.ForeignKey(
        "tenancy.Empresa", on_delete=models.CASCADE, related_name="membresias"
    )
    rol = models.CharField(max_length=30, choices=Rol.choices)
    activa = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Membresía"
        verbose_name_plural = "Membresías"
        ordering = ["empresa", "usuario"]
        constraints = [
            models.UniqueConstraint(
                fields=["usuario", "empresa"],
                name="uniq_membresia_usuario_empresa",
            )
        ]
        indexes = [
            models.Index(fields=["empresa", "activa"]),
        ]

    def __str__(self):
        return f"{self.usuario} → {self.empresa} ({self.get_rol_display()})"