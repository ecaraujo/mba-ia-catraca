from django.contrib import messages
from django.core.exceptions import ValidationError
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from apps.accounts.authorization import organizer_owned, organizer_required

from .forms import EventForm
from .models import Event, sellable_events
from .services import publish_event, update_event


def storefront(request):
    return render(request, "events/storefront.html", {"events": sellable_events()})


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
            form.add_error(None, exc)
        else:
            messages.success(request, "Evento atualizado.")
            return redirect("events:manage", event_id=event.pk)
    return render(request, "events/manage.html", {"event": event, "form": form})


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
