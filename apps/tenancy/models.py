from django.db import models

from .managers import TenantManager


class Empresa(models.Model):
    class Estado(models.TextChoices):
        PRUEBA = "prueba", "Prueba"
        ACTIVA = "activa", "Activa"
        SUSPENDIDA = "suspendida", "Suspendida"
        CANCELADA = "cancelada", "Cancelada"

    nombre = models.CharField(max_length=200)
    slug = models.SlugField(max_length=100, unique=True, help_text="Identificador corto para subdominios")
    descripcion = models.TextField(blank=True, help_text="Texto que se muestra en la cabecera de la landing pública")
    ruc = models.CharField(max_length=20, blank=True)
    email_contacto = models.EmailField(blank=True)
    telefono = models.CharField(max_length=30, blank=True)
    estado = models.CharField(
        max_length=20, choices=Estado.choices, default=Estado.PRUEBA
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Empresa"
        verbose_name_plural = "Empresas"
        ordering = ["nombre"]

    def __str__(self):
        return self.nombre


class Dominio(models.Model):
    class EstadoVerificacion(models.TextChoices):
        PENDIENTE = "pendiente", "Pendiente"
        VERIFICADO = "verificado", "Verificado"
        RECHAZADO = "rechazado", "Rechazado"

    empresa = models.ForeignKey(
        Empresa, on_delete=models.CASCADE, related_name="dominios"
    )
    hostname = models.CharField(
        max_length=253,
        unique=True,
        help_text="Ej: miempresa.com, app.miempresa.com, miempresa.dntcrm.ai",
    )
    es_principal = models.BooleanField(default=False)
    estado_verificacion = models.CharField(
        max_length=20,
        choices=EstadoVerificacion.choices,
        default=EstadoVerificacion.PENDIENTE,
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Dominio"
        verbose_name_plural = "Dominios"
        ordering = ["-es_principal", "hostname"]

    def __str__(self):
        return self.hostname


class TenantModel(models.Model):
    """Base abstracta para todos los modelos con aislamiento multiempresa.

    Los modelos que hereden de esta clase tendrán:
    - Un FK obligatorio a Empresa.
    - `objects` con filtrado automático por el tenant activo.
    - `all_objects` para acceso sin filtro (tareas programadas, admin DNT).
    """

    empresa = models.ForeignKey(
        Empresa, on_delete=models.CASCADE, related_name="+", db_index=True
    )

    objects = TenantManager()
    all_objects = models.Manager()

    class Meta:
        abstract = True