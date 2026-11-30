from .base import *  # noqa: F403

PASSWORD_HASHERS = ["django.contrib.auth.hashers.MD5PasswordHasher"]
CELERY_TASK_ALWAYS_EAGER = True
CELERY_TASK_EAGER_PROPAGATES = True
ROOT_URLCONF = "tests.urls"
PAYMENT_TEST_MODE = True
PAYMENT_RECONCILE_STALE_SECONDS = 1
