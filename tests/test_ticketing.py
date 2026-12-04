import json
from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from threading import Barrier
from urllib.error import HTTPError
from urllib.request import Request, urlopen

import pytest
from apps.accounts.models import User
from apps.events.models import Event
from apps.events.services import update_event
from apps.ticketing.contracts import PurchaseCommand
from apps.ticketing.models import Ticket
from apps.ticketing.services import (
    EventNotSellable,
    InvalidPurchase,
    SoldOut,
    apply_payment_result,
    available_seats,
    check_in_ticket,
    create_pending_ticket,
    occupied_ticket_count,
    participant_tickets,
)
from django.core.exceptions import ValidationError
from django.core.servers.basehttp import ThreadedWSGIServer
from django.db import IntegrityError, transaction
from django.test import Client
from django.test.testcases import LiveServerThread
from django.utils import timezone


class ConcurrentTestServer(ThreadedWSGIServer):
    request_queue_size = 64


LiveServerThread.server_class = ConcurrentTestServer


@pytest.fixture
def identities(db):
    organizer = User.objects.create_user(
        email="owner@example.test", password="password", name="Owner", role="organizer"
    )
    participant = User.objects.create_user(
        email="buyer@example.test", password="password", name="Buyer", role="participant"
    )
    other = User.objects.create_user(
        email="other@example.test", password="password", name="Other", role="participant"
    )
    return organizer, participant, other


def make_event(owner, *, capacity=3, price=1000, status=Event.Status.PUBLISHED, name="Show"):
    return Event.objects.create(
        owner=owner,
        name=name,
        starts_at=timezone.now() + timedelta(days=10),
        location="Venue",
        capacity=capacity,
        price_cents=price,
        status=status,
    )


def command(event, participant=None, card="4000000000000001", email="buyer@example.test"):
    return PurchaseCommand(event.pk, email, participant.pk if participant else None, card)


def test_purchase_snapshots_price_and_participant_list_is_private(db, identities):
    owner, buyer, other = identities
    event = make_event(owner, price=1250)
    ticket = create_pending_ticket(command(event, buyer))
    event.price_cents = 2500
    event.save(update_fields=("price_cents",))

    stored = Ticket.objects.get(pk=ticket.ticket_id)
    assert stored.status == Ticket.Status.PENDING
    assert stored.price_cents == 1250
    assert stored.participant_id == buyer.pk
    assert list(participant_tickets(buyer)) == [stored]
    assert list(participant_tickets(other)) == []


def test_database_constraints_enforce_unique_code_status_and_positive_snapshot(db, identities):
    owner, buyer, _ = identities
    event = make_event(owner)
    ticket = Ticket.objects.create(
        event=event, participant=buyer, buyer_email=buyer.email, price_cents=1000
    )
    with pytest.raises(IntegrityError), transaction.atomic():
        Ticket.objects.create(
            event=event,
            participant=buyer,
            buyer_email=buyer.email,
            price_cents=1000,
            code=ticket.code,
        )
    with pytest.raises(IntegrityError), transaction.atomic():
        Ticket.objects.create(
            event=event,
            participant=buyer,
            buyer_email=buyer.email,
            price_cents=0,
        )
    with pytest.raises(IntegrityError), transaction.atomic():
        Ticket.objects.filter(pk=ticket.pk).update(status="unknown")


def test_purchase_rejects_invalid_card_and_non_sellable_event(db, identities):
    owner, _, _ = identities
    event = make_event(owner)
    with pytest.raises(InvalidPurchase):
        create_pending_ticket(command(event, card="123"))
    draft = make_event(owner, status=Event.Status.DRAFT)
    with pytest.raises(EventNotSellable):
        create_pending_ticket(command(draft))
    assert Ticket.objects.count() == 0


