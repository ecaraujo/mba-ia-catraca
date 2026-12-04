from datetime import timedelta
from decimal import Decimal

import pytest
from apps.accounts.models import User
from apps.events.forms import EventForm
from apps.events.models import Event, event_identifier, sellable_events
from apps.events.services import publish_event, update_event
from apps.ticketing.models import Ticket
from django.core.exceptions import ValidationError
from django.test import Client
from django.utils import timezone


@pytest.fixture
def organizer(db):
    return User.objects.create_user(
        email="organizer@example.test",
        password="test-password",
        name="Organizer",
        role=User.Role.ORGANIZER,
    )


def valid_data(**overrides):
    values = {
        "name": "Jazz no Porão",
        "starts_at": (timezone.now() + timedelta(days=10)).strftime("%Y-%m-%dT%H:%M"),
        "location": "São Paulo",
        "capacity": "10",
        "price": "25.90",
    }
    values.update(overrides)
    return values


def test_identifier_and_draft_defaults(organizer):
    event = Event.objects.create(
        owner=organizer,
        name="Show",
        starts_at=timezone.now() + timedelta(days=1),
        location="Venue",
        capacity=1,
        price_cents=100,
    )
    assert event.pk.startswith("evt_")
    assert len(event.pk) == 16
    assert event.status == Event.Status.DRAFT
    assert event_identifier().startswith("evt_")


@pytest.mark.parametrize(
    "overrides",
    [
        {
            "starts_at": timezone.localtime(timezone.now() - timedelta(minutes=1)).strftime(
                "%Y-%m-%dT%H:%M"
            )
        },
        {"capacity": "0"},
        {"capacity": "1.5"},
        {"price": "0"},
        {"price": "0.001"},
        {"name": ""},
        {"location": ""},
    ],
)
def test_event_form_rejects_invalid_values(organizer, overrides):
    form = EventForm(valid_data(**overrides))
    assert not form.is_valid()


def test_event_form_converts_price_exactly(organizer):
    form = EventForm(valid_data())
    assert form.is_valid(), form.errors
    event = form.save(commit=False)
    event.owner = organizer
    event.save()
    assert event.price_cents == 2590
    assert event.price_display == Decimal("25.9")


def test_public_query_only_returns_published(organizer):
    common = {
        "owner": organizer,
        "starts_at": timezone.now() + timedelta(days=1),
        "location": "Venue",
        "capacity": 2,
        "price_cents": 100,
    }
    draft = Event.objects.create(name="Draft", **common)
    published = Event.objects.create(name="Published", status=Event.Status.PUBLISHED, **common)
    assert list(sellable_events()) == [published]
    assert draft not in sellable_events()


def test_storefront_only_renders_published_events(organizer):
    common = {
        "owner": organizer,
        "starts_at": timezone.now() + timedelta(days=1),
        "location": "Venue",
        "capacity": 2,
        "price_cents": 100,
    }
    Event.objects.create(name="Hidden draft name", **common)
    Event.objects.create(name="Visible published name", status=Event.Status.PUBLISHED, **common)

    response = Client().get("/")

    assert response.status_code == 200
    assert b"Visible published name" in response.content
    assert b"Hidden draft name" not in response.content


def test_publish_and_edit_lifecycle(organizer):
    event = Event.objects.create(
        owner=organizer,
        name="Draft",
        starts_at=timezone.now() + timedelta(days=1),
        location="Venue",
        capacity=2,
        price_cents=100,
    )
    publish_event(event_id=event.pk, owner_id=organizer.pk)
    event.refresh_from_db()
    assert event.status == Event.Status.PUBLISHED
    update_event(event_id=event.pk, values={"price_cents": 250})
    event.refresh_from_db()
    assert event.price_cents == 250


def test_capacity_cannot_drop_below_real_occupied_tickets(organizer):
    event = Event.objects.create(
        owner=organizer,
        name="Show",
        starts_at=timezone.now() + timedelta(days=1),
        location="Venue",
        capacity=5,
        price_cents=100,
    )
    Ticket.objects.create(
        event=event,
        buyer_email="pending@example.test",
        price_cents=100,
        status=Ticket.Status.PENDING,
    )
    Ticket.objects.create(
        event=event,
        buyer_email="confirmed@example.test",
        price_cents=100,
        status=Ticket.Status.CONFIRMED,
    )
    Ticket.objects.create(
        event=event,
        buyer_email="another-pending@example.test",
        price_cents=100,
        status=Ticket.Status.PENDING,
    )
    Ticket.objects.create(
        event=event,
        buyer_email="declined@example.test",
        price_cents=100,
        status=Ticket.Status.DECLINED,
    )

    assert event.available_seats == 2
    with pytest.raises(ValidationError):
        update_event(event_id=event.pk, values={"capacity": 2})
    event.refresh_from_db()
    assert event.capacity == 5

    update_event(event_id=event.pk, values={"capacity": 6})
    event.refresh_from_db()
    assert event.capacity == 6
    assert event.available_seats == 3


def test_cancelled_event_cannot_be_edited(organizer):
    event = Event.objects.create(
        owner=organizer,
        name="Cancelled",
        starts_at=timezone.now() + timedelta(days=1),
        location="Venue",
        capacity=2,
        price_cents=100,
        status=Event.Status.CANCELLED,
    )
    with pytest.raises(ValidationError):
        update_event(event_id=event.pk, values={"name": "Changed"})
    event.refresh_from_db()
    assert event.name == "Cancelled"


