import logging
import time
from datetime import timedelta
from unittest.mock import patch

import pytest
from apps.accounts.models import User
from apps.events.models import Event
from apps.payments.gateway import gateway_decision
from apps.payments.models import PaymentAttempt
from apps.payments.tasks import (
    dispatch_payment_attempt,
    process_payment_attempt,
    reconcile_pending_payments,
)
from apps.ticketing.contracts import PurchaseCommand
from apps.ticketing.models import Ticket
from apps.ticketing.services import InvalidPurchase, create_pending_ticket, occupied_ticket_count
from celery.contrib.testing.worker import start_worker
from config.celery import app as celery_app
from django.db import transaction
from django.utils import timezone


@pytest.fixture
def payment_context(db):
    owner = User.objects.create_user(
        email="payment-owner@example.test",
        password="password",
        name="Owner",
        role=User.Role.ORGANIZER,
    )
    participant = User.objects.create_user(
        email="payment-buyer@example.test",
        password="password",
        name="Buyer",
        role=User.Role.PARTICIPANT,
    )
    event = Event.objects.create(
        owner=owner,
        name="Payment test",
        starts_at=timezone.now() + timedelta(days=10),
        location="Venue",
        capacity=10,
        price_cents=1000,
        status=Event.Status.PUBLISHED,
    )
    return event, participant


def purchase(event, participant, card):
    return create_pending_ticket(PurchaseCommand(event.pk, participant.email, participant.pk, card))


@pytest.mark.parametrize("card", ["1", "400000000000000", "40000000000000011", "40000000000000a1"])
def test_invalid_card_is_rejected_before_ticket_or_attempt(db, payment_context, card):
    event, participant = payment_context
    with pytest.raises(InvalidPurchase):
        purchase(event, participant, card)
    assert Ticket.objects.count() == 0
    assert PaymentAttempt.objects.count() == 0


@pytest.mark.parametrize(
    ("final", "approved", "minimum", "maximum"),
    [
        ("0001", True, 2, 5),
        ("0002", False, 2, 5),
        ("0003", True, 30, 40),
        ("0004", False, 30, 40),
        ("9876", False, 2, 5),
    ],
)
def test_gateway_mapping_and_test_profile_delay(final, approved, minimum, maximum):
    card = f"400000000000{final}"
    standard = gateway_decision(card, test_mode=False)
    accelerated = gateway_decision(card, test_mode=True)
    assert standard.approved is approved
    assert minimum <= standard.delay_seconds <= maximum
    assert accelerated.approved is approved
    assert accelerated.delay_seconds == 0


def test_purchase_creates_safe_outbox_and_publishes_only_opaque_id(db, payment_context, caplog):
    event, participant = payment_context
    full_card = "4000000000000001"
    result = purchase(event, participant, full_card)
    attempt = PaymentAttempt.objects.get(ticket_id=result.ticket_id)

    assert Ticket.objects.filter(pk=result.ticket_id, status=Ticket.Status.PENDING).exists()
    assert attempt.card_final == "0001"
    assert attempt.status == PaymentAttempt.Status.QUEUED
    assert attempt.delay_seconds == 0
    assert full_card not in repr(attempt.__dict__)
    assert full_card not in caplog.text
    assert full_card not in [field.name for field in PaymentAttempt._meta.fields]

    with patch("apps.payments.tasks.process_payment_attempt.apply_async") as apply_async:
        assert reconcile_pending_payments.run() == 1
    args = apply_async.call_args.kwargs["args"]
    assert args == (attempt.pk,)
    assert full_card not in repr(apply_async.call_args)


def test_payment_transition_is_idempotent_and_decline_releases_inventory(db, payment_context):
    event, participant = payment_context
    approved = purchase(event, participant, "4000000000000001")
    declined = purchase(event, participant, "4000000000000002")
    PaymentAttempt.objects.filter(ticket_id__in=(approved.ticket_id, declined.ticket_id)).update(
        due_at=timezone.now() - timedelta(seconds=1)
    )

    assert (
        process_payment_attempt.run(PaymentAttempt.objects.get(ticket_id=approved.ticket_id).pk)
        == PaymentAttempt.Status.COMPLETED
    )
    assert (
        process_payment_attempt.run(PaymentAttempt.objects.get(ticket_id=declined.ticket_id).pk)
        == PaymentAttempt.Status.COMPLETED
    )
    assert (
        process_payment_attempt.run(PaymentAttempt.objects.get(ticket_id=approved.ticket_id).pk)
        == PaymentAttempt.Status.COMPLETED
    )

    assert Ticket.objects.get(pk=approved.ticket_id).status == Ticket.Status.CONFIRMED
    assert Ticket.objects.get(pk=declined.ticket_id).status == Ticket.Status.DECLINED
    assert occupied_ticket_count(event.pk) == 1


