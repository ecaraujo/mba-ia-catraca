from datetime import timedelta
from types import SimpleNamespace
from unittest.mock import Mock

import pytest
from apps.accounts.authorization import organizer_owned, organizer_required, participant_owned
from apps.accounts.models import User
from apps.events.models import Event
from apps.ticketing.models import Ticket
from django.contrib.auth.models import AnonymousUser
from django.core.exceptions import PermissionDenied
from django.test import Client, RequestFactory
from django.urls import reverse
from django.utils import timezone
from playwright.sync_api import sync_playwright


@pytest.mark.django_db
def test_registration_normalizes_email_hashes_password_and_never_accepts_role():
    client = Client(enforce_csrf_checks=True)
    url = reverse("accounts:register")
    assert client.get(url).status_code == 200
    csrf_token = client.cookies["csrftoken"].value

    response = client.post(
        url,
        {
            "name": "Ana",
            "email": "  ANA@Example.Test ",
            "password": "A-strong-password-2026",
            "role": User.Role.ORGANIZER,
            "csrfmiddlewaretoken": csrf_token,
        },
    )
    assert response.status_code == 302
    user = User.objects.get(email="ana@example.test")
    assert user.role == User.Role.PARTICIPANT
    assert user.password != "A-strong-password-2026"
    assert user.check_password("A-strong-password-2026")

    duplicate = client.post(
        url,
        {
            "name": "Ana 2",
            "email": "Ana@example.test",
            "password": "A-strong-password-2026",
            "csrfmiddlewaretoken": csrf_token,
        },
    )
    assert duplicate.status_code == 200
    assert User.objects.count() == 1


@pytest.mark.django_db
def test_login_normalizes_email_allows_seeded_roles_and_logout_is_post_only():
    participant = User.objects.create_user(
        email="participant@example.test", password="Valid-pass-98765", name="P"
    )
    organizer = User.objects.create_user(
        email="owner@example.test",
        password="Valid-pass-98765",
        name="O",
        role=User.Role.ORGANIZER,
    )
    client = Client()
    login_url = reverse("accounts:login")

    bad_login = client.post(
        login_url, {"username": "participant@example.test", "password": "wrong"}
    )
    assert bad_login.status_code == 200
    assert bad_login.context["form"].errors["__all__"]

    good_login = client.post(
        login_url,
        {"username": "  PARTICIPANT@Example.Test ", "password": "Valid-pass-98765"},
    )
    assert good_login.status_code == 302
    assert good_login["Location"] == "/"
    assert int(client.session["_auth_user_id"]) == participant.id
    assert client.get(reverse("accounts:logout")).status_code == 405
    assert client.post(reverse("accounts:logout")).status_code == 302
    assert "_auth_user_id" not in client.session

    organizer_login = client.post(
        login_url, {"username": organizer.email.upper(), "password": "Valid-pass-98765"}
    )
    assert organizer_login.status_code == 302
    assert organizer_login["Location"] == "/organizer/events/"
    assert int(client.session["_auth_user_id"]) == organizer.id
    organizer_page = client.get(organizer_login["Location"])
    assert b"Criar evento" in organizer_page.content
    assert b"Meus ingressos" not in organizer_page.content
    assert b'name="csrfmiddlewaretoken"' in organizer_page.content
    client.post(reverse("accounts:logout"))


def test_registration_is_csrf_protected():
    client = Client(enforce_csrf_checks=True)
    response = client.post(
        reverse("accounts:register"),
        {"name": "Ana", "email": "ana@example.test", "password": "Valid-pass-98765"},
    )
    assert response.status_code == 403


@pytest.mark.django_db
def test_registration_rejects_invalid_email_and_weak_password():
    client = Client()
    response = client.post(
        reverse("accounts:register"),
        {"name": "Ana", "email": "not-an-email", "password": "123"},
    )
    assert response.status_code == 200
    assert "email" in response.context["form"].errors
    assert "password" in response.context["form"].errors
    assert not User.objects.exists()


@pytest.mark.django_db
@pytest.mark.parametrize(
    ("next_target", "expected"),
    [("/tickets/", "/tickets/"), ("https://outside.example/", "/")],
)
def test_login_honors_safe_next_and_ignores_external_next(next_target, expected):
    User.objects.create_user(
        email="redirect@example.test", password="Valid-pass-98765", name="Redirect"
    )
    response = Client().post(
        f"{reverse('accounts:login')}?next={next_target}",
        {"username": "redirect@example.test", "password": "Valid-pass-98765"},
    )
    assert response.status_code == 302
    assert response["Location"] == expected


@pytest.mark.django_db
def test_navigation_links_are_limited_by_role():
    participant = User.objects.create_user(
        email="nav-participant@example.test", password="Valid-pass-98765", name="P"
    )
    organizer = User.objects.create_user(
        email="nav-organizer@example.test",
        password="Valid-pass-98765",
        name="O",
        role=User.Role.ORGANIZER,
    )
    visitor_client = Client()
    for path in (
        "/",
        reverse("accounts:login"),
        reverse("accounts:register"),
    ):
        visitor = visitor_client.get(path)
        assert b'href="/accounts/login/">Entrar' in visitor.content
        assert b'href="/accounts/register/">Criar conta' in visitor.content

    participant_client = Client()
    participant_client.force_login(participant)
    participant_page = participant_client.get("/")
    assert b"Meus ingressos" in participant_page.content
    assert b"Sair" in participant_page.content
    assert b"Meus eventos" not in participant_page.content
    assert b"Criar evento" not in participant_page.content

    organizer_client = Client()
    organizer_client.force_login(organizer)
    organizer_page = organizer_client.get(reverse("events:organizer_events"))
    assert b"Meus eventos" in organizer_page.content
    assert b"Criar evento" in organizer_page.content
    assert b"Sair" in organizer_page.content
    assert b"Meus ingressos" not in organizer_page.content


