import os

from django.core.management.base import BaseCommand
from django.db import transaction

from apps.accounts.models import User
from apps.partner_api.models import PartnerAPIKey


class Command(BaseCommand):
    help = "Create or refresh the local-only Catraca evaluator identities and partner key."

    @transaction.atomic
    def handle(self, *args, **options):
        accounts = [
            (
                os.environ["CATRACA_ORGANIZER_A_EMAIL"],
                os.environ["CATRACA_ORGANIZER_A_PASSWORD"],
                "Organizador A",
                User.Role.ORGANIZER,
            ),
            (
                os.environ["CATRACA_ORGANIZER_B_EMAIL"],
                os.environ["CATRACA_ORGANIZER_B_PASSWORD"],
                "Organizador B",
                User.Role.ORGANIZER,
            ),
            (
                os.environ["CATRACA_PARTICIPANT_EMAIL"],
                os.environ["CATRACA_PARTICIPANT_PASSWORD"],
                "Participante da seed",
                User.Role.PARTICIPANT,
            ),
        ]

        for email, password, name, role in accounts:
            user, _created = User.objects.get_or_create(
                email=User.objects.normalize_email(email),
                defaults={"name": name, "role": role},
            )
            user.name = name
            user.role = role
            user.is_active = True
            user.set_password(password)
            user.save(update_fields=["name", "role", "is_active", "password"])

        raw_key = os.environ["CATRACA_PARTNER_API_KEY"]
        PartnerAPIKey.objects.update_or_create(
            label="local-evaluator",
            defaults={"key_digest": PartnerAPIKey.digest(raw_key), "active": True},
        )
        self.stdout.write(self.style.SUCCESS("Local seed is ready."))
