from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated
from rest_framework.exceptions import PermissionDenied

from .models import Categoria, Producto
from .serializers import CategoriaSerializer, ProductoSerializer


class CatalogTenantMixin:
    permission_classes = [IsAuthenticated]

    def get_empresa_id(self):
        empresa_id = getattr(self.request, "empresa_id", None)
        if not empresa_id:
            raise PermissionDenied("No hay una empresa activa en el token.")
        return empresa_id

    def perform_create(self, serializer):
        serializer.save(empresa_id=self.get_empresa_id())


class CategoriaViewSet(CatalogTenantMixin, viewsets.ModelViewSet):
    serializer_class = CategoriaSerializer

    def get_queryset(self):
        return Categoria.objects.filter(empresa_id=self.get_empresa_id())


class ProductoViewSet(CatalogTenantMixin, viewsets.ModelViewSet):
    serializer_class = ProductoSerializer

    def get_queryset(self):
        return Producto.objects.filter(empresa_id=self.get_empresa_id()).select_related(
            "categoria"
        )