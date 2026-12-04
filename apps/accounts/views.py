from django.contrib import messages
from django.contrib.auth import logout
from django.contrib.auth.views import LoginView
from django.shortcuts import redirect, render
from django.urls import reverse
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

    def get_success_url(self):
        # LoginView validates `next` against the current host before returning it.
        safe_next = self.get_redirect_url()
        if safe_next:
            return safe_next
        if self.request.user.role == "organizer":
            return reverse("events:organizer_events")
        return reverse("events:storefront")


@require_POST
def logout_view(request):
    logout(request)
    return redirect("accounts:login")
