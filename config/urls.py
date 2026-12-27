
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/v1/auth/", include("apps.accounts.urls")),
    path("api/v1/crm/", include("apps.crm.urls")),
    path("api/v1/catalog/", include("apps.catalog.urls")),
    path("api/v1/assistant/", include("apps.assistant.urls")),
]