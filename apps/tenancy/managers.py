from django.db import models

from .context import get_current_empresa_id


class TenantManager(models.Manager):
    """Manager que filtra automáticamente por el tenant activo.

    Si no hay tenant en contexto (ej. comandos, admin DNT), no filtra.
    """

    def get_queryset(self):
        qs = super().get_queryset()
        empresa_id = get_current_empresa_id()
        if empresa_id is not None:
            qs = qs.filter(empresa_id=empresa_id)
        return qs