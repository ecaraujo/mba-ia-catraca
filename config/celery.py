import os

from celery import Celery

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.dev")

app = Celery("catraca")
app.config_from_object("django.conf:settings", namespace="CELERY")
app.autodiscover_tasks()
app.conf.beat_schedule = {
    "reconcile-pending-payment-outbox": {
        "task": "apps.payments.tasks.reconcile_pending_payments",
        "schedule": 10.0,
    }
}
