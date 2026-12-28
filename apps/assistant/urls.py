from django.urls import path, include
from rest_framework.routers import DefaultRouter

from .views import (
    IntencionViewSet,
    PreguntaFrecuenteViewSet,
    ConversacionViewSet,
    TareaAsistenteViewSet,
)
from .api_views import ChatView, LandingView

router = DefaultRouter()
router.register(r"intenciones", IntencionViewSet, basename="intenciones")
router.register(r"faq", PreguntaFrecuenteViewSet, basename="faq")
router.register(r"conversaciones", ConversacionViewSet, basename="conversaciones")
router.register(r"tareas", TareaAsistenteViewSet, basename="tareas")

urlpatterns = [
    path("chat/", ChatView.as_view(), name="assistant-chat"),
    path("landing/<slug:empresa_slug>/", LandingView.as_view(), name="assistant-landing"),
    path("", include(router.urls)),
]