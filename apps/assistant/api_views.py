from rest_framework import serializers, status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.tenancy.models import Empresa
from .engine import procesar_chat, obtener_landing


class ChatRequestSerializer(serializers.Serializer):
    empresa_slug = serializers.CharField(max_length=100)
    sesion_id = serializers.CharField(max_length=64)
    mensaje = serializers.CharField()
    canal = serializers.CharField(max_length=20, required=False, default="web")


class ChatView(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]

    def post(self, request):
        ser = ChatRequestSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        data = ser.validated_data

        empresa = Empresa.objects.filter(
            slug=data["empresa_slug"], estado__in=["activa", "prueba"]
        ).first()
        if not empresa:
            return Response(
                {"detail": "Empresa no encontrada o inactiva"},
                status=status.HTTP_404_NOT_FOUND,
            )

        resultado = procesar_chat(
            empresa,
            data["sesion_id"],
            data["mensaje"],
            data.get("canal", "web"),
        )
        return Response(resultado)


class LandingView(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]

    def get(self, request, empresa_slug):
        empresa = Empresa.objects.filter(
            slug=empresa_slug, estado__in=["activa", "prueba"]
        ).first()
        if not empresa:
            return Response(
                {"detail": "Empresa no encontrada"},
                status=status.HTTP_404_NOT_FOUND,
            )
        return Response(obtener_landing(empresa))