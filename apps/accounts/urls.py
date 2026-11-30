from django.urls import path

from apps.accounts.views import CatracaLoginView, logout_view, register

app_name = "accounts"

urlpatterns = [
    path("register/", register, name="register"),
    path("login/", CatracaLoginView.as_view(), name="login"),
    path("logout/", logout_view, name="logout"),
]
