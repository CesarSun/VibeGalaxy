"""“Connect with GitHub” (D-086): proves that the person runs the project. GitHub is simulated."""

from __future__ import annotations

import json
from typing import Any
from urllib.parse import parse_qs, urlsplit

import pytest
from django.test import Client, override_settings
from django.urls import reverse

from apps.catalog import services
from apps.catalog.models import Product
from apps.catalog.tests import test_publish
from apps.catalog.tests.test_publish import refusal
from apps.creators.models import DomainVerification
from apps.creators.tests.test_profiles import client_for, url
from apps.identity.models import User
from apps.integrations import github_connect
from apps.integrations.fetch import Page

ana, web = test_publish.ana, test_publish.web  # fixtures

pytestmark = [
    pytest.mark.django_db,
    pytest.mark.usefixtures("_app"),
]


@pytest.fixture
def _app() -> Any:
    with override_settings(
        GITHUB_APP_SLUG="vibegalaxy-test", GITHUB_APP_CLIENT_ID="Iv1.test", GITHUB_APP_CLIENT_SECRET="s3cret"
    ):
        yield


class GitHub:
    """api.github.com and the sign-in endpoint, as the person's account sees them."""

    def __init__(self) -> None:
        self.repos: list[dict[str, Any]] = []
        self.token_ok = True
        self.asked: list[tuple[str, dict[str, str]]] = []

    def post(self, address: str, data: dict[str, str], **kwargs: Any) -> Page:
        self.asked.append((address, dict(data)))
        body = {"access_token": "gho_x"} if self.token_ok else {"error": "bad_verification_code"}
        return Page(url=address, status=200, text=json.dumps(body))

    def fetch(self, address: str, **kwargs: Any) -> Page:
        assert kwargs["headers"]["Authorization"] == "Bearer gho_x"
        path = address.removeprefix("https://api.github.com")
        if path == "/user":
            body: Any = {"login": "Ana"}
        elif path.startswith("/user/installations?"):
            body = {"installations": [{"id": 7}]}
        elif path.startswith("/user/installations/7/repositories"):
            body = {"repositories": self.repos}
        else:
            return Page(url=address, status=404, text="{}")
        return Page(url=address, status=200, text=json.dumps(body))


@pytest.fixture
def github(monkeypatch: pytest.MonkeyPatch) -> GitHub:
    fake = GitHub()
    monkeypatch.setattr("apps.integrations.fetch.post", fake.post)
    monkeypatch.setattr("apps.integrations.fetch.fetch", fake.fetch)
    return fake


def repo(name: str, *, admin: bool = True, homepage: str = "", private: bool = False) -> dict[str, Any]:
    return {
        "full_name": name,
        "private": private,
        "homepage": homepage,
        "permissions": {"admin": admin, "maintain": False, "push": True},
    }


def test_offered_only_with_the_app(ana: User) -> None:
    product, _ = services.start(ana, "https://github.com/Ana/Gastos", mine=True)
    assert services.proof_methods(product)[0] == "github"
    store, _ = services.start(ana, "https://ana.itch.io/jogo", mine=True)
    assert "github" not in services.proof_methods(store)
    with override_settings(GITHUB_APP_CLIENT_ID=""):
        assert "github" not in services.proof_methods(product)


def test_private_project_can_still_be_proven(ana: User, github: GitHub) -> None:
    product, _ = services.start(ana, "https://github.com/Ana/Segredo", mine=True)
    product.link_ok = False
    product.save()
    assert services.proof_methods(product) == ["github"]
    github.repos = [repo("Ana/Segredo", private=True)]
    found = github_connect.access("code", "https://site/github/callback/")
    proven = services.prove_with_github(product, "ana/segredo", found, actor=ana)
    assert (proven.proof_method, proven.proof_status) == ("github", "verified")
    assert services.has_badge(proven)
    assert DomainVerification.objects.get().target == "github.com/ana/segredo"
    assert github.asked[0][1]["client_secret"] == "s3cret"


def test_refusals(ana: User, github: GitHub) -> None:
    product, _ = services.start(ana, "https://github.com/Ana/Gastos", mine=True)
    found = github_connect.access("code", "x")
    assert refusal(lambda: services.prove_with_github(product, "ana/gastos", found, actor=ana)) == (
        "github_not_installed"
    )
    github.repos = [repo("Ana/Gastos", admin=False)]
    found = github_connect.access("code", "x")
    assert (
        refusal(lambda: services.prove_with_github(product, "ana/gastos", found, actor=ana))
        == "github_not_admin"
    )
    github.token_ok = False
    with pytest.raises(github_connect.ConnectRefused) as error:
        github_connect.access("code", "x")
    assert error.value.code == "denied"


