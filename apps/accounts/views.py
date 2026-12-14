from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework_simplejwt.views import TokenObtainPairView
from rest_framework_simplejwt.tokens import RefreshToken

from .serializers import CustomTokenObtainPairSerializer, SwitchEmpresaSerializer, MeSerializer


class LoginView(TokenObtainPairView):
    serializer_class = CustomTokenObtainPairSerializer


class SwitchEmpresaView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = SwitchEmpresaSerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        empresa_id = serializer.validated_data["empresa_id"]

        # Generar un nuevo par de tokens con el empresa_id inyectado
        refresh = RefreshToken.for_user(request.user)
        refresh["empresa_id"] = empresa_id
        
        access = refresh.access_token
        access["empresa_id"] = empresa_id

        return Response({
            "access": str(access),
            "refresh": str(refresh),
            "mensaje": f"Contexto cambiado a empresa ID {empresa_id}"
        })


class MeView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        # request.empresa_id fue inyectado por nuestro TenantMiddleware
        serializer = MeSerializer(request.user, context={"empresa_id": request.empresa_id})
        return Response(serializer.data)