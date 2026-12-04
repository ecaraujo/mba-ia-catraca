from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from decimal import Decimal
from threading import Barrier
from time import monotonic

import pytest
from apps.accounts.models import User
from apps.events.models import Event
from apps.events.services import cancel_event
from apps.partner_api.models import PartnerAPIKey
from apps.payments.models import PaymentAttempt
from apps.payments.tasks import process_payment_attempt
from apps.reporting.services import event_dashboard
from apps.ticketing.contracts import PurchaseCommand
from apps.ticketing.models import Ticket
from apps.ticketing.services import EventNotSellable, apply_payment_result, create_pending_ticket
from django.core.exceptions import ValidationError
from django.db import connections
from django.test import Client
from django.urls import reverse
from django.utils import timezone
from playwright.sync_api import sync_playwright

PARTNER_KEY = "test-partner-key"


@pytest.fixture
def cancellation_data(db):
    owner = User.objects.create_user(
        email="cancel-owner@example.test", password="password", name="Owner", role="organizer"
    )
    other = User.objects.create_user(
        email="cancel-other@example.test", password="password", name="Other", role="organizer"
    )
    buyer = User.objects.create_user(
        email="cancel-buyer@example.test", password="password", name="Buyer", role="participant"
    )
    PartnerAPIKey.objects.create(
        label="test", key_digest=PartnerAPIKey.digest(PARTNER_KEY), active=True
    )
    event = Event.objects.create(
        owner=owner,
        name="Cancellation event",
        starts_at=timezone.now() + timedelta(days=5),
        location="Venue",
        capacity=8,
        price_cents=10000,
        status=Event.Status.PUBLISHED,
    )
    return Client(), owner, other, buyer, event


def ticket(event, *, status, price_cents, participant=None, checked_in=False, email=None):
    return Ticket.objects.create(
        event=event,
        participant=participant,
        buyer_email=email or (participant.email if participant else "partner@example.test"),
        price_cents=price_cents,
        status=status,
        checked_in=checked_in,
    )


def test_cancel_transitions_ticket_states_and_late_gateway_cannot_reverse(cancellation_data):
    _, owner, _, buyer, event = cancellation_data
    pending = ticket(event, status=Ticket.Status.PENDING, price_cents=10000, participant=buyer)
    confirmed = ticket(event, status=Ticket.Status.CONFIRMED, price_cents=12000)
    declined = ticket(event, status=Ticket.Status.DECLINED, price_cents=9000)
    started = monotonic()

    cancel_event(event_id=event.pk, owner_id=owner.pk)

    elapsed = monotonic() - started
    event.refresh_from_db()
    pending.refresh_from_db()
    confirmed.refresh_from_db()
    declined.refresh_from_db()
    assert elapsed <= 10
    assert event.status == Event.Status.CANCELLED
    assert pending.status == Ticket.Status.CANCELLED
    assert confirmed.status == Ticket.Status.REFUNDED
    assert declined.status == Ticket.Status.DECLINED
    assert apply_payment_result(ticket_id=pending.pk, approved=True) is False
    assert apply_payment_result(ticket_id=pending.pk, approved=False) is False
    pending.refresh_from_db()
    assert pending.status == Ticket.Status.CANCELLED
    assert event_dashboard(event)["available_seats"] == 0


@pytest.mark.parametrize(
    ("card_number", "gateway_approval"),
    [("4000000000000003", True), ("4000000000000004", False)],
)
def test_real_payment_task_result_after_cancellation_is_ignored(
    cancellation_data, card_number, gateway_approval
):
    _, owner, _, _, event = cancellation_data
    result = create_pending_ticket(
        PurchaseCommand(event.pk, "slow@example.test", None, card_number)
    )
    pending = Ticket.objects.select_related("payment_attempt").get(pk=result.ticket_id)
    assert pending.payment_attempt.approved is gateway_approval

    cancel_event(event_id=event.pk, owner_id=owner.pk)
    task_result = process_payment_attempt.apply(args=(pending.payment_attempt.pk,), throw=True)

    assert task_result.result == PaymentAttempt.Status.IGNORED
    pending.refresh_from_db()
    assert pending.status == Ticket.Status.CANCELLED


def test_repeat_cancel_publish_edit_and_foreign_owner_are_rejected(cancellation_data):
    _, owner, other, _, event = cancellation_data
    cancel_event(event_id=event.pk, owner_id=owner.pk)

    with pytest.raises(ValidationError):
        cancel_event(event_id=event.pk, owner_id=owner.pk)
    with pytest.raises(Event.DoesNotExist):
        cancel_event(event_id=event.pk, owner_id=other.pk)
    with pytest.raises(ValidationError):
        from apps.events.services import publish_event

        publish_event(event_id=event.pk, owner_id=owner.pk)
    with pytest.raises(ValidationError):
        from apps.events.services import update_event

        update_event(event_id=event.pk, values={"name": "Resurrected"})


