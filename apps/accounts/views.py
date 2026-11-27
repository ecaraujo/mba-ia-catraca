from django.contrib import messages
from django.contrib.auth import logout
from django.contrib.auth.views import LoginView
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST

from apps.accounts.forms import CatracaAuthenticationForm, ParticipantRegistrationForm


def register(request):
    if request.method == "POST":
        form = ParticipantRegistrationForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Conta criada. Entre para continuar.")
            return redirect("accounts:login")
    else:
        form = ParticipantRegistrationForm()
    return render(request, "accounts/register.html", {"form": form})


class CatracaLoginView(LoginView):
    template_name = "accounts/login.html"
    authentication_form = CatracaAuthenticationForm
    redirect_authenticated_user = True


@require_POST
def logout_view(request):
    logout(request)
    return redirect("accounts:login")
