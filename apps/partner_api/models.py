import hashlib

from django.db import models


class PartnerAPIKey(models.Model):
    label = models.CharField(max_length=100, unique=True)
    key_digest = models.CharField(max_length=64, unique=True)
    active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    @staticmethod
    def digest(raw_key):
        return hashlib.sha256(raw_key.encode("utf-8")).hexdigest()

    def __str__(self):
        return self.label
