import datetime as dt

import pytest

from acca_compta.journal_comptable.models import Categorie
from acca_compta.journal_comptable.models import Ligne
from acca_compta.journal_comptable.tests.factories import create_categorie
from acca_compta.journal_comptable.tests.factories import create_ligne
from acca_compta.journal_comptable.tests.factories import create_sous_categorie
from acca_compta.users.models import User

pytestmark = pytest.mark.django_db


class TestCategorieManager:
    @pytest.fixture
    def data(self) -> list[Categorie]:
        cat1 = create_categorie("Cat avec des recette")
        cat2 = create_categorie("Cat sans lignes")
        cat3 = create_categorie("Cat sans recette")
        cat4 = create_categorie("Cat avec des recette et des dépenses")
        self.user = User.objects.create(username="acca_bordeaux")

        create_ligne(
            sous_categorie=create_sous_categorie(categorie=cat1, nom="d"),
            montant=1,
            date=dt.date(2026, 6, 1),
        )
        create_ligne(
            sous_categorie=create_sous_categorie(categorie=cat3, nom="d"),
            montant=-10000,
            date=dt.date(2026, 6, 1),
        )
        create_ligne(
            sous_categorie=create_sous_categorie(categorie=cat4, nom="d"),
            montant=10,
            date=dt.date(2026, 6, 1),
        )
        create_ligne(
            sous_categorie=create_sous_categorie(categorie=cat4, nom="d"),
            montant=-10,
            date=dt.date(2026, 6, 1),
        )
        create_ligne(
            sous_categorie=create_sous_categorie(categorie=cat1, nom="d"),
            montant=-10,
            date=dt.date(2026, 5, 1),
            user=User.objects.create(username="acca_paris"),
        )
        create_ligne(
            sous_categorie=create_sous_categorie(categorie=cat3, nom="d"),
            montant=10,
            date=dt.date(2026, 5, 1),
            user=User.objects.get(username="acca_paris"),
        )

        return [cat1, cat2, cat3, cat4]

    def test_categories_with_recettes_properties(self, data: list[Categorie]):
        categories_with_recettes = Categorie.objects.categories_with_recettes(
            annee=2026,
            user=self.user,
        )

        assert data[0] in categories_with_recettes
        assert data[1] not in categories_with_recettes
        assert data[2] not in categories_with_recettes
        assert data[3] in categories_with_recettes

    def test_categories_with_depenses_properties(self, data: list[Categorie]):
        categories_with_recettes = Categorie.objects.categories_with_depenses(
            annee=2026,
            user=self.user,
        )

        assert data[0] not in categories_with_recettes
        assert data[1] not in categories_with_recettes
        assert data[2] in categories_with_recettes
        assert data[3] in categories_with_recettes

    def test_categories_avec_depenses_annotated(self, data: list[Categorie]):
        result = Categorie.objects.categories_avec_depenses_annotated(
            annee=2026,
            user=self.user,
        )
        totals = {}
        for cat in result.order_by("pk"):
            totals[cat.pk] = cat.total

        assert totals == {
            data[2].pk: -10000,
            data[3].pk: -10,
        }

    def test_categories_avec_recettes_annotated(self, data: list[Categorie]):
        result = Categorie.objects.categories_avec_recettes_annotated(
            annee=2026,
            user=self.user,
        )
        totals = {}
        for cat in result.order_by("pk"):
            totals[cat.pk] = cat.total

        assert totals == {
            data[0].pk: 1,
            data[3].pk: 10,
        }

    def test_categories_avec_recettes_annotated_filtre_sur_l_annee(
        self,
        data: list[Categorie],
    ):
        filtre = create_ligne(
            sous_categorie=create_sous_categorie(
                categorie="Cate",
                nom="dd",
            ),
            montant=1,
            date=dt.date(2020, 6, 1),
        )

        assert (
            filtre.sous_categorie.categorie
            not in Categorie.objects.categories_avec_recettes_annotated(
                annee=2026,
                user=self.user,
            )
        )

    def test_categories_avec_depenses_annotated_filtre_sur_l_annee(
        self,
        data: list[Categorie],
    ):
        filtre = create_ligne(
            sous_categorie=create_sous_categorie(
                categorie="Catt",
                nom="dd",
            ),
            montant=-1,
            date=dt.date(2020, 6, 1),
        )

        assert (
            filtre.sous_categorie.categorie
            not in Categorie.objects.categories_avec_depenses_annotated(
                annee=2026,
                user=self.user,
            )
        )


class TestLigneManager:
    def test_total_recette(self):
        ss_cat1 = create_sous_categorie()
        ss_cat2 = create_sous_categorie(categorie="Super", nom="Nom")

        create_ligne(sous_categorie=ss_cat1, montant=1)
        create_ligne(sous_categorie=ss_cat2, montant=1)
        create_ligne(sous_categorie=ss_cat1, montant=-10)

        assert Ligne.objects.total_recette(annee=2026) == 2  # noqa: PLR2004

    def test_total_depenses(self):
        ss_cat1 = create_sous_categorie()
        ss_cat2 = create_sous_categorie(categorie="Super", nom="Nom")

        create_ligne(sous_categorie=ss_cat1, montant=1)
        create_ligne(sous_categorie=ss_cat2, montant=-1)
        create_ligne(sous_categorie=ss_cat1, montant=-10)

        assert Ligne.objects.total_depenses(annee=2026) == -11  # noqa: PLR2004

    def test_annee_filter(self):
        create_ligne(date=dt.date(2026, 4, 30))
        ligne2 = create_ligne(date=dt.date(2026, 5, 1))
        ligne3 = create_ligne(date=dt.date(2027, 4, 30))
        create_ligne(date=dt.date(2027, 5, 1))

        assert list(Ligne.objects.for_annee(2026)) == [ligne2, ligne3]
