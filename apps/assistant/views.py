from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated
from rest_framework.exceptions import PermissionDenied

from .models import Intencion, Conversacion
from .serializers import IntencionSerializer, ConversacionSerializer


class AssistantTenantMixin:
    permission_classes = [IsAuthenticated]

    def get_empresa_id(self):
        empresa_id = getattr(self.request, "empresa_id", None)
        if not empresa_id:
            raise PermissionDenied("No hay una empresa activa en el token.")
        return empresa_id


class IntencionViewSet(AssistantTenantMixin, viewsets.ModelViewSet):
    serializer_class = IntencionSerializer

    def get_queryset(self):
        return Intencion.objects.filter(
            empresa_id=self.get_empresa_id()
        ).order_by("-prioridad", "nombre")

    def perform_create(self, serializer):
        serializer.save(empresa_id=self.get_empresa_id())


class ConversacionViewSet(AssistantTenantMixin, viewsets.ReadOnlyModelViewSet):
    serializer_class = ConversacionSerializer

    def get_queryset(self):
        return (
            Conversacion.objects.filter(empresa_id=self.get_empresa_id())
            .prefetch_related("mensajes")
            .order_by("-created_at")
        )