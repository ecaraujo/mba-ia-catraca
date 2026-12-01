from decimal import Decimal, InvalidOperation

from django import forms
from django.utils import timezone

from .models import Event


class EventForm(forms.ModelForm):
    price = forms.DecimalField(
        label="Preço (R$)",
        min_value=Decimal("0.01"),
        max_digits=10,
        decimal_places=2,
        widget=forms.NumberInput(attrs={"step": "0.01", "min": "0.01"}),
    )

    class Meta:
        model = Event
        fields = ("name", "starts_at", "location", "capacity", "price")
        widgets = {
            "starts_at": forms.DateTimeInput(
                attrs={"type": "datetime-local"}, format="%Y-%m-%dT%H:%M"
            ),
            "capacity": forms.NumberInput(attrs={"min": "1", "step": "1"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.pk and self.instance.price_cents is not None:
            self.initial["price"] = Decimal(self.instance.price_cents) / Decimal(100)

    def clean_starts_at(self):
        starts_at = self.cleaned_data["starts_at"]
        if starts_at <= timezone.now():
            raise forms.ValidationError("A data e hora de início precisam estar no futuro.")
        return starts_at

    def clean_capacity(self):
        capacity = self.cleaned_data["capacity"]
        if capacity < 1:
            raise forms.ValidationError("A lotação mínima é 1.")
        return capacity

    def clean_price(self):
        price = self.cleaned_data["price"]
        try:
            cents = price * 100
        except (InvalidOperation, TypeError) as exc:
            raise forms.ValidationError("Informe um preço válido.") from exc
        if cents != cents.to_integral_value() or cents <= 0:
            raise forms.ValidationError(
                "O preço deve ser maior que zero e ter até duas casas decimais."
            )
        return price

    def save(self, commit=True):
        event = super().save(commit=False)
        event.price_cents = int(self.cleaned_data["price"] * 100)
        if commit:
            event.save()
            self.save_m2m()
        return event
