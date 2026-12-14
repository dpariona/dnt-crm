from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated
from .models import Cliente, Prospecto
from .serializers import ClienteSerializer, ProspectoSerializer


class ClienteViewSet(viewsets.ModelViewSet):
    queryset = Cliente.objects.all() # El TenantManager filtrará por la empresa del token JWT
    serializer_class = ClienteSerializer
    permission_classes = [IsAuthenticated]

    def perform_create(self, serializer):
        # Aquí inyectamos la empresa activa (resuelta por el middleware) al guardar
        serializer.save(empresa_id=self.request.empresa_id)


class ProspectoViewSet(viewsets.ModelViewSet):
    queryset = Prospecto.objects.all()
    serializer_class = ProspectoSerializer
    permission_classes = [IsAuthenticated]

    def perform_create(self, serializer):
        serializer.save(empresa_id=self.request.empresa_id)