def test_terminal_ticket_ignores_late_gateway_result(db, payment_context):
    event, participant = payment_context
    result = purchase(event, participant, "4000000000000003")
    refunded_result = purchase(event, participant, "4000000000000004")
    attempts = PaymentAttempt.objects.in_bulk(
        PaymentAttempt.objects.filter(
            ticket_id__in=(result.ticket_id, refunded_result.ticket_id)
        ).values_list("pk", flat=True)
    )
    cancelled_ticket = Ticket.objects.get(pk=result.ticket_id)
    refunded_ticket = Ticket.objects.get(pk=refunded_result.ticket_id)
    cancelled_ticket.status = Ticket.Status.CANCELLED
    cancelled_ticket.save(update_fields=("status",))
    refunded_ticket.status = Ticket.Status.REFUNDED
    refunded_ticket.save(update_fields=("status",))
    event.status = Event.Status.CANCELLED
    event.save(update_fields=("status",))
    for attempt in attempts.values():
        attempt.due_at = timezone.now() - timedelta(seconds=1)
        attempt.save(update_fields=("due_at",))

    for attempt in attempts.values():
        assert process_payment_attempt.run(attempt.pk) == PaymentAttempt.Status.IGNORED
    cancelled_ticket.refresh_from_db()
    refunded_ticket.refresh_from_db()
    assert cancelled_ticket.status == Ticket.Status.CANCELLED
    assert refunded_ticket.status == Ticket.Status.REFUNDED


@pytest.mark.django_db(transaction=True)
def test_ticket_and_payment_outbox_roll_back_together(payment_context):
    event, participant = payment_context
    with patch("apps.payments.tasks.process_payment_attempt.apply_async") as apply_async:
        with pytest.raises(RuntimeError), transaction.atomic():
            create_pending_ticket(
                PurchaseCommand(event.pk, participant.email, participant.pk, "4000000000000001")
            )
            raise RuntimeError("rollback this purchase")
    assert Ticket.objects.count() == 0
    assert PaymentAttempt.objects.count() == 0
    apply_async.assert_not_called()


def test_outbox_reconciles_after_publish_failure(db, payment_context, caplog):
    event, participant = payment_context
    result = purchase(event, participant, "4000000000000001")
    attempt = PaymentAttempt.objects.get(ticket_id=result.ticket_id)

    with patch(
        "apps.payments.tasks.process_payment_attempt.apply_async",
        side_effect=[ConnectionError("broker unavailable"), None],
    ) as apply_async:
        with caplog.at_level(logging.WARNING):
            assert not dispatch_payment_attempt(attempt.pk)
        attempt.refresh_from_db()
        assert attempt.status == PaymentAttempt.Status.QUEUED
        assert attempt.dispatched_at is None
        assert "broker unavailable" not in caplog.text

        assert dispatch_payment_attempt(attempt.pk)
        attempt.refresh_from_db()
        assert attempt.dispatched_at is not None
        assert attempt.dispatch_count == 1
        assert apply_async.call_args.kwargs["args"] == (attempt.pk,)


@pytest.mark.django_db(transaction=True)
def test_standard_delays_with_real_celery_worker_and_redis(settings):
    settings.PAYMENT_TEST_MODE = False
    eager_setting = celery_app.conf.task_always_eager
    celery_app.conf.update(task_always_eager=False)
    owner = User.objects.create_user(
        email="standard-owner@example.test",
        password="password",
        name="Owner",
        role=User.Role.ORGANIZER,
    )
    participant = User.objects.create_user(
        email="standard-buyer@example.test",
        password="password",
        name="Buyer",
        role=User.Role.PARTICIPANT,
    )
    cases = (
        ("0001", Ticket.Status.CONFIRMED, 2, 5),
        ("0002", Ticket.Status.DECLINED, 2, 5),
        ("0003", Ticket.Status.CONFIRMED, 30, 40),
        ("0004", Ticket.Status.DECLINED, 30, 40),
        ("9876", Ticket.Status.DECLINED, 2, 5),
    )
    events = [
        Event.objects.create(
            owner=owner,
            name=f"Standard {final}",
            starts_at=timezone.now() + timedelta(days=10),
            location="Venue",
            capacity=2,
            price_cents=1000,
            status=Event.Status.PUBLISHED,
        )
        for final, _, _, _ in cases
    ]

    with start_worker(
        celery_app,
        pool="threads",
        concurrency=5,
        perform_ping_check=False,
        loglevel="WARNING",
    ):
        created = []
        for event, (final, expected_status, minimum, maximum) in zip(events, cases, strict=True):
            card = f"400000000000{final}"
            started = time.monotonic()
            result = create_pending_ticket(
                PurchaseCommand(event.pk, participant.email, participant.pk, card)
            )
            response_time = time.monotonic() - started
            assert result.status == Ticket.Status.PENDING
            assert response_time < 2
            created.append((result.ticket_id, started, expected_status, minimum, maximum))

        observed_completion = {}
        deadline = time.monotonic() + 42
        while time.monotonic() < deadline:
            statuses = dict(
                Ticket.objects.filter(pk__in=[row[0] for row in created]).values_list(
                    "pk", "status"
                )
            )
            observed_at = time.monotonic()
            for ticket_id, _, expected, _, _ in created:
                if statuses.get(ticket_id) == expected:
                    observed_completion.setdefault(ticket_id, observed_at)
            if len(observed_completion) == len(created):
                break
            time.sleep(0.1)

        for ticket_id, started, expected, minimum, maximum in created:
            ticket = Ticket.objects.get(pk=ticket_id)
            elapsed = observed_completion[ticket_id] - started
            assert ticket.status == expected
            assert minimum <= elapsed <= maximum
    celery_app.conf.update(task_always_eager=eager_setting)