@pytest.mark.django_db
def test_participant_ticket_list_ignores_another_participant_id():
    owner = User.objects.create_user(
        email="ticket-owner@example.test",
        password="Valid-pass-98765",
        name="Owner",
        role=User.Role.ORGANIZER,
    )
    participant = User.objects.create_user(
        email="ticket-owner-a@example.test", password="Valid-pass-98765", name="A"
    )
    other_participant = User.objects.create_user(
        email="ticket-owner-b@example.test", password="Valid-pass-98765", name="B"
    )
    common_event = {
        "owner": owner,
        "starts_at": timezone.now() + timedelta(days=5),
        "location": "Venue",
        "capacity": 2,
        "price_cents": 1000,
        "status": Event.Status.PUBLISHED,
    }
    own_event = Event.objects.create(name="A private ticket event", **common_event)
    other_event = Event.objects.create(name="B private ticket event", **common_event)
    own_ticket = Ticket.objects.create(
        event=own_event,
        participant=participant,
        buyer_email=participant.email,
        price_cents=1000,
    )
    other_ticket = Ticket.objects.create(
        event=other_event,
        participant=other_participant,
        buyer_email=other_participant.email,
        price_cents=1000,
    )
    client = Client()
    client.force_login(participant)

    response = client.get(f"{reverse('events:my_tickets')}?participant_id={other_participant.pk}")

    assert response.status_code == 200
    assert own_event.name.encode() in response.content
    assert own_ticket.code.encode() in response.content
    assert other_event.name.encode() not in response.content
    assert other_ticket.code.encode() not in response.content


def test_organizer_required_redirects_anonymous_and_denies_participant():
    @organizer_required
    def protected(_request):
        from django.http import HttpResponse

        return HttpResponse("secret")

    factory = RequestFactory()
    request = factory.get("/organizer/secret/?page=2")
    request.user = AnonymousUser()
    response = protected(request)
    assert response.status_code == 302
    assert response["Location"] == "/accounts/login/?next=/organizer/secret/%3Fpage%3D2"

    request.user = SimpleNamespace(is_authenticated=True, role=User.Role.PARTICIPANT)
    with pytest.raises(PermissionDenied):
        protected(request)

    request.user = SimpleNamespace(is_authenticated=True, role=User.Role.ORGANIZER)
    assert protected(request).content == b"secret"


def test_owned_queryset_helpers_always_apply_role_and_owner_filter():
    organizer = SimpleNamespace(is_authenticated=True, role=User.Role.ORGANIZER, id=17)
    participant = SimpleNamespace(is_authenticated=True, role=User.Role.PARTICIPANT, id=29)
    anonymous = AnonymousUser()

    events = Mock()
    organizer_owned(events, organizer)
    events.filter.assert_called_once_with(owner_id=17)

    denied_events = Mock()
    organizer_owned(denied_events, participant)
    denied_events.none.assert_called_once_with()

    tickets = Mock()
    participant_owned(tickets, participant)
    tickets.filter.assert_called_once_with(participant_id=29)

    denied_tickets = Mock()
    participant_owned(denied_tickets, organizer)
    denied_tickets.none.assert_called_once_with()

    anonymous_events = Mock()
    organizer_owned(anonymous_events, anonymous)
    anonymous_events.none.assert_called_once_with()

    anonymous_tickets = Mock()
    participant_owned(anonymous_tickets, anonymous)
    anonymous_tickets.none.assert_called_once_with()


@pytest.mark.django_db(transaction=True)
def test_playwright_registration_login_and_csrf_protected_logout(live_server):
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        page = browser.new_page()

        page.goto(f"{live_server.url}{reverse('accounts:register')}")
        page.get_by_label("Nome").fill("Ana Playwright")
        page.get_by_label("E-mail").fill("ana.playwright@example.test")
        page.get_by_label("Senha").fill("A-strong-password-2026")
        page.get_by_role("button", name="Criar conta").click()
        assert page.url.endswith(reverse("accounts:login"))

        page.get_by_label("E-mail").fill("ANA.PLAYWRIGHT@EXAMPLE.TEST")
        page.get_by_label("Senha").fill("A-strong-password-2026")
        page.get_by_role("button", name="Entrar").click()
        assert page.url == f"{live_server.url}/"
        assert page.get_by_role("button", name="Sair").is_visible()

        page.get_by_role("link", name="Meus ingressos").click()
        assert page.get_by_role("button", name="Sair").is_visible()
        page.get_by_role("button", name="Sair").click()
        assert page.url.endswith(reverse("accounts:login"))

        page.goto(f"{live_server.url}{reverse('accounts:register')}")
        csrf_token = page.locator("input[name=csrfmiddlewaretoken]").input_value()
        response = page.request.post(
            f"{live_server.url}{reverse('accounts:logout')}",
            headers={"X-CSRFToken": csrf_token},
        )
        assert response.status == 200
        assert response.url.endswith(reverse("accounts:login"))
        browser.close()
