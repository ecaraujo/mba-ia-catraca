import hmac
import json

from django.core.exceptions import ValidationError
from django.core.validators import validate_email
from django.http import JsonResponse
from django.utils import timezone
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_GET, require_POST

from apps.events.models import sellable_events
from apps.ticketing.contracts import PurchaseCommand
from apps.ticketing.models import Ticket
from apps.ticketing.services import (
    EventNotSellable,
    InvalidPurchase,
    SoldOut,
    available_seats,
    create_pending_ticket,
)

from .models import PartnerAPIKey


def _authorized(request):
    provided = request.headers.get("X-Api-Key", "")
    if not provided:
        return False
    candidate = PartnerAPIKey.digest(provided)
    matched = False
    for key_digest in PartnerAPIKey.objects.filter(active=True).values_list(
        "key_digest", flat=True
    ):
        matched |= hmac.compare_digest(candidate, key_digest)
    return matched


def _unauthorized():
    return JsonResponse({"error": "unauthorized"}, status=401)


def _json_body(request):
    try:
        payload = json.loads(request.body)
    except (json.JSONDecodeError, UnicodeDecodeError):
        return None
    if not isinstance(payload, dict) or not {"buyerEmail", "cardNumber"} <= set(payload):
        return None
    email = payload["buyerEmail"]
    card_number = payload["cardNumber"]
    if not isinstance(email, str) or not isinstance(card_number, str):
        return None
    email = email.strip()
    if not email or len(email) > 254:
        return None
    try:
        validate_email(email)
    except ValidationError:
        return None
    if len(card_number) != 16 or not card_number.isascii() or not card_number.isdigit():
        return None
    return email, card_number


@require_GET
def list_events(request):
    if not _authorized(request):
        return _unauthorized()
    items = [
        {
            "id": event.pk,
            "name": event.name,
            "startsAt": timezone.localtime(event.starts_at).isoformat(),
            "priceCents": event.price_cents,
            "availableSeats": available_seats(event),
        }
        for event in sellable_events()
    ]
    return JsonResponse(items, safe=False)


@csrf_exempt
@require_POST
def purchase(request, event_id):
    if not _authorized(request):
        return _unauthorized()
    body = _json_body(request)
    if body is None:
        return JsonResponse({"error": "invalid_request"}, status=422)
    email, card_number = body
    try:
        result = create_pending_ticket(
            PurchaseCommand(
                event_id=event_id,
                buyer_email=email,
                participant_id=None,
                card_number=card_number,
            )
        )
    except EventNotSellable:
        return JsonResponse({"error": "event_not_available"}, status=404)
    except SoldOut:
        return JsonResponse({"error": "sold_out"}, status=409)
    except InvalidPurchase:
        return JsonResponse({"error": "invalid_request"}, status=422)
    return JsonResponse(
        {"ticketId": result.ticket_id, "code": result.code, "status": "pending"}, status=202
    )


@require_GET
def get_ticket(request, ticket_id):
    if not _authorized(request):
        return _unauthorized()
    ticket = Ticket.objects.select_related("event").filter(pk=ticket_id).first()
    if ticket is None:
        return JsonResponse({"error": "ticket_not_found"}, status=404)
    return JsonResponse(
        {
            "ticketId": ticket.pk,
            "code": ticket.code,
            "eventId": ticket.event_id,
            "status": ticket.status,
            "checkedIn": ticket.checked_in,
        }
    )
