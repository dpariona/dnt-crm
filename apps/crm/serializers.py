from rest_framework import serializers
from .models import Cliente, Prospecto, Cita


class ClienteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Cliente
        fields = [
            "id",
            "nombre",
            "documento",
            "email",
            "telefono",
            "direccion",
            "estado",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]


class ProspectoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Prospecto
        fields = [
            "id",
            "nombre",
            "email",
            "telefono",
            "etapa",
            "monto_estimado",
            "cliente",
            "asignado_a",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]


class CitaSerializer(serializers.ModelSerializer):
    cliente_nombre = serializers.CharField(source="cliente.nombre", read_only=True)
    prospecto_nombre = serializers.CharField(source="prospecto.nombre", read_only=True)
    cliente_telefono = serializers.CharField(source="cliente.telefono", read_only=True)
    prospecto_telefono = serializers.CharField(source="prospecto.telefono", read_only=True)

    class Meta:
        model = Cita
        fields = [
            "id",
            "titulo",
            "fecha_hora_inicio",
            "fecha_hora_fin",
            "estado",
            "notas",
            "cliente",
            "cliente_nombre",
            "cliente_telefono",
            "prospecto",
            "prospecto_nombre",
            "prospecto_telefono",
            "asignado_a",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]