def test_dashboard_uses_ticket_states_snapshots_and_both_channels(cancellation_data):
    _, owner, _, buyer, event = cancellation_data
    event.price_cents = 99999
    event.save(update_fields=("price_cents",))
    ticket(
        event,
        status=Ticket.Status.CONFIRMED,
        price_cents=10025,
        participant=buyer,
        email="web@example.test",
    )
    ticket(event, status=Ticket.Status.CONFIRMED, price_cents=20050, checked_in=True)
    ticket(event, status=Ticket.Status.PENDING, price_cents=30000)
    ticket(event, status=Ticket.Status.PENDING, price_cents=31000, participant=buyer)
    ticket(event, status=Ticket.Status.DECLINED, price_cents=40000)
    ticket(event, status=Ticket.Status.CANCELLED, price_cents=50000)
    ticket(event, status=Ticket.Status.REFUNDED, price_cents=60000, checked_in=True)

    metrics = event_dashboard(event)

    assert metrics == {
        "confirmed": 2,
        "pending": 2,
        "check_ins": 1,
        "refunded": 1,
        "revenue_cents": 30075,
        "available_seats": 4,
        "revenue_display": Decimal("300.75"),
    }
    assert str(metrics["revenue_display"]) == "300.75"


def test_partner_ticket_flows_through_inventory_checkin_cancellation_and_dashboard(
    cancellation_data,
):
    client, owner, _, _, event = cancellation_data
    partner_purchase = client.post(
        f"/api/partner/events/{event.pk}/purchases",
        data={"buyerEmail": "partner@example.test", "cardNumber": "4000000000000001"},
        content_type="application/json",
        HTTP_X_API_KEY=PARTNER_KEY,
    )
    assert partner_purchase.status_code == 202
    ticket_id = partner_purchase.json()["ticketId"]
    partner_ticket = Ticket.objects.get(pk=ticket_id)
    partner_ticket.status = Ticket.Status.CONFIRMED
    partner_ticket.save(update_fields=("status",))

    listing = client.get("/api/partner/events", HTTP_X_API_KEY=PARTNER_KEY).json()
    assert listing[0]["availableSeats"] == 7
    dashboard_before = event_dashboard(event)
    assert dashboard_before["confirmed"] == 1
    assert dashboard_before["revenue_cents"] == event.price_cents

    client.force_login(owner)
    check_in = client.post(f"/organizer/events/{event.pk}/check-in/", {"code": partner_ticket.code})
    assert check_in.status_code == 302
    partner_ticket.refresh_from_db()
    assert partner_ticket.checked_in is True

    response = client.post(f"/organizer/events/{event.pk}/cancel/")
    assert response.status_code == 302
    partner_ticket.refresh_from_db()
    assert partner_ticket.status == Ticket.Status.REFUNDED
    api_ticket = client.get(f"/api/partner/tickets/{ticket_id}", HTTP_X_API_KEY=PARTNER_KEY)
    assert api_ticket.json()["status"] == "refunded"
    assert api_ticket.json()["checkedIn"] is True
    metrics_after = event_dashboard(event)
    assert metrics_after["confirmed"] == 0
    assert metrics_after["check_ins"] == 0
    assert metrics_after["refunded"] == 1
    assert metrics_after["revenue_cents"] == 0
    assert metrics_after["available_seats"] == 0
    assert b"Cancellation event" not in client.get("/").content
    assert client.get("/api/partner/events", HTTP_X_API_KEY=PARTNER_KEY).json() == []
    unavailable = client.post(
        f"/api/partner/events/{event.pk}/purchases",
        data={"buyerEmail": "again@example.test", "cardNumber": "4000000000000001"},
        content_type="application/json",
        HTTP_X_API_KEY=PARTNER_KEY,
    )
    assert unavailable.status_code == 404
    assert unavailable.json() == {"error": "event_not_available"}


def test_dashboard_and_cancellation_are_scoped_to_owner(cancellation_data):
    client, owner, other, _, event = cancellation_data
    ticket(event, status=Ticket.Status.CONFIRMED, price_cents=20000)
    client.force_login(other)

    response = client.get(f"/organizer/events/{event.pk}/")
    cancel_response = client.post(f"/organizer/events/{event.pk}/cancel/")

    assert response.status_code == 404
    assert cancel_response.status_code == 404
    event.refresh_from_db()
    assert event.status == Event.Status.PUBLISHED
    assert owner != other


