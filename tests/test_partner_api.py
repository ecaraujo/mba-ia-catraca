import json
from datetime import datetime, timedelta
from time import monotonic

import pytest
from apps.accounts.models import User
from apps.events.models import Event
from apps.partner_api.models import PartnerAPIKey
from apps.ticketing.models import Ticket
from apps.ticketing.services import check_in_ticket
from django.test import Client
from django.utils import timezone

API_ROOT = "/api/partner"
RAW_KEY = "test-partner-key"


@pytest.fixture
def partner_data(db):
    owner = User.objects.create_user(
        email="partner-owner@example.test",
        password="password",
        name="Owner",
        role=User.Role.ORGANIZER,
    )
    PartnerAPIKey.objects.create(label="test", key_digest=PartnerAPIKey.digest(RAW_KEY))

    def make_event(*, status=Event.Status.PUBLISHED, capacity=3, name="Evening", price=10025):
        return Event.objects.create(
            owner=owner,
            name=name,
            starts_at=timezone.now() + timedelta(days=5),
            location="Venue",
            capacity=capacity,
            price_cents=price,
            status=status,
        )

    return Client(), make_event


def auth(key=RAW_KEY):
    return {"HTTP_X_API_KEY": key}


@pytest.mark.parametrize(
    ("method", "path"),
    [
        ("get", f"{API_ROOT}/events"),
        ("post", f"{API_ROOT}/events/evt_missing/purchases"),
        ("get", f"{API_ROOT}/tickets/tkt_missing"),
    ],
)
@pytest.mark.parametrize("key", [None, "invalid-key"])
def test_all_routes_reject_missing_or_invalid_key(partner_data, method, path, key):
    client, _ = partner_data
    headers = {} if key is None else auth(key)
    if method == "get":
        response = client.get(path, **headers)
    else:
        response = client.post(path, data="not-json", content_type="application/json", **headers)

    assert response.status_code == 401
    assert response.json() == {"error": "unauthorized"}


def test_event_list_has_exact_fields_and_shared_sellable_availability(partner_data):
    client, make_event = partner_data
    published = make_event(name="Published", capacity=2)
    make_event(name="Draft", status=Event.Status.DRAFT)
    make_event(name="Cancelled", status=Event.Status.CANCELLED)
    Ticket.objects.create(
        event=published,
        buyer_email="buyer@example.test",
        price_cents=published.price_cents,
        status=Ticket.Status.PENDING,
    )

    response = client.get(f"{API_ROOT}/events", **auth())

    assert response.status_code == 200
    [item] = response.json()
    assert item == {
        "id": published.pk,
        "name": "Published",
        "startsAt": timezone.localtime(published.starts_at).isoformat(),
        "priceCents": 10025,
        "availableSeats": 1,
    }
    assert type(item["availableSeats"]) is int
    assert type(item["priceCents"]) is int


@pytest.mark.parametrize(
    "payload",
    [
        {},
        {"buyerEmail": "not-an-email", "cardNumber": "4000000000000001"},
        {"buyerEmail": "a@example.test", "cardNumber": "123"},
        {"buyerEmail": "a@example.test", "cardNumber": "４００００００００００００００１"},
        {"extra": True},
        ["a@example.test", "4000000000000001"],
    ],
)
def test_invalid_body_precedes_unavailable_event(partner_data, payload):
    client, _ = partner_data

    response = client.post(
        f"{API_ROOT}/events/evt_missing/purchases",
        data=json.dumps(payload),
        content_type="application/json",
        **auth(),
    )

    assert response.status_code == 422
    assert response.json() == {"error": "invalid_request"}


@pytest.mark.parametrize("event_state", ["missing", Event.Status.DRAFT, Event.Status.CANCELLED])
def test_valid_body_for_unavailable_event_returns_404(partner_data, event_state):
    client, make_event = partner_data
    event_id = "evt_missing"
    if event_state != "missing":
        event_id = make_event(status=event_state).pk

    response = client.post(
        f"{API_ROOT}/events/{event_id}/purchases",
        data={"buyerEmail": "buyer@example.test", "cardNumber": "4000000000000001"},
        content_type="application/json",
        **auth(),
    )

    assert response.status_code == 404
    assert response.json() == {"error": "event_not_available"}


