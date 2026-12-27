from django.db import models
from apps.tenancy.models import TenantModel
from apps.accounts.models import Usuario


class Cliente(TenantModel):
    class Estado(models.TextChoices):
        ACTIVO = "activo", "Activo"
        INACTIVO = "inactivo", "Inactivo"

    nombre = models.CharField(max_length=200)
    documento = models.CharField(max_length=20, blank=True, help_text="DNI / RUC / CE")
    email = models.EmailField(blank=True)
    telefono = models.CharField(max_length=30, blank=True)
    direccion = models.CharField(max_length=255, blank=True)
    estado = models.CharField(max_length=20, choices=Estado.choices, default=Estado.ACTIVO)

    creado_por = models.ForeignKey(
        Usuario, on_delete=models.SET_NULL, null=True, blank=True
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Cliente"
        verbose_name_plural = "Clientes"
        ordering = ["nombre"]

    def __str__(self):
        return self.nombre


class Prospecto(TenantModel):
    class Etapa(models.TextChoices):
        NUEVO = "nuevo", "Nuevo"
        CONTACTADO = "contactado", "Contactado"
        CALIFICADO = "calificado", "Calificado"
        PROPUESTA = "propuesta", "Propuesta enviada"
        GANADO = "ganado", "Ganado"
        PERDIDO = "perdido", "Perdido"

    nombre = models.CharField(max_length=200)
    email = models.EmailField(blank=True)
    telefono = models.CharField(max_length=30, blank=True)

    etapa = models.CharField(max_length=20, choices=Etapa.choices, default=Etapa.NUEVO)
    monto_estimado = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)

    cliente = models.ForeignKey(
        Cliente, on_delete=models.SET_NULL, null=True, blank=True, related_name="prospectos"
    )
    asignado_a = models.ForeignKey(
        Usuario, on_delete=models.SET_NULL, null=True, blank=True
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Prospecto"
        verbose_name_plural = "Prospectos"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.nombre} ({self.get_etapa_display()})"


class Cita(TenantModel):
    class Estado(models.TextChoices):
        PENDIENTE = "pendiente", "Pendiente"
        CONFIRMADA = "confirmada", "Confirmada"
        ATENDIDA = "atendida", "Atendida"
        CANCELADA = "cancelada", "Cancelada"

    titulo = models.CharField(max_length=200)
    fecha_hora_inicio = models.DateTimeField()
    fecha_hora_fin = models.DateTimeField()
    estado = models.CharField(
        max_length=20, choices=Estado.choices, default=Estado.PENDIENTE
    )
    notas = models.TextField(blank=True)

    cliente = models.ForeignKey(
        Cliente, on_delete=models.SET_NULL, null=True, blank=True, related_name="citas"
    )
    prospecto = models.ForeignKey(
        Prospecto, on_delete=models.SET_NULL, null=True, blank=True, related_name="citas"
    )
    asignado_a = models.ForeignKey(
        Usuario, on_delete=models.SET_NULL, null=True, blank=True, related_name="citas"
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Cita"
        verbose_name_plural = "Citas"
        ordering = ["fecha_hora_inicio"]
        indexes = [
            models.Index(fields=["empresa", "fecha_hora_inicio"]),
            models.Index(fields=["empresa", "estado"]),
        ]

    def __str__(self):
        return f"{self.titulo} ({self.fecha_hora_inicio:%d/%m/%Y %H:%M})"