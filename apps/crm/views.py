from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated
from rest_framework.exceptions import PermissionDenied

from .models import Cliente, Prospecto, Cita
from .serializers import ClienteSerializer, ProspectoSerializer, CitaSerializer


class TenantViewSetMixin:
    permission_classes = [IsAuthenticated]

    def get_empresa_id(self):
        empresa_id = getattr(self.request, "empresa_id", None)
        if not empresa_id:
            raise PermissionDenied("No hay una empresa activa en el token.")
        return empresa_id

    def perform_create(self, serializer):
        serializer.save(empresa_id=self.get_empresa_id())


class ClienteViewSet(TenantViewSetMixin, viewsets.ModelViewSet):
    serializer_class = ClienteSerializer

    def get_queryset(self):
        return Cliente.objects.filter(empresa_id=self.get_empresa_id())


class ProspectoViewSet(TenantViewSetMixin, viewsets.ModelViewSet):
    serializer_class = ProspectoSerializer

    def get_queryset(self):
        return Prospecto.objects.filter(empresa_id=self.get_empresa_id())


class CitaViewSet(TenantViewSetMixin, viewsets.ModelViewSet):
    serializer_class = CitaSerializer

    def get_queryset(self):
        return Cita.objects.filter(empresa_id=self.get_empresa_id()).select_related(
            "cliente", "prospecto"
        )