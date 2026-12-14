from django.contrib import admin
from .models import Cliente, Prospecto

@admin.register(Cliente)
class ClienteAdmin(admin.ModelAdmin):
    list_display = ("nombre", "documento", "email", "telefono", "empresa", "estado")
    list_filter = ("empresa", "estado")
    search_fields = ("nombre", "documento", "email")

@admin.register(Prospecto)
class ProspectoAdmin(admin.ModelAdmin):
    list_display = ("nombre", "etapa", "monto_estimado", "empresa", "created_at")
    list_filter = ("empresa", "etapa")
    search_fields = ("nombre", "email")