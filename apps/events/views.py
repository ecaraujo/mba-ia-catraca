from django import forms
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied, ValidationError
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from apps.accounts.authorization import organizer_owned, organizer_required
from apps.reporting.services import event_dashboard
from apps.ticketing.contracts import PurchaseCommand
from apps.ticketing.services import (
    EventNotSellable,
    InvalidPurchase,
    SoldOut,
    available_seats,
    check_in_ticket,
    create_pending_ticket,
    participant_tickets,
)

from .forms import EventForm
from .models import Event, sellable_events
from .services import cancel_event, publish_event, update_event


def storefront(request):
    events = list(sellable_events())
    for event in events:
        event.display_available_seats = available_seats(event)
    return render(request, "events/storefront.html", {"events": events})


class PurchaseForm(forms.Form):
    card_number = forms.CharField(max_length=16, min_length=16, strip=True)

    def clean_card_number(self):
        value = self.cleaned_data["card_number"]
        if not value.isascii() or not value.isdigit():
            raise forms.ValidationError("Informe um cartão simulado com 16 dígitos.")
        return value


@login_required
@require_POST
def purchase(request, event_id):
    if getattr(request.user, "role", None) != "participant":
        raise PermissionDenied
    event = get_object_or_404(sellable_events(), pk=event_id)
    form = PurchaseForm(request.POST)
    if not form.is_valid():
        messages.error(request, "Informe um cartão simulado com 16 dígitos.")
        return redirect("events:storefront")
    try:
        result = create_pending_ticket(
            PurchaseCommand(
                event_id=event.pk,
                buyer_email=request.user.email,
                participant_id=request.user.pk,
                card_number=form.cleaned_data["card_number"],
            )
        )
    except SoldOut:
        messages.error(request, "Ingressos esgotados")
        return redirect("events:storefront")
    except (InvalidPurchase, EventNotSellable):
        messages.error(request, "Não foi possível realizar a compra.")
        return redirect("events:storefront")
    messages.success(request, f"Compra pendente. Código: {result.code}")
    return redirect("events:my_tickets")


@login_required
def my_tickets(request):
    if getattr(request.user, "role", None) != "participant":
        raise PermissionDenied
    return render(request, "events/my_tickets.html", {"tickets": participant_tickets(request.user)})


class CheckInForm(forms.Form):
    code = forms.CharField(max_length=8, strip=True)


@organizer_required
@require_POST
def check_in(request, event_id):
    event = get_object_or_404(organizer_owned(Event.objects.all(), request.user), pk=event_id)
    form = CheckInForm(request.POST)
    if form.is_valid():
        result = check_in_ticket(event_id=event.pk, code=form.cleaned_data["code"])
        messages.info(request, result.message)
    else:
        messages.info(request, "Ingresso inválido para este evento")
    return redirect("events:manage", event_id=event.pk)


@organizer_required
def organizer_events(request):
    events = organizer_owned(Event.objects.all(), request.user)
    return render(request, "events/organizer_events.html", {"events": events})


@organizer_required
def create_event(request):
    form = EventForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        event = form.save(commit=False)
        event.owner = request.user
        event.status = Event.Status.DRAFT
        event.save()
        messages.success(request, "Evento criado como rascunho.")
        return redirect("events:manage", event_id=event.pk)
    return render(request, "events/event_form.html", {"form": form, "title": "Criar evento"})


@organizer_required
def manage_event(request, event_id):
    event = get_object_or_404(organizer_owned(Event.objects.all(), request.user), pk=event_id)
    form = EventForm(request.POST or None, instance=event)
    if request.method == "POST" and form.is_valid():
        values = {
            "name": form.cleaned_data["name"],
            "starts_at": form.cleaned_data["starts_at"],
            "location": form.cleaned_data["location"],
            "capacity": form.cleaned_data["capacity"],
            "price_cents": int(form.cleaned_data["price"] * 100),
        }
        try:
            update_event(event_id=event.pk, values=values)
        except ValidationError as exc:
            event.refresh_from_db()
            form = EventForm(
                {
                    "name": event.name,
                    "starts_at": timezone.localtime(event.starts_at).strftime("%Y-%m-%dT%H:%M"),
                    "location": event.location,
                    "capacity": event.capacity,
                    "price": event.price_display,
                },
                instance=event,
            )
            form.is_valid()
            form.add_error(None, exc)
        else:
            messages.success(request, "Evento atualizado.")
            return redirect("events:manage", event_id=event.pk)
    return render(
        request,
        "events/manage.html",
        {"event": event, "form": form, "dashboard": event_dashboard(event)},
    )


@organizer_required
@require_POST
def publish(request, event_id):
    event = get_object_or_404(organizer_owned(Event.objects.all(), request.user), pk=event_id)
    try:
        publish_event(event_id=event.pk, owner_id=request.user.pk)
    except ValidationError as exc:
        messages.error(request, "; ".join(exc.messages))
    else:
        messages.success(request, "Evento publicado.")
    return redirect("events:manage", event_id=event.pk)


@organizer_required
@require_POST
def cancel(request, event_id):
    event = get_object_or_404(organizer_owned(Event.objects.all(), request.user), pk=event_id)
    try:
        cancel_event(event_id=event.pk, owner_id=request.user.pk)
    except ValidationError as exc:
        messages.error(request, "; ".join(exc.messages))
    else:
        messages.success(
            request,
            "Evento cancelado. Ingressos pendentes cancelados e confirmados estornados.",
        )
    return redirect("events:manage", event_id=event.pk)
