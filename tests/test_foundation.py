import hashlib
from io import StringIO

import pytest
from apps.accounts.models import User
from apps.partner_api.models import PartnerAPIKey
from django.core.management import call_command
from django.test import Client


def test_health_endpoint_is_available():
    response = Client().get("/health/")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


@pytest.mark.django_db
def test_local_seed_is_idempotent_and_hashes_partner_key(monkeypatch):
    seeded_values = {
        "CATRACA_ORGANIZER_A_EMAIL": "organizador.a@example.test",
        "CATRACA_ORGANIZER_A_PASSWORD": "organizador-a-local",
        "CATRACA_ORGANIZER_B_EMAIL": "organizador.b@example.test",
        "CATRACA_ORGANIZER_B_PASSWORD": "organizador-b-local",
        "CATRACA_PARTICIPANT_EMAIL": "participante@example.test",
        "CATRACA_PARTICIPANT_PASSWORD": "participante-local",
        "CATRACA_PARTNER_API_KEY": "catraca-partner-local-key",
    }
    for key, value in seeded_values.items():
        monkeypatch.setenv(key, value)

    call_command("seed_local", stdout=StringIO())
    call_command("seed_local", stdout=StringIO())

    organizers = User.objects.filter(role=User.Role.ORGANIZER)
    participants = User.objects.filter(role=User.Role.PARTICIPANT)
    assert organizers.count() == 2
    assert participants.count() == 1
    assert organizers.get(email=seeded_values["CATRACA_ORGANIZER_A_EMAIL"]).check_password(
        seeded_values["CATRACA_ORGANIZER_A_PASSWORD"]
    )
    assert organizers.get(email=seeded_values["CATRACA_ORGANIZER_B_EMAIL"]).check_password(
        seeded_values["CATRACA_ORGANIZER_B_PASSWORD"]
    )
    assert participants.get(email=seeded_values["CATRACA_PARTICIPANT_EMAIL"]).check_password(
        seeded_values["CATRACA_PARTICIPANT_PASSWORD"]
    )

    api_key = PartnerAPIKey.objects.get(label="local-evaluator")
    expected_digest = hashlib.sha256(seeded_values["CATRACA_PARTNER_API_KEY"].encode()).hexdigest()
    assert api_key.key_digest == expected_digest
    assert seeded_values["CATRACA_PARTNER_API_KEY"] not in api_key.key_digest
