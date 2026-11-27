from django import forms
from django.contrib.auth.forms import AuthenticationForm
from django.core.exceptions import ValidationError

from apps.accounts.models import User


class ParticipantRegistrationForm(forms.Form):
    name = forms.CharField(max_length=150, strip=True, label="Nome")
    email = forms.EmailField(max_length=254, label="E-mail")
    password = forms.CharField(strip=False, widget=forms.PasswordInput, label="Senha")

    def clean_email(self):
        email = User.objects.normalize_email(self.cleaned_data["email"])
        if User.objects.filter(email=email).exists():
            raise ValidationError("Já existe uma conta com este e-mail.")
        return email

    def clean_password(self):
        password = self.cleaned_data["password"]
        candidate = User(email=self.cleaned_data.get("email", ""), name=self.data.get("name", ""))
        from django.contrib.auth.password_validation import validate_password

        validate_password(password, user=candidate)
        return password

    def save(self):
        return User.objects.create_user(
            email=self.cleaned_data["email"],
            password=self.cleaned_data["password"],
            name=self.cleaned_data["name"],
            role=User.Role.PARTICIPANT,
        )


class CatracaAuthenticationForm(AuthenticationForm):
    username = forms.EmailField(label="E-mail")

    def clean(self):
        self.cleaned_data["username"] = User.objects.normalize_email(
            self.cleaned_data.get("username", "")
        )
        return super().clean()
