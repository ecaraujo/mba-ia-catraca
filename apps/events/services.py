from django.core.exceptions import ValidationError
from django.db import transaction

from apps.ticketing.models import Ticket
from apps.ticketing.services import occupied_ticket_count

from .models import Event


@transaction.atomic
def update_event(*, event_id, values, using="default"):
    """Serialize event edits with F04 reservations by locking the event row first."""
    event = Event.objects.using(using).select_for_update().get(pk=event_id)
    if event.status == Event.Status.CANCELLED:
        raise ValidationError("Evento cancelado não pode ser editado.")

    new_capacity = values.get("capacity", event.capacity)
    if new_capacity < occupied_ticket_count(event.pk, using=using):
        raise ValidationError({"capacity": "A lotação não pode ficar abaixo das vagas ocupadas."})

    for field in ("name", "starts_at", "location", "capacity", "price_cents"):
        if field in values:
            setattr(event, field, values[field])
    event.save(using=using)
    return event


@transaction.atomic
def publish_event(*, event_id, owner_id, using="default"):
    event = Event.objects.using(using).select_for_update().get(pk=event_id, owner_id=owner_id)
    if event.status != Event.Status.DRAFT:
        raise ValidationError("Somente rascunhos podem ser publicados.")
    event.status = Event.Status.PUBLISHED
    event.save(using=using, update_fields=("status",))
    return event


@transaction.atomic
def cancel_event(*, event_id, owner_id, using="default"):
    """Cancel atomically, taking the canonical Event lock before any Ticket updates."""
    event = Event.objects.using(using).select_for_update().get(pk=event_id, owner_id=owner_id)
    if event.status != Event.Status.PUBLISHED:
        raise ValidationError("Somente eventos publicados podem ser cancelados.")

    event.status = Event.Status.CANCELLED
    event.save(using=using, update_fields=("status",))
    tickets = Ticket.objects.using(using).filter(event_id=event.pk)
    tickets.filter(status=Ticket.Status.PENDING).update(status=Ticket.Status.CANCELLED)
    tickets.filter(status=Ticket.Status.CONFIRMED).update(status=Ticket.Status.REFUNDED)
    return event