def test_management_url_is_scoped_to_owner(organizer):
    other = User.objects.create_user(
        email="other@example.test",
        password="test-password",
        name="Other",
        role=User.Role.ORGANIZER,
    )
    event = Event.objects.create(
        owner=organizer,
        name="Private event title",
        starts_at=timezone.now() + timedelta(days=1),
        location="Private venue",
        capacity=2,
        price_cents=100,
    )
    owner_client = Client()
    owner_client.force_login(organizer)
    owner_response = owner_client.get(f"/organizer/events/{event.pk}/")
    assert owner_response.status_code == 200
    assert b"Private event title" in owner_response.content

    other_client = Client()
    other_client.force_login(other)
    response = other_client.post(
        f"/organizer/events/{event.pk}/",
        {"name": "Changed", "capacity": "5", "price": "2.00"},
    )
    assert response.status_code == 404
    assert b"Private event title" not in response.content
    event.refresh_from_db()
    assert event.name == "Private event title"

    participant = User.objects.create_user(
        email="participant@example.test",
        password="test-password",
        name="Participant",
        role=User.Role.PARTICIPANT,
    )
    participant_client = Client()
    participant_client.force_login(participant)
    assert participant_client.get(f"/organizer/events/{event.pk}/").status_code == 403
    assert Client().get(f"/organizer/events/{event.pk}/").status_code == 302


def test_management_form_preserves_start_time_when_editing(organizer):
    event = Event.objects.create(
        owner=organizer,
        name="Editable event",
        starts_at=timezone.now() + timedelta(days=10),
        location="Venue",
        capacity=2,
        price_cents=10000,
        status=Event.Status.PUBLISHED,
    )
    client = Client()
    client.force_login(organizer)

    response = client.get(f"/organizer/events/{event.pk}/")

    starts_at_input = timezone.localtime(event.starts_at).strftime("%Y-%m-%dT%H:%M")
    assert response.status_code == 200
    assert f'value="{starts_at_input}"'.encode() in response.content

    update_response = client.post(
        f"/organizer/events/{event.pk}/",
        {
            "name": event.name,
            "starts_at": starts_at_input,
            "location": event.location,
            "capacity": "3",
            "price": "150.00",
        },
    )

    event.refresh_from_db()
    assert update_response.status_code == 302
    assert event.capacity == 3
    assert event.price_cents == 15000


def test_rejected_capacity_edit_renders_saved_event_values_and_error(organizer):
    event = Event.objects.create(
        owner=organizer,
        name="Saved event title",
        starts_at=timezone.now() + timedelta(days=10),
        location="Saved venue",
        capacity=3,
        price_cents=10000,
        status=Event.Status.PUBLISHED,
    )
    Ticket.objects.create(
        event=event,
        buyer_email="pending@example.test",
        price_cents=10000,
        status=Ticket.Status.PENDING,
    )
    Ticket.objects.create(
        event=event,
        buyer_email="confirmed@example.test",
        price_cents=10000,
        status=Ticket.Status.CONFIRMED,
    )
    client = Client()
    client.force_login(organizer)
    starts_at_input = timezone.localtime(event.starts_at).strftime("%Y-%m-%dT%H:%M")

    response = client.post(
        f"/organizer/events/{event.pk}/",
        {
            "name": "Unsaved event title",
            "starts_at": starts_at_input,
            "location": "Unsaved venue",
            "capacity": "1",
            "price": "50.00",
        },
    )

    assert response.status_code == 200
    event.refresh_from_db()
    assert event.name == "Saved event title"
    assert event.location == "Saved venue"
    assert event.capacity == 3
    assert b"Saved event title" in response.content
    assert b"Saved venue" in response.content
    assert "A lotação não pode ficar abaixo das vagas ocupadas.".encode() in response.content


def test_organizer_event_list_only_shows_owned_events(organizer):
    other_organizer = User.objects.create_user(
        email="other-organizer@example.com",
        password="test-password",
        name="Other Organizer",
        role=User.Role.ORGANIZER,
    )
    own_event = Event.objects.create(
        owner=organizer,
        name="Organizer A event",
        starts_at=timezone.now() + timedelta(days=10),
        location="Venue A",
        capacity=2,
        price_cents=10000,
    )
    Event.objects.create(
        owner=other_organizer,
        name="Organizer B private event",
        starts_at=timezone.now() + timedelta(days=10),
        location="Venue B",
        capacity=2,
        price_cents=10000,
    )
    client = Client()
    client.force_login(organizer)

    response = client.get("/organizer/events/")

    assert response.status_code == 200
    assert b"Organizer A event" in response.content
    assert b"Organizer B private event" not in response.content
    assert f'href="/organizer/events/{own_event.pk}/"'.encode() in response.content


@pytest.mark.parametrize(("role", "expected_status"), [("participant", 403), (None, 302)])
def test_organizer_event_list_rejects_non_organizers(django_user_model, role, expected_status):
    client = Client()
    if role:
        participant = django_user_model.objects.create_user(
            email="participant-list@example.com", password="test-password", role=role
        )
        client.force_login(participant)

    assert client.get("/organizer/events/").status_code == expected_status
