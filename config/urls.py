from django.contrib import admin
from django.urls import path, include, re_path
from django.views.generic import TemplateView

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/v1/auth/", include("apps.accounts.urls")),
    path("api/v1/crm/", include("apps.crm.urls")),
    path("api/v1/catalog/", include("apps.catalog.urls")),
    path("api/v1/assistant/", include("apps.assistant.urls")),
]

# Catch-all para React SPA: cualquier ruta que no empiece por api/, admin/, static/ o media/
# devuelve el index.html de React.
urlpatterns += [
    re_path(
        r"^(?!api/|admin/|static/|media/|favicon\.ico).*$",
        TemplateView.as_view(template_name="index.html"),
    ),
]