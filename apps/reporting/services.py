from decimal import Decimal

from django.db.models import BigIntegerField, Count, Q, Sum, Value
from django.db.models.functions import Coalesce

from apps.events.models import Event
from apps.ticketing.models import Ticket
from apps.ticketing.services import available_seats


def event_dashboard(event):
    """Return the brief's channel-neutral metrics from the authoritative Ticket rows."""
    totals = Ticket.objects.filter(event_id=event.pk).aggregate(
        confirmed=Count("pk", filter=Q(status=Ticket.Status.CONFIRMED)),
        pending=Count("pk", filter=Q(status=Ticket.Status.PENDING)),
        check_ins=Count("pk", filter=Q(status=Ticket.Status.CONFIRMED, checked_in=True)),
        refunded=Count("pk", filter=Q(status=Ticket.Status.REFUNDED)),
        revenue_cents=Coalesce(
            Sum("price_cents", filter=Q(status=Ticket.Status.CONFIRMED)),
            Value(0),
            output_field=BigIntegerField(),
        ),
    )
    current_event = Event.objects.only("id", "capacity", "status").get(pk=event.pk)
    totals["available_seats"] = available_seats(current_event)
    totals["revenue_display"] = Decimal(totals["revenue_cents"]) / Decimal(100)
    return totals
