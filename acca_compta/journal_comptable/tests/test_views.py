import datetime as dt
from http import HTTPStatus

import pytest
from django.urls import reverse

from acca_compta.journal_comptable.models import Ligne
from acca_compta.journal_comptable.tests.factories import create_compte
from acca_compta.journal_comptable.tests.factories import create_ligne
from acca_compta.journal_comptable.tests.factories import create_sous_categorie
from acca_compta.users.models import User

pytestmark = pytest.mark.django_db


class TestConsulterJournalView:
    @pytest.fixture(autouse=True)
    def login(self, client, request) -> None:
        if "no_login" in request.keywords:
            return
        client.force_login(User.objects.create_user("acca_bordeaux"))

    @pytest.fixture
    def url(self) -> str:
        return reverse("journal_comptable:consulter", kwargs={"annee": 2025})

    @pytest.fixture
    def lignes(self) -> list[Ligne]:
        return [
            create_ligne(
                date=dt.date(year=2025, month=7, day=4),
                compte=create_compte(nom="Banque"),
                sous_categorie=create_sous_categorie("Frais", "Assurance"),
                montant=-12.45,
            ),
            create_ligne(
                date=dt.date(year=2025, month=7, day=1),
                compte=create_compte(nom="Caisse"),
                sous_categorie=create_sous_categorie("Cartes", "Extérieur"),
                montant=23400.00,
            ),
        ]

    def test_access_consulter_journal(self, client, url: str):
        response = client.get(url)
        assert response.status_code == HTTPStatus.OK

    @pytest.mark.no_login
    def test_not_logged_user_cant_access(self, client, url: str):
        response = client.get(url)
        assert response.status_code == HTTPStatus.FOUND
        assert "/accounts/login/" in response.url

    def test_consulter_journal_render_correct_template(self, client, url: str):
        response = client.get(url)

        assert "journal_comptable/consulter.html" in [
            t.name for t in response.templates
        ]

    def test_consulter_journal_retourne_les_lignes_dans_le_context(
        self,
        client,
        url: str,
        lignes: list[Ligne],
    ):
        response = client.get(url)
        received_lignes = response.context["lignes"]

        assert len(received_lignes) == len(lignes)
        assert all(isinstance(ligne, Ligne) for ligne in received_lignes)

        assert [ligne.pk for ligne in lignes] == [ligne.pk for ligne in received_lignes]

    def test_le_context_est_en_ordre_chronologique(self, client, url: str):
        create_ligne(date=dt.date(2025, 9, 29))
        create_ligne(date=dt.date(2025, 9, 30))
        create_ligne(date=dt.date(2025, 9, 28))

        response = client.get(url)
        received_lignes = response.context["lignes"]

        assert [str(ligne.date) for ligne in received_lignes] == [
            "2025-09-30",
            "2025-09-29",
            "2025-09-28",
        ]

    def test_affichage_du_context_dans_le_template(
        self,
        client,
        url: str,
        lignes: list[Ligne],
    ):
        response = client.get(url)

        for ligne in lignes:
            assert ligne.date.strftime("%d/%m/%Y") in response.content.decode("utf-8")
            assert str(ligne.compte) in response.content.decode("utf-8")
            assert str(ligne.sous_categorie) in response.content.decode("utf-8")
            assert str(ligne.montant) in response.content.decode("utf-8")

    def test_affichage_d_un_signe_plus_devant_les_montants_positif(
        self,
        client,
        url: str,
    ):
        create_ligne(montant=123, date=dt.date(2025, 9, 29))
        create_ligne(montant=-456, date=dt.date(2025, 9, 29))

        response = client.get(url)

        assert ">+123.00 €" in response.content.decode("utf-8")
        assert ">-456.00 €" in response.content.decode("utf-8")

    def test_affichage_des_linges_pour_lannee_selectionnee(
        self,
        client,
        url: str,
    ):
        ligne1 = create_ligne(
            date=dt.date(year=2020, month=2, day=1),
        )
        ligne2 = create_ligne(
            date=dt.date(year=2025, month=7, day=1),
        )
        ligne3 = create_ligne(
            date=dt.date(year=2026, month=2, day=1),
        )
        ligne4 = create_ligne(
            date=dt.date(year=2026, month=5, day=1),
        )

        response = client.get(url)  # 2026-2027
        assert ligne1.date.strftime("%d/%m/%Y") not in response.content.decode("utf-8")
        assert ligne2.date.strftime("%d/%m/%Y") in response.content.decode("utf-8")
        assert ligne3.date.strftime("%d/%m/%Y") in response.content.decode("utf-8")
        assert ligne4.date.strftime("%d/%m/%Y") not in response.content.decode("utf-8")

    def test_affichage_des_lignes_pour_l_utilisateur_connecte(
        self,
        client,
        url: str,
    ):
        ligne_bordeaux = create_ligne(
            date=dt.date(year=2025, month=7, day=4),
            compte=create_compte(nom="Banque"),
            sous_categorie=create_sous_categorie("Frais", "Bordeaux"),
            montant=-12.45,
            user=User.objects.get(username="acca_bordeaux"),
        )
        create_ligne(
            date=dt.date(year=2025, month=7, day=4),
            compte=create_compte(nom="Banque"),
            sous_categorie=create_sous_categorie("Frais", "Paris"),
            montant=-12.45,
            user=User.objects.create(username="acca_paris"),
        )
        none_line = create_ligne(
            date=dt.date(year=2025, month=7, day=4),
            compte=create_compte(nom="Banque"),
            sous_categorie=create_sous_categorie("Frais", "Paris"),
            montant=-12.45,
        )
        none_line.user = None
        none_line.save()

        response = client.get(url)  # acca_bordeaux
        assert list(response.context["lignes"]) == [ligne_bordeaux]
