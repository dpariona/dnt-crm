from django.contrib import admin

from .models import Dominio, Empresa


@admin.register(Empresa)
class EmpresaAdmin(admin.ModelAdmin):
    list_display = ("nombre", "slug", "estado", "created_at")
    list_filter = ("estado",)
    search_fields = ("nombre", "slug", "ruc", "email_contacto")
    prepopulated_fields = {"slug": ("nombre",)}


@admin.register(Dominio)
class DominioAdmin(admin.ModelAdmin):
    list_display = ("hostname", "empresa", "es_principal", "estado_verificacion")
    list_filter = ("estado_verificacion", "es_principal")
    search_fields = ("hostname", "empresa__nombre")