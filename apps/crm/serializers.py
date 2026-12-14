from rest_framework import serializers
from .models import Cliente, Prospecto


class ClienteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Cliente
        fields = [
            "id", "nombre", "documento", "email", "telefono", 
            "direccion", "estado", "created_at"
        ]
        # empresa_id no se expone en el JSON, se asigna automáticamente en la vista
        read_only_fields = ["id", "created_at"]


class ProspectoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Prospecto
        fields = [
            "id", "nombre", "email", "telefono", "etapa", 
            "monto_estimado", "cliente", "asignado_a", "created_at"
        ]
        read_only_fields = ["id", "created_at"]