def test_owner_management_page_renders_dashboard_metrics(cancellation_data):
    client, owner, _, buyer, event = cancellation_data
    ticket(
        event,
        status=Ticket.Status.CONFIRMED,
        price_cents=12025,
        participant=buyer,
    )
    client.force_login(owner)

    response = client.get(f"/organizer/events/{event.pk}/")

    assert response.status_code == 200
    assert b"Painel do evento" in response.content
    assert b"Confirmados" in response.content
    assert b"R$ 120,25" in response.content


@pytest.mark.django_db(transaction=True)
def test_playwright_cancellation_updates_panel_storefront_and_partner_api(live_server):
    owner = User.objects.create_user(
        email="e2e-owner@example.test",
        password="e2e-password",
        name="E2E Owner",
        role="organizer",
    )
    PartnerAPIKey.objects.create(
        label="e2e",
        key_digest=PartnerAPIKey.digest(PARTNER_KEY),
        active=True,
    )
    event = Event.objects.create(
        owner=owner,
        name="Browser cancellation event",
        starts_at=timezone.now() + timedelta(days=5),
        location="Venue",
        capacity=4,
        price_cents=10000,
        status=Event.Status.PUBLISHED,
    )
    confirmed = ticket(
        event,
        status=Ticket.Status.CONFIRMED,
        price_cents=10000,
        checked_in=True,
    )
    pending = ticket(event, status=Ticket.Status.PENDING, price_cents=12000)

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        page = browser.new_page()
        page.goto(f"{live_server.url}{reverse('accounts:login')}")
        page.get_by_label("E-mail").fill(owner.email)
        page.get_by_label("Senha").fill("e2e-password")
        page.get_by_role("button", name="Entrar").click()

        page.goto(f"{live_server.url}{reverse('events:manage', args=(event.pk,))}")
        assert page.locator("dd").all_text_contents() == ["1", "1", "1", "2", "R$ 100,00", "0"]
        page.get_by_role("button", name="Cancelar evento").click()

        assert page.locator("dd").all_text_contents() == ["0", "0", "0", "0", "R$ 0,00", "1"]
        assert "Evento cancelado" in page.locator("main").inner_text()

        # The step-14 check happens after waiting for the late gateway result,
        # so the cancelled message must survive a fresh GET without flash state.
        page.reload()
        assert page.get_by_text("Evento cancelado", exact=True).count() == 1
        assert page.get_by_label("Código do ingresso").count() == 0
        assert page.get_by_role("link", name="Meus eventos").is_visible()

        page.goto(f"{live_server.url}{reverse('events:storefront')}")
        assert "Browser cancellation event" not in page.locator("body").inner_text()
        api_events = page.request.get(
            f"{live_server.url}/api/partner/events",
            headers={"X-Api-Key": PARTNER_KEY},
        )
        assert api_events.status == 200
        assert api_events.json() == []
        unavailable = page.request.post(
            f"{live_server.url}/api/partner/events/{event.pk}/purchases",
            headers={"X-Api-Key": PARTNER_KEY},
            data={"buyerEmail": "after-cancel@example.test", "cardNumber": "4000000000000001"},
        )
        assert unavailable.status == 404
        assert unavailable.json() == {"error": "event_not_available"}
        browser.close()

    confirmed.refresh_from_db()
    pending.refresh_from_db()
    assert confirmed.status == Ticket.Status.REFUNDED
    assert pending.status == Ticket.Status.CANCELLED


def test_purchase_and_cancellation_race_respects_event_lock_order(transactional_db, monkeypatch):
    monkeypatch.setattr("apps.payments.services._dispatch", lambda _attempt_id: None)
    owner = User.objects.create_user(
        email="race-owner@example.test", password="password", name="Owner", role="organizer"
    )
    event = Event.objects.create(
        owner=owner,
        name="Race",
        starts_at=timezone.now() + timedelta(days=5),
        location="Venue",
        capacity=1,
        price_cents=10000,
        status=Event.Status.PUBLISHED,
    )
    barrier = Barrier(2)

    def buy():
        barrier.wait()
        try:
            return create_pending_ticket(
                PurchaseCommand(event.pk, "race@example.test", None, "4000000000000001")
            )
        except EventNotSellable:
            return None
        finally:
            connections.close_all()

    def cancel():
        barrier.wait()
        try:
            return cancel_event(event_id=event.pk, owner_id=owner.pk)
        finally:
            connections.close_all()

    with ThreadPoolExecutor(max_workers=2) as pool:
        purchase_future = pool.submit(buy)
        cancel_future = pool.submit(cancel)
        purchase_future.result(timeout=15)
        cancel_future.result(timeout=15)

    event.refresh_from_db()
    assert event.status == Event.Status.CANCELLED
    assert not Ticket.objects.filter(
        event=event, status__in=(Ticket.Status.PENDING, Ticket.Status.CONFIRMED)
    ).exists()
