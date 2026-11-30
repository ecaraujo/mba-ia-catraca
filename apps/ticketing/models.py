import secrets

from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models


def ticket_identifier():
    return f"tkt_{secrets.token_hex(6)}"


def ticket_code():
    alphabet = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
    return "".join(secrets.choice(alphabet) for _ in range(8))


class Ticket(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "Pendente"
        CONFIRMED = "confirmed", "Confirmado"
        DECLINED = "declined", "Recusado"
        CANCELLED = "cancelled", "Cancelado"
        REFUNDED = "refunded", "Estornado"

    id = models.CharField(
        primary_key=True, max_length=16, default=ticket_identifier, editable=False
    )
    event = models.ForeignKey("events.Event", on_delete=models.PROTECT, related_name="tickets")
    participant = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        related_name="tickets",
    )
    buyer_email = models.EmailField(max_length=254)
    code = models.CharField(max_length=8, unique=True, default=ticket_code, editable=False)
    status = models.CharField(max_length=12, choices=Status.choices, default=Status.PENDING)
    price_cents = models.PositiveBigIntegerField(validators=[MinValueValidator(1)])
    checked_in = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ("created_at", "id")
        constraints = [
            models.CheckConstraint(
                condition=models.Q(price_cents__gte=1), name="ticket_price_positive"
            ),
            models.CheckConstraint(
                condition=models.Q(
                    status__in=("pending", "confirmed", "declined", "cancelled", "refunded")
                ),
                name="ticket_status_valid",
            ),
        ]
        indexes = [
            models.Index(fields=("event", "status"), name="ticket_event_status_idx"),
            models.Index(fields=("participant", "created_at"), name="ticket_participant_date_idx"),
        ]

    def __str__(self):
        return self.code
