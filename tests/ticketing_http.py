import json

from apps.ticketing.contracts import PurchaseCommand
from apps.ticketing.services import (
    EventNotSellable,
    InvalidPurchase,
    SoldOut,
    create_pending_ticket,
)
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST


@csrf_exempt
@require_POST
def concurrent_purchase(request, event_id):
    try:
        body = json.loads(request.body)
        result = create_pending_ticket(
            PurchaseCommand(
                event_id=event_id,
                buyer_email=body["buyerEmail"],
                participant_id=None,
                card_number=body["cardNumber"],
            )
        )
    except (KeyError, ValueError, TypeError, InvalidPurchase):
        return JsonResponse({"error": "invalid_request"}, status=422)
    except EventNotSellable:
        return JsonResponse({"error": "event_not_available"}, status=404)
    except SoldOut:
        return JsonResponse({"error": "sold_out"}, status=409)
    return JsonResponse(
        {"ticketId": result.ticket_id, "code": result.code, "status": result.status}, status=202
    )
