from django.urls import path

from . import views

app_name = "events"

urlpatterns = [
    path("", views.storefront, name="storefront"),
    path("organizer/events/new/", views.create_event, name="create"),
    path("organizer/events/<str:event_id>/", views.manage_event, name="manage"),
    path("organizer/events/<str:event_id>/publish/", views.publish, name="publish"),
]
