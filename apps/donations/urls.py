from django.urls import path

from . import views

app_name = "donations"

urlpatterns = [
    path("", views.listing_index, name="index"),
    path("new/", views.create_listing, name="create"),
    path("<int:listing_id>/close/", views.close_listing, name="close"),
]
