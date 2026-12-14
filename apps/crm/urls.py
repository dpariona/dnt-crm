from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import ClienteViewSet, ProspectoViewSet

router = DefaultRouter()
router.register(r"clientes", ClienteViewSet, basename="clientes")
router.register(r"prospectos", ProspectoViewSet, basename="prospectos")

urlpatterns = [
    path("", include(router.urls)),
]