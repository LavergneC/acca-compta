from http import HTTPStatus

import pytest
from django.contrib import messages
from django.urls import reverse
from freezegun import freeze_time

from acca_compta.journal_comptable.tests.factories import create_annee
from acca_compta.users.models import User

pytestmark = pytest.mark.django_db


class TestBaseViews:
    def test_homepage_redirige_vers_homepage_avec_annee(self, client):
        create_annee(2022)
        response = client.get("/")
        assert response.status_code == HTTPStatus.FOUND
        assert response.url == "/2022"

        create_annee(2026)
        create_annee(2020)

        response = client.get("/")
        assert response.url == "/2026"

    def test_homepage_avec_annee(self, client):
        create_annee(2026)
        create_annee(2020)

        response = client.get("/2026")
        assert response.status_code == HTTPStatus.OK
        assert "pages/home.html" in [t.name for t in response.templates]

        response = client.get("/2020")
        assert response.status_code == HTTPStatus.OK
        assert "pages/home.html" in [t.name for t in response.templates]

    def test_homepage_sans_annee_cree_une_annee(self, client):
        with freeze_time("2023-07-03"):
            response = client.get("/")
            assert response.status_code == HTTPStatus.FOUND
            assert response.url == "/2023"

    def test_homepage_sans_annee_cree_une_annee_fin_annee(self, client):
        with freeze_time("2023-01-03"):
            response = client.get("/")
            assert response.status_code == HTTPStatus.FOUND
            assert response.url == "/2022"

    def test_affichage_formulaire_selection_annee(self, client):
        create_annee(2026)

        client.force_login(User.objects.create_user("acca_bordeaux"))

        response = client.get("/2026")
        assert "id_annee_selection" in response.content.decode("utf-8")

    def test_post_sur_annee_selection(self, client):
        create_annee(2026)

        client.force_login(User.objects.create_user("acca_bordeaux"))
        response = client.get("/2026")
        assert "/annee_selection" in response.content.decode("utf-8")

    def test_homepage_avec_mauvaise_annee(self, client):
        create_annee(2026)

        client.force_login(User.objects.create_user("acca_bordeaux"))

        response = client.get("/2054")

        assert response.status_code == HTTPStatus.NOT_FOUND


class TestAnneeSelectionView:
    @pytest.fixture
    def url(self) -> str:
        return reverse("annee_selection")

    @pytest.fixture(autouse=True)
    def login(self, client, request) -> None:
        if "no_login" in request.keywords:
            return

        client.force_login(User.objects.create_user("acca_bordeaux"))

    def test_can_post(self, client, url: str):
        response = client.post(url, {"annee_selection": create_annee(2020).pk})

        assert response.status_code == HTTPStatus.FOUND
        assert "login" not in response.url

    def test_cant_get(self, client, url: str):
        response = client.get(url)
        assert response.status_code == HTTPStatus.METHOD_NOT_ALLOWED

    @pytest.mark.no_login
    def test_not_logged_user_cant_post(self, client, url: str):
        response = client.post(url)

        assert response.status_code == HTTPStatus.FOUND
        assert "/accounts/login/" in response.url

    def test_post_redirige_vers_la_page_souhaitee(self, client, url: str):
        annee = create_annee(2020)
        response = client.post(url, {"annee_selection": annee.pk})

        assert response.status_code == HTTPStatus.FOUND
        assert response.url == "/2020"

        messages_sent = [
            m.message for m in messages.get_messages(response.wsgi_request)
        ]

        assert messages_sent == ["Année comptable sélectionnée : 2020 - 2021"]

    def test_post_mauvaise_annee(self, client, url: str):
        response = client.post(url, {"annee_selection": 1})
        assert response.status_code == HTTPStatus.NOT_FOUND


class TestContextProcessors:
    def test_annee_select_initial_annee(self, client):
        annee_2012 = create_annee(2012)
        create_annee(2015)

        response = client.get(f"/{annee_2012.annee_debut}")

        assert (
            response.context["annee_form"].fields["annee_selection"].initial
            == annee_2012
        )