def test_pending_confirmed_and_declined_inventory_semantics(db, identities):
    owner, buyer, _ = identities
    event = make_event(owner, capacity=3)
    pending = create_pending_ticket(command(event, buyer))
    assert occupied_ticket_count(event.pk) == 1
    assert available_seats(event) == 2
    ticket = Ticket.objects.get(pk=pending.ticket_id)
    ticket.status = Ticket.Status.DECLINED
    ticket.save(update_fields=("status",))
    assert occupied_ticket_count(event.pk) == 0
    ticket.status = Ticket.Status.CONFIRMED
    ticket.save(update_fields=("status",))
    ticket.checked_in = True
    ticket.save(update_fields=("checked_in",))
    assert occupied_ticket_count(event.pk) == 1


def test_payment_consumer_contract_is_pending_only_and_releases_declines(db, identities):
    owner, buyer, _ = identities
    event = make_event(owner, capacity=2)
    approved = create_pending_ticket(command(event, buyer, email="approved@example.test"))
    declined = create_pending_ticket(command(event, buyer, email="declined@example.test"))
    assert apply_payment_result(ticket_id=approved.ticket_id, approved=True)
    assert apply_payment_result(ticket_id=declined.ticket_id, approved=False)
    assert occupied_ticket_count(event.pk) == 1
    assert not apply_payment_result(ticket_id=approved.ticket_id, approved=False)
    assert Ticket.objects.get(pk=approved.ticket_id).status == Ticket.Status.CONFIRMED


@pytest.mark.parametrize(
    ("event_status", "ticket_status", "checked_in", "expected"),
    [
        (Event.Status.PUBLISHED, Ticket.Status.PENDING, False, "Ingresso não confirmado"),
        (Event.Status.PUBLISHED, Ticket.Status.DECLINED, False, "Ingresso não confirmado"),
        (Event.Status.CANCELLED, Ticket.Status.CONFIRMED, False, "Evento cancelado"),
        (Event.Status.PUBLISHED, Ticket.Status.CONFIRMED, True, "Ingresso já utilizado"),
        (Event.Status.PUBLISHED, Ticket.Status.CONFIRMED, False, "Entrada liberada"),
    ],
)
def test_checkin_order_and_status_independence(
    db, identities, event_status, ticket_status, checked_in, expected
):
    owner, buyer, _ = identities
    event = make_event(owner, status=event_status)
    ticket = Ticket.objects.create(
        event=event,
        participant=buyer,
        buyer_email=buyer.email,
        price_cents=event.price_cents,
        status=ticket_status,
        checked_in=checked_in,
    )
    result = check_in_ticket(event_id=event.pk, code=f"  {ticket.code.lower()}  ")
    assert result.message == expected
    ticket.refresh_from_db()
    assert ticket.status == ticket_status
    if expected == "Entrada liberada":
        assert ticket.checked_in is True


def test_invalid_and_other_event_codes_have_exact_message(db, identities):
    owner, buyer, _ = identities
    event = make_event(owner)
    other_event = make_event(owner)
    ticket = Ticket.objects.create(
        event=other_event, participant=buyer, buyer_email=buyer.email, price_cents=1000
    )
    for code in ("XXXXXXXX", ticket.code):
        assert check_in_ticket(event_id=event.pk, code=code).message == (
            "Ingresso inválido para este evento"
        )


def test_simultaneous_check_in_only_releases_one_entry(transactional_db, identities):
    from concurrent.futures import ThreadPoolExecutor

    owner, buyer, _ = identities
    event = make_event(owner)
    ticket = Ticket.objects.create(
        event=event,
        participant=buyer,
        buyer_email=buyer.email,
        price_cents=event.price_cents,
        status=Ticket.Status.CONFIRMED,
    )
    barrier = Barrier(2)

    def check_in():
        from django.db import close_old_connections

        close_old_connections()
        barrier.wait()
        try:
            return check_in_ticket(event_id=event.pk, code=ticket.code).message
        finally:
            close_old_connections()

    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(lambda _: check_in(), range(2)))
    assert results.count("Entrada liberada") == 1
    assert results.count("Ingresso já utilizado") == 1
    ticket.refresh_from_db()
    assert ticket.status == Ticket.Status.CONFIRMED
    assert ticket.checked_in is True


