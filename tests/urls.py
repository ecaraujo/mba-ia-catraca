from django.urls import include, path

from tests.ticketing_http import concurrent_purchase

urlpatterns = [
    path("", include("config.urls")),
    path("__test__/events/<str:event_id>/purchases/", concurrent_purchase),
]
