import datetime as dt
from decimal import Decimal
from http import HTTPStatus

import pytest
from django.contrib import messages
from django.urls import reverse

from acca_compta.journal_comptable.forms import NouvelleLigneForm
from acca_compta.journal_comptable.models import Ligne
from acca_compta.journal_comptable.tests.factories import create_compte
from acca_compta.journal_comptable.tests.factories import create_ligne
from acca_compta.journal_comptable.tests.factories import create_sous_categorie
from acca_compta.test_utils import HtmxClient
from acca_compta.users.models import User

pytestmark = pytest.mark.django_db


class TestEditNouvelleLigneView:
    @pytest.fixture(autouse=True)
    def login(self, client, request) -> None:
        if "no_login" in request.keywords:
            return
        client.force_login(User.objects.create_user("acca_bordeaux"))

    @pytest.fixture
    def client(self) -> HtmxClient:
        return HtmxClient()

    @pytest.fixture
    def url(self):
        return reverse("journal_comptable:edit_nouvelle_ligne", kwargs={"annee": 2026})

    def test_access_view_with_htmx_get(self, client: HtmxClient, url: str):
        response = client.htmx_get(url)
        assert response.status_code == HTTPStatus.OK

    def test_cant_access_view_with_normal_get(self, client: HtmxClient, url: str):
        response = client.get(url)
        assert response.status_code == HTTPStatus.FORBIDDEN

    def test_cant_post_with_htmx(self, client: HtmxClient, url: str):
        response = client.htmx_post(url)
        assert response.status_code == HTTPStatus.METHOD_NOT_ALLOWED

    def test_use_right_template(self, client: HtmxClient, url: str):
        response = client.htmx_get(url)
        assert "journal_comptable/components/edit_nouvelle_ligne.html" in [
            t.name for t in response.templates
        ]

    def test_contains_nouvelle_ligne_form_in_context(
        self,
        client: HtmxClient,
        url: str,
    ):
        response = client.htmx_get(url)
        assert isinstance(response.context["form"], NouvelleLigneForm)

    def test_save_button_post_to_the_correct_url(
        self,
        url: str,
        client: HtmxClient,
    ):
        response = client.htmx_get(url)
        post_url = reverse(
            "journal_comptable:submit_nouvelle_ligne",
            kwargs={"annee": 2026},
        )
        assert f'hx-post="{post_url}"' in response.content.decode()

    def test_cancel_button_return_blank_template(
        self,
        client: HtmxClient,
        url: str,
    ):
        expected_url = reverse(
            "journal_comptable:cancel_edit_nouvelle_ligne",
            kwargs={"annee": 2026},
        )
        response = client.htmx_get(url)
        assert f'hx-get="{expected_url}"' in response.content.decode()

    def test_meta_categorie_fait_un_post_htmx_sur_submit_half_nouvelle_ligne(
        self,
        url: str,
        client: HtmxClient,
    ):
        response = client.htmx_get(url)

        expected_url = reverse(
            "journal_comptable:submit_half_nouvelle_ligne",
            kwargs={"annee": 2026},
        )
        assert f'hx-post="{expected_url}"' in response.content.decode(), (
            f"Expected '{expected_url}' in response"
        )


class TestCancelEditNouvelleLigne:
    @pytest.fixture(autouse=True)
    def login(self, client, request) -> None:
        if "no_login" in request.keywords:
            return
        client.force_login(User.objects.create_user("acca_bordeaux"))

    @pytest.fixture
    def client(self):
        return HtmxClient()

    @pytest.fixture
    def url(self) -> str:
        return reverse(
            "journal_comptable:cancel_edit_nouvelle_ligne",
            kwargs={"annee": 2026},
        )

    def test_access_view_with_htmx_get(self, client: HtmxClient, url: str):
        response = client.htmx_get(url)
        assert response.status_code == HTTPStatus.OK

    def test_cant_access_view_with_normal_get(self, client: HtmxClient, url: str):
        response = client.get(url)
        assert response.status_code == HTTPStatus.FORBIDDEN

    def test_cant_post_with_htmx(self, client: HtmxClient, url: str):
        response = client.htmx_post(url)
        assert response.status_code == HTTPStatus.METHOD_NOT_ALLOWED

    def test_returned_html_content_is_blank(self, client: HtmxClient, url: str):
        response = client.htmx_get(url)
        assert response.content.decode("utf-8") == ""


