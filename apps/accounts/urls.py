from django.urls import path
from . import views

urlpatterns = [
    path("login/", views.LoginView.as_view(), name="login"),
    path("switch-empresa/", views.SwitchEmpresaView.as_view(), name="switch-empresa"),
    path("me/", views.MeView.as_view(), name="me"),
]