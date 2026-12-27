from django.db import models
from apps.tenancy.models import TenantModel


class Intencion(TenantModel):
    class TipoAccion(models.TextChoices):
        TEXTO = "texto", "Responder texto"
        CATALOGO = "catalogo", "Consultar catálogo"
        DERIVAR_HUMANO = "derivar_humano", "Derivar a humano"
        CAPTURAR_CITA = "capturar_cita", "Capturar cita / lead"

    nombre = models.CharField(max_length=120)
    palabras_clave = models.TextField(
        help_text="Separadas por coma. Ej: precio, cuánto cuesta, costo, tarifa"
    )
    respuesta = models.TextField(
        help_text="Puedes usar {empresa} y {catalogo}."
    )
    tipo_accion = models.CharField(
        max_length=20, choices=TipoAccion.choices, default=TipoAccion.TEXTO
    )
    prioridad = models.PositiveSmallIntegerField(default=10)
    activa = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Intención"
        verbose_name_plural = "Intenciones"
        ordering = ["-prioridad", "nombre"]

    def __str__(self):
        return f"{self.nombre} ({self.get_tipo_accion_display()})"

    def lista_palabras(self):
        return [p.strip().lower() for p in self.palabras_clave.split(",") if p.strip()]


class Conversacion(TenantModel):
    class Canal(models.TextChoices):
        WEB = "web", "Chat Web"
        WHATSAPP = "whatsapp", "WhatsApp"

    sesion_id = models.CharField(max_length=64, db_index=True)
    canal = models.CharField(max_length=20, choices=Canal.choices, default=Canal.WEB)
    contacto_nombre = models.CharField(max_length=150, blank=True)
    contacto_telefono = models.CharField(max_length=30, blank=True)

    estado_actual = models.CharField(max_length=50, blank=True, default="")
    datos_temporales = models.JSONField(default=dict, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Conversación"
        verbose_name_plural = "Conversaciones"
        ordering = ["-created_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["empresa", "sesion_id"], name="uniq_sesion_por_empresa"
            )
        ]

    def __str__(self):
        return f"Sesión {self.sesion_id} ({self.canal})"


class Mensaje(TenantModel):
    class Remitente(models.TextChoices):
        USUARIO = "usuario", "Usuario"
        BOT = "bot", "Asistente"

    conversacion = models.ForeignKey(
        Conversacion, on_delete=models.CASCADE, related_name="mensajes"
    )
    remitente = models.CharField(max_length=10, choices=Remitente.choices)
    contenido = models.TextField()
    intencion_detectada = models.CharField(max_length=120, blank=True)
    confianza = models.FloatField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Mensaje"
        verbose_name_plural = "Mensajes"
        ordering = ["created_at"]


class PreguntaFrecuente(TenantModel):
    pregunta = models.CharField(max_length=255)
    palabras_clave = models.TextField(
        help_text="Separadas por coma. Ej: horario, atencion, abren, cierran"
    )
    respuesta = models.TextField()
    prioridad = models.PositiveSmallIntegerField(default=10)
    activa = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Pregunta frecuente"
        verbose_name_plural = "Preguntas frecuentes"
        ordering = ["-prioridad", "pregunta"]

    def __str__(self):
        return self.pregunta

    def lista_palabras(self):
        return [p.strip().lower() for p in self.palabras_clave.split(",") if p.strip()]


class TareaAsistente(TenantModel):
    class Tipo(models.TextChoices):
        DERIVACION = "derivacion", "Derivación a asesor"
        CITA = "cita", "Cita confirmada"
        SEGUIMIENTO = "seguimiento", "Seguimiento"

    class Estado(models.TextChoices):
        PENDIENTE = "pendiente", "Pendiente"
        ATENDIDA = "atendida", "Atendida"

    tipo = models.CharField(max_length=20, choices=Tipo.choices)
    titulo = models.CharField(max_length=200)
    descripcion = models.TextField(blank=True)
    estado = models.CharField(
        max_length=20, choices=Estado.choices, default=Estado.PENDIENTE
    )
    conversacion = models.ForeignKey(
        Conversacion, on_delete=models.SET_NULL, null=True, blank=True, related_name="tareas"
    )
    asignado_a = models.ForeignKey(
        "accounts.Usuario",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="tareas_asistente",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Tarea del asistente"
        verbose_name_plural = "Tareas del asistente"
        ordering = ["estado", "-created_at"]

    def __str__(self):
        return f"{self.titulo} ({self.get_tipo_display()})"