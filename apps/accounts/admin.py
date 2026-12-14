from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

from .models import Membresia, Usuario


@admin.register(Usuario)
class UsuarioAdmin(BaseUserAdmin):
    list_display = ("username", "email", "nombre_display", "is_staff", "is_active")
    list_filter = ("is_staff", "is_superuser", "is_active")
    search_fields = ("username", "email", "first_name", "last_name")
    ordering = ("username",)

    fieldsets = BaseUserAdmin.fieldsets + (
        ("Datos adicionales", {"fields": ("telefono", "cargo")}),
    )


@admin.register(Membresia)
class MembresiaAdmin(admin.ModelAdmin):
    list_display = ("usuario", "empresa", "rol", "activa", "created_at")
    list_filter = ("rol", "activa", "empresa")
    search_fields = ("usuario__username", "usuario__email", "empresa__nombre")
    autocomplete_fields = ("usuario", "empresa")
    list_select_related = ("usuario", "empresa")