def test_site_needs_the_website_field_and_a_review(ana: User, github: GitHub) -> None:
    product, _ = services.start(ana, "https://gastos.example/app", mine=True)
    assert services.github_project_for(product, "github.com/Ana/Gastos-Site") == "ana/gastos-site"
    assert refusal(lambda: services.github_project_for(product, "gastos.example")) == "github_project"
    github.repos = [repo("Ana/Gastos-Site", homepage="https://other.example")]
    found = github_connect.access("code", "x")
    assert refusal(lambda: services.prove_with_github(product, "ana/gastos-site", found, actor=ana)) == (
        "github_no_website"
    )
    github.repos = [repo("Ana/Gastos-Site", homepage="https://www.gastos.example/")]
    found = github_connect.access("code", "x")
    asked = services.prove_with_github(product, "ana/gastos-site", found, actor=ana)
    assert (asked.proof_method, asked.proof_status) == ("github", "awaiting")
    assert "ana/gastos-site" in asked.proof_note
    assert not DomainVerification.objects.exists()


def test_round_trip_through_github(ana: User, github: GitHub) -> None:
    product, _ = services.start(ana, "https://github.com/Ana/Gastos", mine=True)
    client = client_for(ana)
    page = client.get(url("catalog:proof", product.pk)).content.decode()
    assert "Connect with GitHub" in page
    response = client.post(url("catalog:proof_github", product.pk))
    assert response.status_code == 302
    target = urlsplit(response["Location"])
    assert target.netloc == "github.com"
    query = parse_qs(target.query)
    assert query["client_id"] == ["Iv1.test"]
    state = query["state"][0]
    install = client.post(url("catalog:proof_github", product.pk), {"install": "1"})
    assert install["Location"].startswith("https://github.com/apps/vibegalaxy-test/installations/new")
    state = parse_qs(urlsplit(install["Location"]).query)["state"][0]

    assert (
        Client().get(reverse("github_callback"), {"code": "c", "state": state}).status_code == 302
    )  # sign in
    assert client.get(reverse("github_callback"), {"code": "c", "state": "wrong"}).status_code == 404

    client.post(url("catalog:proof_github", product.pk))
    state = parse_qs(urlsplit(client.post(url("catalog:proof_github", product.pk))["Location"]).query)[
        "state"
    ][0]
    github.repos = [repo("Ana/Gastos")]
    back = client.get(reverse("github_callback"), {"code": "c", "state": state})
    assert back["Location"] == url("catalog:proof", product.pk)  # the celebration (D-093)
    product.refresh_from_db()
    assert product.proof_status == Product.ProofStatus.VERIFIED
    assert (
        client.get(reverse("github_callback"), {"code": "c", "state": state}).status_code == 404
    )  # used once
    won = client.get(url("catalog:proof", product.pk)).content.decode()
    assert "Verified! This creation is yours." in won
    assert "ana/gastos" in won
    assert url("catalog:next", product.pk) in won
    assert "vg-seal--xl" in won


def _state(response: Any) -> str:
    return str(parse_qs(urlsplit(response["Location"]).query)["state"][0])


def test_first_time_goes_straight_to_the_installation(ana: User, github: GitHub) -> None:
    """Not installed yet: no error on the way, GitHub's installation opens; only once (D-093)."""
    product, _ = services.start(ana, "https://github.com/Ana/Gastos", mine=True)
    client = client_for(ana)
    page = client.get(url("catalog:proof", product.pk)).content.decode()
    assert "Install the app on the project" not in page  # one button
    assert "What you will see on GitHub" in page
    state = _state(client.post(url("catalog:proof_github", product.pk)))
    hop = client.get(reverse("github_callback"), {"code": "c", "state": state})
    assert hop["Location"].startswith("https://github.com/apps/vibegalaxy-test/installations/new")
    again = client.get(reverse("github_callback"), {"code": "c", "state": _state(hop)})
    assert again["Location"] == url("catalog:proof", product.pk)  # chose another project: explain
    page = client.get(url("catalog:proof", product.pk)).content.decode()
    assert "Choose the project on GitHub again" in page
    state = _state(client.post(url("catalog:proof_github", product.pk)))
    hop = client.get(reverse("github_callback"), {"code": "c", "state": state})
    github.repos = [repo("Ana/Gastos")]
    done = client.get(reverse("github_callback"), {"code": "c", "state": _state(hop)})
    assert done["Location"] == url("catalog:proof", product.pk)
    assert services.has_badge(Product.objects.get(pk=product.pk))


def test_the_badge_box_on_the_draft_and_the_cards(ana: User, github: GitHub) -> None:
    product, _ = services.start(ana, "https://github.com/Ana/Gastos", mine=True)
    client = client_for(ana)
    draft = url("catalog:draft", product.pk)
    page = client.get(draft).content.decode()
    assert "Earn the badge" in page
    assert url("catalog:proof", product.pk) in page
    assert "With GitHub it takes a few clicks." in page
    assert "Earn the badge" in client.get(url("catalog:detail", product.pk)).content.decode()
    assert client.get(f"{draft}?badge=later")["Location"] == draft
    assert "Earn the badge" not in client.get(draft).content.decode()  # "Not now"
    assert "Earn the badge" in client.get(url("catalog:detail", product.pk)).content.decode()  # still invited
    assert services.card(product)["verified"] is False
    github.repos = [repo("Ana/Gastos")]
    proven = services.prove_with_github(product, "ana/gastos", github_connect.access("c", "x"), actor=ana)
    assert services.card(proven)["verified"] is True
    assert "Everyone will see that this creation is yours." in client.get(draft).content.decode()
