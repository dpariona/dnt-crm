from rest_framework import serializers
from .models import Categoria, Producto


class CategoriaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Categoria
        fields = ["id", "nombre", "descripcion", "activa"]


class ProductoSerializer(serializers.ModelSerializer):
    categoria_nombre = serializers.CharField(source="categoria.nombre", read_only=True)

    class Meta:
        model = Producto
        fields = [
            "id",
            "tipo",
            "nombre",
            "descripcion",
            "precio",
            "imagen_url",
            "icono",
            "activo",
            "categoria",
            "categoria_nombre",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]