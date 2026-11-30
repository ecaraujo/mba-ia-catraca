import logging
from datetime import timedelta

from django.conf import settings
from django.db import OperationalError, transaction
from django.db.models import F, Q
from django.utils import timezone

from apps.events.models import Event
from apps.ticketing.models import Ticket
from apps.ticketing.services import apply_payment_result
from celery import shared_task

from .models import PaymentAttempt

logger = logging.getLogger(__name__)


def dispatch_payment_attempt(attempt_id):
    """Publish only the opaque attempt ID, leaving durable work in PostgreSQL on failure."""
    attempt = (
        PaymentAttempt.objects.select_related("ticket")
        .filter(pk=attempt_id, status=PaymentAttempt.Status.QUEUED)
        .first()
    )
    if attempt is None or attempt.ticket.status != Ticket.Status.PENDING:
        return False

    try:
        process_payment_attempt.apply_async(
            args=(attempt.pk,),
            eta=attempt.due_at,
            task_id=str(attempt.idempotency_key),
            retry=False,
        )
    except Exception as exc:
        logger.warning(
            "Payment dispatch deferred; attempt_id=%s error_type=%s",
            attempt.pk,
            type(exc).__name__,
        )
        return False

    PaymentAttempt.objects.filter(pk=attempt.pk, status=PaymentAttempt.Status.QUEUED).update(
        dispatched_at=timezone.now(), dispatch_count=F("dispatch_count") + 1
    )
    return True


@shared_task
def reconcile_pending_payments():
    stale_before = timezone.now() - timedelta(seconds=settings.PAYMENT_RECONCILE_STALE_SECONDS)
    stranded = (
        PaymentAttempt.objects.filter(
            status=PaymentAttempt.Status.QUEUED,
            ticket__status=Ticket.Status.PENDING,
        )
        .filter(Q(dispatched_at__isnull=True) | Q(dispatched_at__lt=stale_before))
        .order_by("created_at")
        .values_list("pk", flat=True)[:100]
    )
    return sum(dispatch_payment_attempt(attempt_id) for attempt_id in stranded)


@shared_task(
    bind=True,
    acks_late=True,
    reject_on_worker_lost=True,
    autoretry_for=(OperationalError,),
    retry_backoff=True,
    retry_kwargs={"max_retries": 8},
)
def process_payment_attempt(self, attempt_id):
    event_id = (
        PaymentAttempt.objects.filter(pk=attempt_id)
        .values_list("ticket__event_id", flat=True)
        .first()
    )
    if event_id is None:
        return "missing"

    with transaction.atomic():
        event = Event.objects.select_for_update().filter(pk=event_id).first()
        ticket = Ticket.objects.select_for_update().filter(payment_attempt__pk=attempt_id).first()
        attempt = PaymentAttempt.objects.select_for_update().filter(pk=attempt_id).first()
        if attempt is None:
            return "missing"
        if attempt.status != PaymentAttempt.Status.QUEUED:
            return attempt.status
        if ticket is None or ticket.status != Ticket.Status.PENDING:
            attempt.status = PaymentAttempt.Status.IGNORED
            attempt.completed_at = timezone.now()
            attempt.save(update_fields=("status", "completed_at", "updated_at"))
            return attempt.status
        if event is None or event.status != Event.Status.PUBLISHED:
            attempt.status = PaymentAttempt.Status.IGNORED
            attempt.completed_at = timezone.now()
            attempt.save(update_fields=("status", "completed_at", "updated_at"))
            return attempt.status
        if timezone.now() < attempt.due_at:
            transaction.on_commit(lambda: dispatch_payment_attempt(attempt.pk))
            return "rescheduled"

        changed = apply_payment_result(ticket_id=ticket.pk, approved=attempt.approved)
        attempt.status = (
            PaymentAttempt.Status.COMPLETED if changed else PaymentAttempt.Status.IGNORED
        )
        attempt.completed_at = timezone.now()
        attempt.save(update_fields=("status", "completed_at", "updated_at"))
        return attempt.status
