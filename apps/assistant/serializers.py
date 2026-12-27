from rest_framework import serializers
from .models import (
    Intencion,
    Conversacion,
    Mensaje,
    PreguntaFrecuente,
    TareaAsistente,
)


class IntencionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Intencion
        fields = [
            "id",
            "nombre",
            "palabras_clave",
            "respuesta",
            "tipo_accion",
            "prioridad",
            "activa",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]


class MensajeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Mensaje
        fields = [
            "id",
            "remitente",
            "contenido",
            "intencion_detectada",
            "confianza",
            "created_at",
        ]


class ConversacionSerializer(serializers.ModelSerializer):
    mensajes = MensajeSerializer(many=True, read_only=True)
    total_mensajes = serializers.IntegerField(
        source="mensajes.count", read_only=True
    )

    class Meta:
        model = Conversacion
        fields = [
            "id",
            "sesion_id",
            "canal",
            "contacto_nombre",
            "contacto_telefono",
            "total_mensajes",
            "mensajes",
            "created_at",
        ]


class PreguntaFrecuenteSerializer(serializers.ModelSerializer):
    class Meta:
        model = PreguntaFrecuente
        fields = [
            "id",
            "pregunta",
            "palabras_clave",
            "respuesta",
            "prioridad",
            "activa",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]


class TareaAsistenteSerializer(serializers.ModelSerializer):
    conversacion_sesion = serializers.CharField(
        source="conversacion.sesion_id", read_only=True
    )

    class Meta:
        model = TareaAsistente
        fields = [
            "id",
            "tipo",
            "titulo",
            "descripcion",
            "estado",
            "conversacion",
            "conversacion_sesion",
            "asignado_a",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]