class TestHalfSubmitNouvelleLigne:
    @pytest.fixture(autouse=True)
    def login(self, client, request) -> None:
        if "no_login" in request.keywords:
            return
        client.force_login(User.objects.create_user("acca_bordeaux"))

    @pytest.fixture
    def client(self):
        return HtmxClient()

    @pytest.fixture
    def url(self) -> str:
        return reverse(
            "journal_comptable:submit_half_nouvelle_ligne",
            kwargs={"annee": 2026},
        )

    @pytest.fixture
    def half_data(self) -> dict:
        self.categorie = create_sous_categorie("Achat", "Cartouche d'encre")
        self.compte = create_compte("Courant")

        return {
            "date": "2026-11-17",
            "compte": self.compte.pk,
            "categorie": self.categorie.categorie.pk,
            "montant": -123.45,
        }

    def test_access_view_with_htmx_post(
        self,
        client: HtmxClient,
        url: str,
        half_data: dict,
    ):
        response = client.htmx_post(url, data=half_data)
        assert response.status_code == HTTPStatus.OK

    def test_cant_access_view_with_normal_post(self, client: HtmxClient, url: str):
        response = client.post(url, data={})
        assert response.status_code == HTTPStatus.FORBIDDEN

    def test_cant_get_with_htmx(self, client: HtmxClient, url: str):
        response = client.htmx_get(url)
        assert response.status_code == HTTPStatus.METHOD_NOT_ALLOWED

    def test_post_return_filled_edit_nouvelle_ligne_htmx_view(
        self,
        client: HtmxClient,
        url: str,
        half_data: dict,
    ):
        response = client.htmx_post(url, data=half_data)
        assert response.status_code == HTTPStatus.OK
        assert "journal_comptable/components/edit_nouvelle_ligne.html" in [
            t.name for t in response.templates
        ]
        assert response.context["form"]["compte"].value() == str(self.compte.pk)
        assert response.context["form"]["date"].value() == "2026-11-17"
        assert response.context["form"]["categorie"].value() == str(
            self.categorie.categorie.pk,
        )

        assert response.context["form"]["montant"].value() == "-123.45"


class TestSubmitNouvelleLigne:
    @pytest.fixture(autouse=True)
    def login(self, client, request) -> None:
        if "no_login" in request.keywords:
            return
        client.force_login(User.objects.create_user("acca_bordeaux"))

    @pytest.fixture
    def client(self):
        return HtmxClient()

    @pytest.fixture
    def url(self) -> str:
        return reverse(
            "journal_comptable:submit_nouvelle_ligne",
            kwargs={"annee": 2026},
        )

    @pytest.fixture
    def data(self) -> dict:
        sous_categorie = create_sous_categorie("Achat", "Cartouche d'encre")
        self.compte = create_compte("Courant")

        return {
            "date": "2026-11-17",
            "compte": self.compte.pk,
            "categorie": sous_categorie.categorie.pk,
            "sous_categorie": sous_categorie.pk,
            "montant": "123.11",
        }

    @pytest.mark.no_login
    def test_not_logged_user_cant_access(self, client, url: str, data: dict):
        response = client.htmx_post(url, data=data)

        assert response.status_code == HTTPStatus.FOUND
        assert "/accounts/login/" in response.url

    def test_access_view_with_htmx_post(
        self,
        client: HtmxClient,
        url: str,
        data: dict,
    ):
        response = client.htmx_post(url, data=data)
        assert response.status_code == HTTPStatus.FOUND
        assert "/accounts/login/" not in response.url

    def test_cant_access_view_with_normal_post(self, client: HtmxClient, url: str):
        response = client.post(url, data={})
        assert response.status_code == HTTPStatus.FORBIDDEN

    def test_cant_get_with_htmx(self, client: HtmxClient, url: str):
        response = client.htmx_get(url)
        assert response.status_code == HTTPStatus.METHOD_NOT_ALLOWED

    def test_post_create_new_line_in_db(
        self,
        client: HtmxClient,
        url: str,
        data: dict,
    ):
        assert Ligne.objects.count() == 0

        client.htmx_post(url, data=data)

        new_ligne = Ligne.objects.first()
        assert new_ligne is not None
        assert new_ligne.date == dt.date(year=2026, month=11, day=17)
        assert new_ligne.compte.pk == data["compte"]
        assert new_ligne.sous_categorie.pk == data["sous_categorie"]
        assert new_ligne.montant == Decimal(data["montant"])
        assert new_ligne.user == User.objects.get(username="acca_bordeaux")

    def test_post_redirect_to_text_htmx_view_on_success_with_message(
        self,
        client: HtmxClient,
        url: str,
        data: dict,
    ):
        assert Ligne.objects.count() == 0

        response = client.htmx_post(url, data=data)
        assert response.status_code == HTTPStatus.FOUND

        expected_url = reverse(
            "journal_comptable:text_ligne",
            kwargs={"pk": Ligne.objects.first().pk, "annee": 2026},
        )
        assert response.url == expected_url

        messages_sent = [
            m.message for m in messages.get_messages(response.wsgi_request)
        ]
        assert messages_sent == ["Ligne comptable ajoutée"]

    def test_post_return_edit_nouvelle_ligne_htmx_view_on_error(
        self,
        client: HtmxClient,
        url: str,
        data: dict,
    ):
        data.pop("montant")

        response = client.htmx_post(url, data=data)
        assert response.status_code == HTTPStatus.OK
        assert "journal_comptable/components/edit_nouvelle_ligne.html" in [
            t.name for t in response.templates
        ]
        assert response.context["form"]["compte"].value() == str(self.compte.pk)

    def test_erreur_si_la_date_est_hors_de_l_annee(
        self,
        client: HtmxClient,
        url: str,
        data: dict,
    ):
        # l'url pointe vers '2026'
        data["date"] = "2026-04-30"  # année 2025-2026

        response = client.htmx_post(url, data=data)

        assert response.status_code == HTTPStatus.OK

        # La vue retourne le formulaire
        assert "journal_comptable/components/edit_nouvelle_ligne.html" in [
            t.name for t in response.templates
        ]
        messages_sent = [
            m.message for m in messages.get_messages(response.wsgi_request)
        ]
        assert messages_sent == [
            (
                "La date indiquée est en dehors de l'année fiscale sélectionnée : "
                "2026 - 2027."
            ),
        ]


