from datetime import timedelta

from django.db import transaction
from django.utils import timezone

from .gateway import gateway_decision
from .models import PaymentAttempt


def create_payment_attempt(ticket, card_number, *, using="default"):
    decision = gateway_decision(card_number)
    attempt = PaymentAttempt.objects.using(using).create(
        ticket=ticket,
        card_final=card_number[-4:],
        approved=decision.approved,
        delay_seconds=decision.delay_seconds,
        due_at=timezone.now() + timedelta(seconds=decision.delay_seconds),
    )
    transaction.on_commit(lambda attempt_id=attempt.pk: _dispatch(attempt_id), using=using)
    return attempt


def _dispatch(attempt_id):
    from .tasks import dispatch_payment_attempt

    dispatch_payment_attempt(attempt_id)
