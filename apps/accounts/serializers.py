from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from .models import Usuario, Membresia


class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        token["username"] = user.username
        return token

    def validate(self, attrs):
        data = super().validate(attrs)
        
        # Agregar datos del usuario y empresas a la respuesta del login
        data["usuario"] = {
            "id": self.user.id,
            "username": self.user.username,
            "email": self.user.email,
            "nombre": self.user.get_full_name(),
        }
        
        # Lista de empresas a las que pertenece
        membresias = self.user.membresias.filter(activa=True)
        data["empresas"] = [
            {
                "id": m.empresa.id,
                "nombre": m.empresa.nombre,
                "rol": m.rol
            } for m in membresias
        ]
        return data


class SwitchEmpresaSerializer(serializers.Serializer):
    empresa_id = serializers.IntegerField()

    def validate_empresa_id(self, value):
        user = self.context["request"].user
        if not user.membresias.filter(empresa_id=value, activa=True).exists():
            raise serializers.ValidationError("No tienes acceso a esta empresa.")
        return value


class MeSerializer(serializers.ModelSerializer):
    empresa_activa = serializers.SerializerMethodField()
    rol = serializers.SerializerMethodField()

    class Meta:
        model = Usuario
        fields = ["id", "username", "email", "first_name", "last_name", "empresa_activa", "rol"]

    def get_empresa_activa(self, obj):
        empresa_id = self.context.get("empresa_id")
        if not empresa_id:
            return None
        membresia = obj.membresias.filter(empresa_id=empresa_id, activa=True).first()
        if membresia:
            return {"id": membresia.empresa.id, "nombre": membresia.empresa.nombre}
        return None

    def get_rol(self, obj):
        empresa_id = self.context.get("empresa_id")
        if not empresa_id:
            return None
        membresia = obj.membresias.filter(empresa_id=empresa_id, activa=True).first()
        return membresia.rol if membresia else None