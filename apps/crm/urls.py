from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import ClienteViewSet, ProspectoViewSet, CitaViewSet

router = DefaultRouter()
router.register(r"clientes", ClienteViewSet, basename="clientes")
router.register(r"prospectos", ProspectoViewSet, basename="prospectos")
router.register(r"citas", CitaViewSet, basename="citas")

urlpatterns = [
    path("", include(router.urls)),
]