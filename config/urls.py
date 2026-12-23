from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("accounts/", include("apps.accounts.urls")),
    path("donations/", include("apps.donations.urls")),
    path("requests/", include("apps.requests.urls")),
    path("", include("apps.core.urls")),
]
