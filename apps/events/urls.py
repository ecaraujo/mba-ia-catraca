from django.urls import path

from . import views

app_name = "events"

urlpatterns = [
    path("", views.storefront, name="storefront"),
    path("tickets/", views.my_tickets, name="my_tickets"),
    path("events/<str:event_id>/purchase/", views.purchase, name="purchase"),
    path("organizer/events/", views.organizer_events, name="organizer_events"),
    path("organizer/events/new/", views.create_event, name="create"),
    path("organizer/events/<str:event_id>/", views.manage_event, name="manage"),
    path("organizer/events/<str:event_id>/publish/", views.publish, name="publish"),
    path("organizer/events/<str:event_id>/cancel/", views.cancel, name="cancel"),
    path("organizer/events/<str:event_id>/check-in/", views.check_in, name="check_in"),
]