class TestTextLigne:
    @pytest.fixture
    def client(self) -> HtmxClient:
        return HtmxClient()

    @pytest.fixture
    def url(self):
        self.ligne = create_ligne(
            date=dt.date(year=2024, month=7, day=4),
            compte=create_compte(nom="Super Banque"),
            sous_categorie=create_sous_categorie("Gibier", "Escargot"),
            montant=-1,
        )
        return reverse(
            "journal_comptable:text_ligne",
            kwargs={"pk": self.ligne.pk, "annee": 2026},
        )

    def test_access_view_with_htmx_get(self, client: HtmxClient, url: str):
        response = client.htmx_get(url)
        assert response.status_code == HTTPStatus.OK

    def test_cant_access_view_with_normal_get(self, client: HtmxClient, url: str):
        response = client.get(url)
        assert response.status_code == HTTPStatus.FORBIDDEN

    def test_cant_post_with_htmx(self, client: HtmxClient, url: str):
        response = client.htmx_post(url)
        assert response.status_code == HTTPStatus.METHOD_NOT_ALLOWED

    def test_use_right_template(self, client: HtmxClient, url: str):
        response = client.htmx_get(url)
        assert "journal_comptable/components/text_ligne.html" in [
            t.name for t in response.templates
        ]

    def test_passe_la_ligne_dans_le_context(self, client: HtmxClient, url: str):
        response = client.htmx_get(url)

        assert "ligne" in response.context
        assert response.context["ligne"].pk == self.ligne.pk

    def test_affiche_la_ligne_passee_en_argument(self, client: HtmxClient, url: str):
        response = client.htmx_get(url)
        assert "Gibier" in response.content.decode("utf-8")
        assert "Escargot" in response.content.decode("utf-8")
        assert "Super Banque" in response.content.decode("utf-8")
        assert "04/07/2024" in response.content.decode("utf-8")
        assert "-1" in response.content.decode("utf-8")


class TestSuppressionDeLigne:
    @pytest.fixture(autouse=True)
    def login(self, client, request) -> None:
        if "no_login" in request.keywords:
            return
        client.force_login(User.objects.create_user("acca_bordeaux"))

    @pytest.fixture
    def client(self):
        return HtmxClient()

    @pytest.fixture
    def url(self) -> str:
        self.ligne = create_ligne()
        return reverse(
            "journal_comptable:supprimer_ligne",
            kwargs={"annee": 2026, "pk": self.ligne.pk},
        )

    @pytest.mark.no_login
    def test_not_logged_user_cant_access(self, client, url: str):
        response = client.htmx_post(url)

        assert response.status_code == HTTPStatus.FOUND
        assert "/accounts/login/" in response.url

    def test_access_view_with_htmx_post(
        self,
        client: HtmxClient,
        url: str,
    ):
        response = client.htmx_post(url)
        assert response.status_code == HTTPStatus.OK

    def test_cant_access_view_with_normal_post(self, client: HtmxClient, url: str):
        response = client.post(url)
        assert response.status_code == HTTPStatus.FORBIDDEN

    def test_cant_get_with_htmx(self, client: HtmxClient, url: str):
        response = client.htmx_get(url)
        assert response.status_code == HTTPStatus.METHOD_NOT_ALLOWED

    def test_supprime_la_ligne_avec_message(self, client: HtmxClient, url: str):
        create_ligne()
        create_ligne()
        assert len(list(Ligne.objects.all())) == 3  # noqa: PLR2004
        assert self.ligne in list(Ligne.objects.all())

        response = client.htmx_post(url)

        assert len(list(Ligne.objects.all())) == 2  # noqa: PLR2004
        assert self.ligne not in list(Ligne.objects.all())

        messages_sent = [
            m.message for m in messages.get_messages(response.wsgi_request)
        ]
        assert messages_sent == ["Ligne supprimée avec succès"]
