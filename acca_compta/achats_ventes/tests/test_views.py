import datetime as dt
from http import HTTPStatus
from typing import TYPE_CHECKING

import pytest
from django.urls import reverse

from acca_compta.journal_comptable.models import Categorie
from acca_compta.journal_comptable.tests.factories import create_ligne
from acca_compta.journal_comptable.tests.factories import create_sous_categorie
from acca_compta.users.models import User

if TYPE_CHECKING:
    from acca_compta.journal_comptable.models import Ligne

pytestmark = pytest.mark.django_db


class TestConsulterAchatVentes:
    @pytest.fixture
    def url(self) -> str:
        return reverse("achats_ventes:consulter", kwargs={"annee": 2026})

    @pytest.fixture(autouse=True)
    def login(self, client, request) -> None:
        if "no_login" in request.keywords:
            return
        client.force_login(User.objects.create_user("acca_bordeaux"))

    @pytest.fixture
    def lignes_sommes(self) -> list[Ligne]:
        return [
            create_ligne(
                sous_categorie=create_sous_categorie(
                    categorie="Ma catégorie",
                    nom="AA",
                ),
                montant=10,
            ),
            create_ligne(
                sous_categorie=create_sous_categorie(
                    categorie="Ma catégorie",
                    nom="AA",
                ),
                montant=10,
            ),
            create_ligne(
                sous_categorie=create_sous_categorie(
                    categorie="Ma catégorie",
                    nom="AA",
                ),
                montant=-100,
            ),
            create_ligne(
                sous_categorie=create_sous_categorie(
                    categorie="Ma catégorie",
                    nom="BB",
                ),
                montant=-100,
            ),
        ]

    def test_access_consulter_achats_ventes(self, client, url: str):
        response = client.get(url)
        assert response.status_code == HTTPStatus.OK

    def test_consulter_achats_ventes_render_correct_template(self, client, url: str):
        response = client.get(url)

        assert "achats_ventes/consulter.html" in [t.name for t in response.templates]

    @pytest.mark.no_login
    def test_not_logged_user_cant_access(self, client, url: str):
        response = client.get(url)
        assert response.status_code == HTTPStatus.FOUND
        assert "/accounts/login/" in response.url

    def test_recettes_dans_le_contexte(
        self,
        client,
        url: str,
        lignes_sommes: list[Ligne],
    ):
        create_sous_categorie(categorie="Sans", nom="Ligne")
        context = client.get(url).context

        assert "recettes" in context

        recettes = context["recettes"]
        assert "total" in recettes
        assert recettes["total"] == 20  # noqa: PLR2004

        assert "categories" in recettes
        assert list(recettes["categories"]) == [
            Categorie.objects.get(nom="Ma catégorie"),
        ]

    def test_depenses_dans_le_contexte(
        self,
        client,
        url: str,
        lignes_sommes: list[Ligne],
    ):
        create_sous_categorie(categorie="Sans", nom="Ligne")
        context = client.get(url).context

        assert "depenses" in context

        depenses = context["depenses"]
        assert "total" in depenses
        assert depenses["total"] == -200  # noqa: PLR2004

        assert "categories" in depenses
        assert list(depenses["categories"]) == [
            Categorie.objects.get(nom="Ma catégorie"),
        ]

    def test_affiche_les_sommes_des_recettes_et_depenses(
        self,
        client,
        url: str,
        lignes_sommes: list[Ligne],
    ):
        response = client.get(url).content.decode("utf-8")

        assert ">20.00 €" in response
        assert ">-200.00 €" in response

    def test_affiche_les_sommes_des_categorie_des_recettes_et_depenses(
        self,
        client,
        url: str,
    ):
        create_ligne(
            sous_categorie=create_sous_categorie(categorie="Ma catégorie", nom="AA"),
            montant=15,
        )
        create_ligne(
            sous_categorie=create_sous_categorie(categorie="Ma catégorie", nom="AB"),
            montant=15,
        )
        create_ligne(
            sous_categorie=create_sous_categorie(categorie="Categorie B", nom="BA"),
            montant=-50,
        )
        create_ligne(
            sous_categorie=create_sous_categorie(categorie="Categorie B", nom="BB"),
            montant=-50,
        )
        create_ligne(
            sous_categorie=create_sous_categorie(categorie="Categorie C", nom="CA"),
            montant=1000,
        )
        create_ligne(
            sous_categorie=create_sous_categorie(categorie="Categorie C", nom="CB"),
            montant=-1000,
        )

        response = client.get(url).content.decode("utf-8")
        assert "Ma catégorie" in response
        assert "Categorie B" in response
        assert "Categorie C" in response

        categorie1 = Categorie.objects.get(nom="Ma catégorie")
        categorie2 = Categorie.objects.get(nom="Categorie B")
        categorie3 = Categorie.objects.get(nom="Categorie C")

        # id x2 de la catégorie
        assert f"id_recette_categorie_{categorie1.pk}" in response
        assert f"id_recette_categorie_{categorie3.pk}" in response
        assert f"id_depense_categorie_{categorie2.pk}" in response
        assert f"id_depense_categorie_{categorie3.pk}" in response

        assert ">30.00 €" in response  # Ma catégorie
        assert ">-100.00 €" in response  # Categorie B
        assert ">-1000.00 €" in response  # Categorie C
        assert ">1000.00 €" in response  # Categorie C

    def test_affiche_les_sommes_des_sous_categorie_des_recettes(
        self,
        client,
        url: str,
    ):
        sous_categorie = create_sous_categorie(
            categorie="Ma catégorie",
            nom="Ma sous catégorie",
        )
        autre_sous_categorie = create_sous_categorie(
            categorie="Ma catégorie",
            nom="Une autre sous categorie",
        )

        create_ligne(sous_categorie=sous_categorie, montant=15)
        create_ligne(sous_categorie=sous_categorie, montant=15)
        create_ligne(sous_categorie=autre_sous_categorie, montant=100)

        response = client.get(url).content.decode("utf-8")

        assert f"id_recette_sous_categorie_{sous_categorie.pk}" in response
        assert f"id_recette_sous_categorie_{autre_sous_categorie.pk}" in response
        assert "Ma sous catégorie" in response
        assert "Une autre sous categorie" in response
        assert ">30.00 €" in response
        assert ">100.00 €" in response

    def test_affiche_les_sommes_des_sous_categorie_des_depenses(
        self,
        client,
        url: str,
    ):
        sous_categorie = create_sous_categorie(
            categorie="Ma catégorie",
            nom="Ma sous catégorie",
        )
        autre_sous_categorie = create_sous_categorie(
            categorie="Ma catégorie",
            nom="Une autre sous categorie",
        )

        create_ligne(sous_categorie=sous_categorie, montant=-15)
        create_ligne(sous_categorie=sous_categorie, montant=-15)
        create_ligne(sous_categorie=autre_sous_categorie, montant=-100)

        response = client.get(url).content.decode("utf-8")

        assert f"id_depense_sous_categorie_{sous_categorie.pk}" in response
        assert f"id_depense_sous_categorie_{autre_sous_categorie.pk}" in response
        assert "Ma sous catégorie" in response
        assert "Une autre sous categorie" in response
        assert ">-30.00 €" in response
        assert ">-100.00 €" in response

    def test_filtre_sur_l_annee_selectionne(self, client, url: str):
        create_ligne(
            sous_categorie=create_sous_categorie("a", "aa"),
            montant=10,
            date=dt.date(2026, 5, 1),
        )
        create_ligne(
            sous_categorie=create_sous_categorie("", ""),
            montant=10,
            date=dt.date(2027, 4, 30),
        )
        create_ligne(montant=10, date=dt.date(2025, 5, 1))

        response = client.get(url).content.decode("utf-8")

        assert ">20.00 €" in response

    def test_recettes_categories_ordonnee_par_total(self, client, url: str):
        ss_cat_a = create_sous_categorie("A", "a")
        ss_cat_b = create_sous_categorie("B", "b")
        ss_cat_c = create_sous_categorie("C", "c")

        create_ligne(
            sous_categorie=ss_cat_a,
            montant=10,
            date=dt.date(2026, 5, 1),
        )
        create_ligne(
            sous_categorie=ss_cat_b,
            montant=100,
            date=dt.date(2026, 5, 1),
        )
        create_ligne(
            sous_categorie=ss_cat_c,
            montant=1,
            date=dt.date(2026, 5, 1),
        )

        response = client.get(url)

        assert list(response.context["recettes"]["categories"]) == [
            ss_cat_b.categorie,
            ss_cat_a.categorie,
            ss_cat_c.categorie,
        ], response.context["recettes"]["categories"]

    def test_linges_autre_utilisateur_hors_total(
        self,
        client,
        url: str,
        lignes_sommes: list[Ligne],
    ):
        create_ligne(
            sous_categorie=create_sous_categorie("A", "a"),
            montant=1,
            date=dt.date(2026, 5, 1),
            user=User.objects.create_user("acca_paris"),
        )
        create_ligne(
            sous_categorie=create_sous_categorie("A", "a"),
            montant=-1,
            date=dt.date(2026, 5, 1),
            user=User.objects.get(username="acca_paris"),
        )

        response = client.get(url)

        assert response.context["recettes"]["total"] == 20  # noqa: PLR2004
        assert response.context["depenses"]["total"] == -200  # noqa: PLR2004

    def test_linges_autre_utilisateur_masquees(self, client, url: str):
        create_ligne(
            sous_categorie=create_sous_categorie("A", "a"),
            montant=1,
            date=dt.date(2026, 5, 1),
            user=User.objects.create_user("acca_paris"),
        )
        create_ligne(
            sous_categorie=create_sous_categorie("d", "d"),
            montant=-1,
            date=dt.date(2026, 5, 1),
            user=User.objects.get(username="acca_paris"),
        )

        response = client.get(url)

        assert list(response.context["depenses"]["categories"]) == []
        assert list(response.context["recettes"]["categories"]) == []
