import logging
from rest_framework_simplejwt.tokens import AccessToken
from rest_framework_simplejwt.exceptions import TokenError

from .context import set_current_empresa_id, reset_current_empresa_id
from .models import Dominio

logger = logging.getLogger(__name__)


class TenantMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        empresa_id = self._resolve_empresa_id(request)
        request.empresa_id = empresa_id

        token = set_current_empresa_id(empresa_id)
        try:
            response = self.get_response(request)
        finally:
            reset_current_empresa_id(token)

        return response

    def _resolve_empresa_id(self, request):
        # 1. Intentar obtener de JWT (React / API / FastAPI)
        auth_header = request.META.get("HTTP_AUTHORIZATION", "")
        if auth_header.startswith("Bearer "):
            token_str = auth_header.split(" ")[1]
            try:
                token = AccessToken(token_str)
                empresa_id = token.get("empresa_id")
                if empresa_id:
                    return empresa_id
            except TokenError:
                pass  # Token inválido o expirado, ignorar aquí. DRF lo rechazará luego.

        # 2. Intentar obtener de la sesión de Django (Admin)
        if hasattr(request, "user") and request.user.is_authenticated:
            empresa_id = request.session.get("empresa_activa_id")
            if empresa_id:
                return empresa_id

        # 3. Intentar por dominio
        host = request.get_host().split(":")[0].lower()
        try:
            dominio = (
                Dominio.objects.select_related("empresa")
                .filter(hostname=host, estado_verificacion="verificado")
                .first()
            )
            if dominio:
                return dominio.empresa_id
        except Exception:
            logger.exception("Error resolviendo dominio: %s", host)

        return None