from django.urls import path, include
from rest_framework.routers import DefaultRouter

from .views import (
    IntencionViewSet,
    PreguntaFrecuenteViewSet,
    ConversacionViewSet,
    TareaAsistenteViewSet,
)

router = DefaultRouter()
router.register(r"intenciones", IntencionViewSet, basename="intenciones")
router.register(r"faq", PreguntaFrecuenteViewSet, basename="faq")
router.register(r"conversaciones", ConversacionViewSet, basename="conversaciones")
router.register(r"tareas", TareaAsistenteViewSet, basename="tareas")

urlpatterns = [
    path("", include(router.urls)),
]