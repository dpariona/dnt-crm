from django.contrib import admin
from .models import (
    Intencion,
    Conversacion,
    Mensaje,
    PreguntaFrecuente,
    TareaAsistente,
)


@admin.register(Intencion)
class IntencionAdmin(admin.ModelAdmin):
    list_display = ("nombre", "tipo_accion", "prioridad", "activa", "empresa")
    list_filter = ("empresa", "tipo_accion", "activa")


@admin.register(Conversacion)
class ConversacionAdmin(admin.ModelAdmin):
    list_display = ("sesion_id", "canal", "contacto_nombre", "empresa", "created_at")
    list_filter = ("empresa", "canal")


@admin.register(Mensaje)
class MensajeAdmin(admin.ModelAdmin):
    list_display = ("conversacion", "remitente", "intencion_detectada", "confianza", "created_at")
    list_filter = ("remitente", "empresa")


@admin.register(PreguntaFrecuente)
class PreguntaFrecuenteAdmin(admin.ModelAdmin):
    list_display = ("pregunta", "prioridad", "activa", "empresa")
    list_filter = ("empresa", "activa")
    search_fields = ("pregunta", "palabras_clave", "respuesta")


@admin.register(TareaAsistente)
class TareaAsistenteAdmin(admin.ModelAdmin):
    list_display = ("titulo", "tipo", "estado", "empresa", "created_at")
    list_filter = ("empresa", "tipo", "estado")
    search_fields = ("titulo", "descripcion")