import secrets
import uuid

from django.core.validators import MaxValueValidator, MinValueValidator, RegexValidator
from django.db import models


def payment_identifier():
    return f"pay_{secrets.token_hex(6)}"


class PaymentAttempt(models.Model):
    class Status(models.TextChoices):
        QUEUED = "queued", "Na fila"
        COMPLETED = "completed", "Concluído"
        IGNORED = "ignored", "Ignorado"

    id = models.CharField(
        primary_key=True, max_length=16, default=payment_identifier, editable=False
    )
    ticket = models.OneToOneField(
        "ticketing.Ticket", on_delete=models.PROTECT, related_name="payment_attempt"
    )
    idempotency_key = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    card_final = models.CharField(
        max_length=4,
        validators=[RegexValidator(r"^[0-9]{4}$", "Use somente o final de quatro dígitos.")],
    )
    approved = models.BooleanField()
    delay_seconds = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(40)]
    )
    due_at = models.DateTimeField()
    status = models.CharField(max_length=12, choices=Status.choices, default=Status.QUEUED)
    dispatched_at = models.DateTimeField(null=True, blank=True)
    dispatch_count = models.PositiveIntegerField(default=0)
    completed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ("created_at", "id")
        indexes = [
            models.Index(fields=("status", "dispatched_at"), name="payment_dispatch_idx"),
            models.Index(fields=("status", "due_at"), name="payment_due_idx"),
        ]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(status__in=("queued", "completed", "ignored")),
                name="payment_status_valid",
            ),
            models.CheckConstraint(
                condition=models.Q(delay_seconds__gte=0, delay_seconds__lte=40),
                name="payment_delay_in_range",
            ),
            models.CheckConstraint(
                condition=models.Q(card_final__regex=r"^[0-9]{4}$"),
                name="payment_card_final_valid",
            ),
        ]

    def __str__(self):
        return self.id
