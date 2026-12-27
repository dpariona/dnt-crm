from django.contrib import admin
from .models import Categoria, Producto

@admin.register(Categoria)
class CategoriaAdmin(admin.ModelAdmin):
    list_display = ("nombre", "empresa", "activa")
    list_filter = ("empresa", "activa")
    search_fields = ("nombre",)

@admin.register(Producto)
class ProductoAdmin(admin.ModelAdmin):
    list_display = ("icono", "nombre", "tipo", "precio", "categoria", "empresa", "activo")
    list_filter = ("empresa", "tipo", "activo")
    search_fields = ("nombre", "descripcion")