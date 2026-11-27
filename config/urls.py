from django.http import JsonResponse
from django.urls import include, path


def health(_request):
    return JsonResponse({"status": "ok"})


urlpatterns = [
    path("health/", health, name="health"),
    path("", include("apps.events.urls")),
    path("accounts/", include("apps.accounts.urls")),
]