def test_storefront_purchase_and_sold_out_ui(db, identities):
    owner, buyer, _ = identities
    event = make_event(owner, capacity=1)
    client = Client()
    client.force_login(buyer)
    response = client.post(f"/events/{event.pk}/purchase/", {"card_number": "4000000000000001"})
    assert response.status_code == 302
    assert Ticket.objects.filter(event=event, status=Ticket.Status.PENDING).count() == 1
    assert b"Meus ingressos" in client.get("/tickets/").content
    assert b"4000000000000001" not in client.get("/tickets/").content
    response = client.get("/")
    assert b"Ingressos esgotados" in response.content
    assert b"Comprar ingresso" not in response.content
    with pytest.raises(SoldOut):
        create_pending_ticket(command(event, buyer))


def test_capacity_edit_and_purchase_preserve_inventory_bound(transactional_db, identities):
    owner, buyer, _ = identities
    event = make_event(owner, capacity=2)
    create_pending_ticket(command(event, buyer, email="first@example.test"))
    barrier = Barrier(2)

    def buy():
        from django.db import close_old_connections

        close_old_connections()
        barrier.wait()
        try:
            return create_pending_ticket(command(event, buyer, email="second@example.test"))
        except SoldOut:
            return None
        finally:
            close_old_connections()

    def reduce_capacity():
        from django.db import close_old_connections

        close_old_connections()
        barrier.wait()
        try:
            return update_event(event_id=event.pk, values={"capacity": 1})
        except ValidationError:
            return None
        finally:
            close_old_connections()

    with ThreadPoolExecutor(max_workers=2) as pool:
        list(pool.map(lambda function: function(), (buy, reduce_capacity)))
    event.refresh_from_db()
    assert occupied_ticket_count(event.pk) <= event.capacity


def test_concurrent_http_sales_two_fresh_events(live_server, transactional_db, identities):
    owner, _, _ = identities

    def run_round(round_number):
        event = make_event(owner, capacity=5, name=f"Concurrency {round_number}")
        barrier = Barrier(30)

        def request_purchase(index):
            barrier.wait()
            request = Request(
                f"{live_server.url}/__test__/events/{event.pk}/purchases/",
                data=(
                    f'{{"buyerEmail":"buyer{index}@example.test","cardNumber":"4000000000000001"}}'
                ).encode(),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            try:
                with urlopen(request, timeout=20) as response:
                    return response.status, response.read()
            except HTTPError as error:
                return error.code, error.read()

        with ThreadPoolExecutor(max_workers=30) as pool:
            results = list(pool.map(request_purchase, range(30)))
        assert [status for status, _ in results].count(202) == 5
        assert [status for status, _ in results].count(409) == 25
        accepted = [json.loads(body) for status, body in results if status == 202]
        assert len({ticket["code"] for ticket in accepted}) == 5
        assert all(ticket["status"] == "pending" for ticket in accepted)
        assert all(
            json_body == b'{"error": "sold_out"}' for status, json_body in results if status == 409
        )
        event.refresh_from_db()
        assert occupied_ticket_count(event.pk) == 5
        assert occupied_ticket_count(event.pk) <= event.capacity

    run_round(1)
    run_round(2)


def test_duplicate_http_submissions_are_bounded_by_inventory(
    live_server, transactional_db, identities
):
    owner, _, _ = identities
    event = make_event(owner, capacity=1, name="Duplicate submissions")
    barrier = Barrier(2)

    def submit_same_purchase():
        barrier.wait()
        request = Request(
            f"{live_server.url}/__test__/events/{event.pk}/purchases/",
            data=b'{"buyerEmail":"same@example.test","cardNumber":"4000000000000001"}',
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urlopen(request, timeout=20) as response:
                return response.status
        except HTTPError as error:
            return error.code

    with ThreadPoolExecutor(max_workers=2) as pool:
        statuses = list(pool.map(lambda _: submit_same_purchase(), range(2)))
    assert statuses.count(202) == 1
    assert statuses.count(409) == 1
    assert Ticket.objects.filter(event=event).count() == 1
    assert occupied_ticket_count(event.pk) == 1