@pytest.mark.django_db(transaction=True)
def test_real_broker_interruption_recovers_from_database_outbox(settings):
    settings.PAYMENT_TEST_MODE = True
    eager_setting = celery_app.conf.task_always_eager
    celery_app.conf.update(task_always_eager=False)

    owner = User.objects.create_user(
        email="recovery-owner@example.test",
        password="password",
        name="Owner",
        role=User.Role.ORGANIZER,
    )
    participant = User.objects.create_user(
        email="recovery-buyer@example.test",
        password="password",
        name="Buyer",
        role=User.Role.PARTICIPANT,
    )
    event = Event.objects.create(
        owner=owner,
        name="Recovery event",
        starts_at=timezone.now() + timedelta(days=10),
        location="Venue",
        capacity=2,
        price_cents=1000,
        status=Event.Status.PUBLISHED,
    )

    try:
        started = time.monotonic()
        with patch(
            "apps.payments.tasks.process_payment_attempt.apply_async",
            side_effect=ConnectionError("broker unavailable"),
        ):
            result = create_pending_ticket(
                PurchaseCommand(event.pk, participant.email, participant.pk, "4000000000000001")
            )
        assert time.monotonic() - started < 2
        attempt = PaymentAttempt.objects.get(ticket_id=result.ticket_id)
        assert attempt.status == PaymentAttempt.Status.QUEUED
        assert attempt.dispatched_at is None
        assert PaymentAttempt.objects.filter(
            pk=attempt.pk,
            status=PaymentAttempt.Status.QUEUED,
            ticket__status=Ticket.Status.PENDING,
            dispatched_at__isnull=True,
        ).exists()

        with start_worker(
            celery_app,
            pool="threads",
            concurrency=2,
            perform_ping_check=False,
            loglevel="WARNING",
        ):
            attempt.refresh_from_db()
            assert attempt.status == PaymentAttempt.Status.QUEUED
            assert Ticket.objects.get(pk=result.ticket_id).status == Ticket.Status.PENDING
            assert list(
                PaymentAttempt.objects.filter(
                    pk=attempt.pk,
                    status=PaymentAttempt.Status.QUEUED,
                    ticket__status=Ticket.Status.PENDING,
                    dispatched_at__isnull=True,
                ).values_list("pk", flat=True)
            ) == [attempt.pk]
            with patch(
                "apps.payments.tasks.dispatch_payment_attempt", wraps=dispatch_payment_attempt
            ) as dispatch:
                reconciled = reconcile_pending_payments.run()
            assert dispatch.call_count == 1
            assert reconciled == 1, (
                f"broker={celery_app.conf.broker_url}, "
                f"attempt={PaymentAttempt.objects.get(pk=attempt.pk).status}"
            )
            deadline = time.monotonic() + 10
            while time.monotonic() < deadline:
                if Ticket.objects.get(pk=result.ticket_id).status == Ticket.Status.CONFIRMED:
                    break
                time.sleep(0.1)
        ticket = Ticket.objects.get(pk=result.ticket_id)
        attempt.refresh_from_db()
        assert ticket.status == Ticket.Status.CONFIRMED
        assert attempt.status == PaymentAttempt.Status.COMPLETED
        assert attempt.dispatch_count == 1
    finally:
        celery_app.conf.update(task_always_eager=eager_setting)
