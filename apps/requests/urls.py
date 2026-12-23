from django.urls import path

from . import views

app_name = "requests"

urlpatterns = [
    path("", views.request_index, name="index"),
    path("new/<int:listing_id>/", views.create_request, name="create"),
    path("<int:request_id>/decision/", views.update_decision, name="decision"),
]
