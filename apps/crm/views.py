from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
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
        return Prospecto.objects.filter(empresa_id=self.get_empresa_id()).select_related("cliente")

    @action(detail=True, methods=["post"], url_path="convertir-a-cliente")
    def convertir_a_cliente(self, request, pk=None):
        prospecto = self.get_object()
        empresa_id = self.get_empresa_id()

        cliente = None
        tel = (prospecto.telefono or "").strip()
        email = (prospecto.email or "").strip().lower()

        if tel:
            cliente = Cliente.objects.filter(empresa_id=empresa_id, telefono=tel).first()
        if not cliente and email:
            cliente = Cliente.objects.filter(empresa_id=empresa_id, email__iexact=email).first()

        creado = False
        if not cliente:
            cliente = Cliente.objects.create(
                empresa_id=empresa_id,
                nombre=prospecto.nombre,
                email=prospecto.email or "",
                telefono=prospecto.telefono or "",
                estado=Cliente.Estado.ACTIVO,
                creado_por=request.user,
            )
            creado = True

        prospecto.cliente = cliente
        if prospecto.etapa != Prospecto.Etapa.GANADO:
            prospecto.etapa = Prospecto.Etapa.GANADO
        prospecto.save()

        return Response(
            {
                "cliente": ClienteSerializer(cliente).data,
                "prospecto": ProspectoSerializer(prospecto).data,
                "creado": creado,
            },
            status=status.HTTP_200_OK,
        )


class CitaViewSet(TenantViewSetMixin, viewsets.ModelViewSet):
    serializer_class = CitaSerializer

    def get_queryset(self):
        return Cita.objects.filter(empresa_id=self.get_empresa_id()).select_related(
            "cliente", "prospecto"
        )