import secrets
import string
from decimal import Decimal

from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models


def event_identifier():
    alphabet = string.ascii_lowercase + string.digits
    return "evt_" + "".join(secrets.choice(alphabet) for _ in range(12))


class EventQuerySet(models.QuerySet):
    def sellable(self):
        return self.filter(status=Event.Status.PUBLISHED)


class Event(models.Model):
    class Status(models.TextChoices):
        DRAFT = "draft", "Rascunho"
        PUBLISHED = "published", "Publicado"
        CANCELLED = "cancelled", "Cancelado"

    id = models.CharField(primary_key=True, max_length=16, default=event_identifier, editable=False)
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="events"
    )
    name = models.CharField(max_length=200)
    starts_at = models.DateTimeField()
    location = models.CharField(max_length=250)
    capacity = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    price_cents = models.PositiveBigIntegerField(validators=[MinValueValidator(1)])
    status = models.CharField(max_length=12, choices=Status.choices, default=Status.DRAFT)

    objects = EventQuerySet.as_manager()

    class Meta:
        ordering = ("starts_at", "id")
        constraints = [
            models.CheckConstraint(
                condition=models.Q(capacity__gte=1), name="event_capacity_positive"
            ),
            models.CheckConstraint(
                condition=models.Q(price_cents__gte=1), name="event_price_positive"
            ),
        ]
        indexes = [models.Index(fields=("owner", "status"), name="event_owner_status_idx")]

    def __str__(self):
        return self.name

    @property
    def price_display(self):
        return Decimal(self.price_cents) / Decimal(100)

    @property
    def available_seats(self):
        if self.status == self.Status.CANCELLED:
            return 0
        return max(self.capacity - occupied_ticket_count(self.pk), 0)


def sellable_events():
    """Single public visibility query shared by storefront and partner API."""
    return Event.objects.sellable()


def occupied_ticket_count(event_id, *, using="default"):
    """Count canonical F04 inventory statuses; imported lazily for wave integration."""
    from django.apps import apps

    try:
        ticket_model = apps.get_model("ticketing", "Ticket")
    except LookupError:
        # The F03-only wave has no ticket table yet; F04 supplies it before sales exist.
        return 0
    return (
        ticket_model.objects.using(using)
        .filter(event_id=event_id, status__in=("pending", "confirmed"))
        .count()
    )
