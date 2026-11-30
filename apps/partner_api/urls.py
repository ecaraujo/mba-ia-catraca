from django.urls import path

from . import views

app_name = "partner_api"

urlpatterns = [
    path("events", views.list_events, name="events"),
    path("events/<str:event_id>/purchases", views.purchase, name="purchase"),
    path("tickets/<str:ticket_id>", views.get_ticket, name="ticket"),
]
