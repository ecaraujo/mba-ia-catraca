# F04 integration contract

This document defines the stable boundary for F05 payment processing and F06 partner API. F04 owns ticket records, inventory serialization, purchase creation, and check-in. F05 owns payment attempts, outbox delivery, gateway simulation, and dispatch timing. F06 owns partner HTTP routes, API-key authorization, and transport error mapping.

## Purchase service (F06 and web)

Import `PurchaseCommand`, `PurchaseResult`, and `create_pending_ticket` from `apps.ticketing`:

```python
from apps.ticketing.contracts import PurchaseCommand
from apps.ticketing.services import create_pending_ticket

result = create_pending_ticket(
    PurchaseCommand(
        event_id="evt_...",
        buyer_email="buyer@example.test",
        participant_id=None,  # partner; web passes the authenticated participant id
        card_number="4000000000000001",
    )
)
```

The result contains `ticket_id`, `code`, and `status == "pending"`. The service raises `InvalidPurchase` (`code == "invalid_request"`), `EventNotSellable` (`code == "event_not_available"`), or `SoldOut` (`code == "sold_out"`). HTTP adapters map these exceptions to their own contract; the F04 service does not depend on DRF. The transaction locks the event row, checks sellability and available capacity, and creates exactly one ticket with the current `price_cents` snapshot. It returns without waiting for payment. `card_number` is validated for 16 ASCII digits and is never written by the ticket service.

## Payment result service (F05)

F05 calls `apply_payment_result(ticket_id=..., approved=...)` after its simulated gateway result. The function returns `True` only when it transitions a pending ticket for an active event to `confirmed` or `declined`. It returns `False` for a missing ticket, non-pending ticket, or non-published event. It serializes on Event before Ticket and does not create attempts or dispatch work. Declined tickets release capacity because only pending and confirmed statuses count as occupied.

F05 must commit its own durable attempt/outbox atomically with accepted purchase coordination and enqueue only safe identifiers after commit. It must not persist or log the full card number. If F05 needs to carry a card-based test outcome to the worker, it must use an approved non-sensitive representation from its own spec; F04 Ticket stores no PAN.

## Inventory and check-in

`occupied_ticket_count(event_id)` counts `pending + confirmed`; `available_seats(event)` returns zero for cancelled events, otherwise capacity minus occupied tickets. F03 capacity changes must lock the same Event row before validating the new capacity. F07 cancellation must use lock order Event then Ticket. `check_in_ticket(event_id=..., code=...)` returns `CheckInResult(message, checked_in)` and applies R10 precedence; successful check-in updates only `checked_in`, never status.

F04 deliberately provides no partner route, payment gateway, outbox model, cancellation workflow, dashboard, or API-key handling.
