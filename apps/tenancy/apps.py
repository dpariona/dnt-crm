from django.apps import AppConfig


class TenancyConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.tenancy"          # ← antes decía 'tenancy'
    label = "tenancy"              # ← opcional, pero útil para nombres cortos
    verbose_name = "Tenancy"