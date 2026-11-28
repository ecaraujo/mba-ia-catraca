import re
from dataclasses import dataclass

from django.apps import apps
from django.core.exceptions import ValidationError
from django.core.validators import validate_email
from django.db import IntegrityError, transaction

from apps.events.models import Event

from .contracts import PurchaseCommand, PurchaseResult
from .models import Ticket, ticket_code


class TicketingError(Exception):
    code = "ticketing_error"


class InvalidPurchase(TicketingError):
    code = "invalid_request"


class EventNotSellable(TicketingError):
    code = "event_not_available"


class SoldOut(TicketingError):
    code = "sold_out"


@dataclass(frozen=True)
class CheckInResult:
    message: str
    checked_in: bool


def occupied_ticket_count(event_id, *, using="default"):
    return (
        Ticket.objects.using(using)
        .filter(event_id=event_id, status__in=(Ticket.Status.PENDING, Ticket.Status.CONFIRMED))
        .count()
    )


def participant_tickets(user):
    from apps.accounts.authorization import participant_owned

    return participant_owned(Ticket.objects.select_related("event"), user).order_by(
        "-created_at", "id"
    )


def available_seats(event, *, using="default"):
    if event.status == Event.Status.CANCELLED:
        return 0
    return max(event.capacity - occupied_ticket_count(event.pk, using=using), 0)


@transaction.atomic
def create_pending_ticket(command: PurchaseCommand, *, using="default") -> PurchaseResult:
    """Validate and reserve one seat under the event row lock; never waits for F05's gateway."""
    if (
        not isinstance(command.card_number, str)
        or re.fullmatch(r"[0-9]{16}", command.card_number) is None
    ):
        raise InvalidPurchase("Informe um cartão simulado com 16 dígitos.")
    if not command.buyer_email or len(command.buyer_email) > 254 or "@" not in command.buyer_email:
        raise InvalidPurchase("Informe um e-mail válido.")

    try:
        validate_email(command.buyer_email)
    except (ValidationError, TypeError) as exc:
        raise InvalidPurchase("E-mail inválido") from exc

    event = Event.objects.using(using).select_for_update().filter(pk=command.event_id).first()
    if event is None or event.status != Event.Status.PUBLISHED:
        raise EventNotSellable

    occupied = occupied_ticket_count(event.pk, using=using)
    if occupied >= event.capacity:
        raise SoldOut

    participant = None
    if command.participant_id is not None:
        try:
            participant = (
                apps.get_model("accounts", "User")
                .objects.using(using)
                .get(
                    pk=command.participant_id,
                    role="participant",
                    is_active=True,
                )
            )
        except apps.get_model("accounts", "User").DoesNotExist as exc:
            raise InvalidPurchase("Participante inválido.") from exc

    for attempt in range(5):
        try:
            # A nested atomic block provides a savepoint so a rare code collision can be retried.
            with transaction.atomic(using=using):
                ticket = Ticket.objects.using(using).create(
                    event=event,
                    participant=participant,
                    buyer_email=command.buyer_email.strip().lower(),
                    code=ticket_code(),
                    status=Ticket.Status.PENDING,
                    price_cents=event.price_cents,
                )
                from apps.payments.services import create_payment_attempt

                create_payment_attempt(ticket, command.card_number, using=using)
            return PurchaseResult(ticket_id=ticket.pk, code=ticket.code, status=ticket.status)
        except IntegrityError:
            if attempt == 4:
                raise
    raise RuntimeError("Could not generate a unique ticket code")


@transaction.atomic
def check_in_ticket(*, event_id: str, code: str, using="default") -> CheckInResult:
    event = Event.objects.using(using).select_for_update().filter(pk=event_id).first()
    ticket = None
    if event is not None and code:
        ticket = (
            Ticket.objects.using(using)
            .select_for_update()
            .filter(event_id=event.pk, code=code.strip())
            .first()
        )

    if ticket is None:
        return CheckInResult("Ingresso inválido para este evento", False)
    if event.status == Event.Status.CANCELLED:
        return CheckInResult("Evento cancelado", False)
    if ticket.status != Ticket.Status.CONFIRMED:
        return CheckInResult("Ingresso não confirmado", False)
    if ticket.checked_in:
        return CheckInResult("Ingresso já utilizado", False)

    ticket.checked_in = True
    ticket.save(using=using, update_fields=("checked_in",))
    return CheckInResult("Entrada liberada", True)


@transaction.atomic
def apply_payment_result(*, ticket_id: str, approved: bool, using="default") -> bool:
    """F05 callback contract: transition only a pending ticket while its event is active."""
    ticket_ref = Ticket.objects.using(using).filter(pk=ticket_id).values("event_id").first()
    if ticket_ref is None:
        return False
    event = Event.objects.using(using).select_for_update().filter(pk=ticket_ref["event_id"]).first()
    if event is None or event.status != Event.Status.PUBLISHED:
        return False
    ticket = Ticket.objects.using(using).select_for_update().filter(pk=ticket_id).first()
    if ticket is None or ticket.status != Ticket.Status.PENDING:
        return False
    ticket.status = Ticket.Status.CONFIRMED if approved else Ticket.Status.DECLINED
    ticket.save(using=using, update_fields=("status",))
    return True


class CapacityEditError(ValidationError):
    pass


def assert_capacity_not_below_occupancy(event, new_capacity, *, using="default"):
    if new_capacity < occupied_ticket_count(event.pk, using=using):
        raise CapacityEditError({"capacity": "A lotação não pode ficar abaixo das vagas ocupadas."})