def test_sold_out_returns_conflict_after_valid_body_and_event(partner_data):
    client, make_event = partner_data
    event = make_event(capacity=1)
    Ticket.objects.create(
        event=event,
        buyer_email="buyer@example.test",
        price_cents=event.price_cents,
        status=Ticket.Status.CONFIRMED,
    )

    response = client.post(
        f"{API_ROOT}/events/{event.pk}/purchases",
        data={"buyerEmail": "new@example.test", "cardNumber": "4000000000000001"},
        content_type="application/json",
        **auth(),
    )

    assert response.status_code == 409
    assert response.json() == {"error": "sold_out"}


def test_purchase_uses_shared_pending_ticket_inventory_and_payment_outbox(partner_data):
    client, make_event = partner_data
    event = make_event(capacity=2)

    started_at = monotonic()
    response = client.post(
        f"{API_ROOT}/events/{event.pk}/purchases",
        data={"buyerEmail": "Buyer@example.test", "cardNumber": "4000000000000001"},
        content_type="application/json",
        **auth(),
    )
    assert monotonic() - started_at < 5

    assert response.status_code == 202
    body = response.json()
    assert set(body) == {"ticketId", "code", "status"}
    assert body["status"] == "pending"
    ticket = Ticket.objects.select_related("payment_attempt").get(pk=body["ticketId"])
    assert ticket.participant_id is None
    assert ticket.buyer_email == "buyer@example.test"
    assert ticket.status == Ticket.Status.PENDING
    assert ticket.payment_attempt.card_final == "0001"
    listing = client.get(f"{API_ROOT}/events", **auth()).json()
    assert listing[0]["availableSeats"] == 1


def test_purchase_ignores_extra_fields_but_requires_both_contract_fields(partner_data):
    client, make_event = partner_data
    event = make_event()

    response = client.post(
        f"{API_ROOT}/events/{event.pk}/purchases",
        data=json.dumps(
            {
                "buyerEmail": "Buyer@example.test",
                "cardNumber": "4000000000000001",
                "ignored": "value",
            }
        ),
        content_type="application/json",
        **auth(),
    )

    assert response.status_code == 202
    assert response.json()["status"] == "pending"

    missing_required = client.post(
        f"{API_ROOT}/events/{event.pk}/purchases",
        data=json.dumps({"buyerEmail": "buyer@example.test", "ignored": True}),
        content_type="application/json",
        **auth(),
    )
    assert missing_required.status_code == 422
    assert missing_required.json() == {"error": "invalid_request"}


def test_event_starts_at_uses_current_timezone_offset_and_preserves_instant(partner_data):
    client, make_event = partner_data
    event = make_event()

    with timezone.override("America/Sao_Paulo"):
        response = client.get(f"{API_ROOT}/events", **auth())

    item = response.json()[0]
    starts_at = datetime.fromisoformat(item["startsAt"])
    assert starts_at.utcoffset().total_seconds() == -3 * 60 * 60
    assert starts_at == event.starts_at


def test_ticket_lookup_includes_web_and_partner_tickets_with_independent_checkin(partner_data):
    client, make_event = partner_data
    event = make_event()
    participant = User.objects.create_user(
        email="web-buyer@example.test",
        password="password",
        name="Buyer",
        role=User.Role.PARTICIPANT,
    )
    web_ticket = Ticket.objects.create(
        event=event,
        participant=participant,
        buyer_email=participant.email,
        price_cents=event.price_cents,
        status=Ticket.Status.CONFIRMED,
        checked_in=True,
    )
    partner_ticket = Ticket.objects.create(
        event=event,
        buyer_email="partner-buyer@example.test",
        price_cents=event.price_cents,
        status=Ticket.Status.CONFIRMED,
    )

    for ticket, checked_in in ((web_ticket, True), (partner_ticket, False)):
        response = client.get(f"{API_ROOT}/tickets/{ticket.pk}", **auth())
        assert response.status_code == 200
        assert response.json() == {
            "ticketId": ticket.pk,
            "code": ticket.code,
            "eventId": event.pk,
            "status": "confirmed",
            "checkedIn": checked_in,
        }

    checked_in = check_in_ticket(event_id=event.pk, code=partner_ticket.code)
    assert checked_in.checked_in is True
    refreshed = client.get(f"{API_ROOT}/tickets/{partner_ticket.pk}", **auth()).json()
    assert refreshed["checkedIn"] is True


def test_unknown_ticket_returns_exact_404(partner_data):
    client, _ = partner_data

    response = client.get(f"{API_ROOT}/tickets/tkt_unknown", **auth())

    assert response.status_code == 404
    assert response.json() == {"error": "ticket_not_found"}
