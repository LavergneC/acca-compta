import datetime as dt

import pytest
from selenium.common.exceptions import NoSuchElementException
from selenium.webdriver.common.by import By

from acca_compta.functional_tests.base import FunctionalTest
from acca_compta.journal_comptable.tests.factories import create_ligne
from acca_compta.journal_comptable.tests.factories import create_sous_categorie
from acca_compta.users.models import User


def float_euro(value: float) -> str:
    return f"{value:.2f} €".replace(".", ",")


class AchatVentes(FunctionalTest):
    def setUp(self) -> None:
        super().setUp()
        self.login()

        self.sous_categorie_chevreuil = create_sous_categorie(
            "Grand gibier",
            "Chevreuil",
        )

        create_ligne(sous_categorie=self.sous_categorie_chevreuil, montant=-258.54)
        create_ligne(sous_categorie=self.sous_categorie_chevreuil, montant=-100)
        create_ligne(sous_categorie=self.sous_categorie_chevreuil, montant=12.12)
        create_ligne(sous_categorie=self.sous_categorie_chevreuil, montant=11.11)

        self.sous_categorie_sanglier = create_sous_categorie("Grand gibier", "Sanglier")
        create_ligne(sous_categorie=self.sous_categorie_sanglier, montant=10)

        self.sous_categorie_livret_a = create_sous_categorie("Intérêts", "Livret A")
        create_ligne(sous_categorie=self.sous_categorie_livret_a, montant=260.00)

        self.sous_categorie_masque = create_sous_categorie("Autre", "Année")
        create_ligne(
            sous_categorie=self.sous_categorie_masque,
            date=dt.date(2026, 4, 29),
            montant=789,
        )

        other_user = User.objects.create_user(
            username="Pierre",
            password="testpassword",  # noqa: S106
        )
        self.ligne_autre_utilisateur = create_ligne(
            sous_categorie=self.sous_categorie_livret_a,
            montant=10000,
            user=other_user,
        )

    def test_achats_ventes(self):
        # Tableau attendu :
        # - Recettes                        293.23  (33.23 + 260)
        #    - Grand gibier                 33.23   (23.23 + 10)
        #       - Chevreuil                 23.23   (12.12 + 11.11)
        #       - Sanglier                  10
        #    - Intérêts - Livret A          260
        #
        # - Dépenses                        -358.54
        #   - Grand gibier - Chevreuil      -358.54 (-258.54 + -100)
        expected_lignes: dict[str, str] = {
            "Recettes": float_euro(293.23),
            "Grand gibier": float_euro(33.23),
            "Chevreuil": float_euro(23.23),
            "Sanglier": float_euro(10),
            "Intérêts - Livret A": float_euro(260),
            "Dépenses": float_euro(-358.54),
            "Grand gibier - Chevreuil": float_euro(-358.54),
        }

        self.browser.get(self.live_server_url)
        self.wait_for_page("ACCA Compta")

        # L'utilisateur utilise le menu pour accéder à l'Achats et Ventes
        self.browser.find_element(By.LINK_TEXT, "Achats et Ventes").click()
        self.wait_for_page("Achats et Ventes")

        # Recettes
        recettes = self.browser.find_element(By.ID, "id_recettes")
        assert (
            recettes.find_element(By.ID, "id_value_recette").text
            == expected_lignes["Recettes"]
        )

        # Recettes / Grand gibier
        categorie_1 = self.browser.find_element(
            By.ID,
            f"id_recette_categorie_{self.sous_categorie_chevreuil.categorie.pk}",
        )
        assert (
            categorie_1.find_element(By.ID, "id_text_recette_2").text
            == self.sous_categorie_chevreuil.categorie.nom
        )
        assert (
            categorie_1.find_element(By.ID, "id_value_recette_2").text
            == expected_lignes["Grand gibier"]
        )

        # Recettes / Grand gibier / Chevreuil
        sous_categorie_1 = self.browser.find_element(
            By.ID,
            f"id_recette_sous_categorie_{self.sous_categorie_chevreuil.pk}",
        )
        assert (
            sous_categorie_1.find_element(By.ID, "id_text_s_recette_1").text
            == self.sous_categorie_chevreuil.nom
        )
        assert (
            sous_categorie_1.find_element(By.ID, "id_value_s_recette_1").text
            == expected_lignes["Chevreuil"]
        )

        # Recettes / Grand gibier / Sanglier
        sous_categorie_2 = self.browser.find_element(
            By.ID,
            f"id_recette_sous_categorie_{self.sous_categorie_sanglier.pk}",
        )
        assert (
            sous_categorie_2.find_element(By.ID, "id_text_s_recette_2").text
            == self.sous_categorie_sanglier.nom
        )
        assert (
            sous_categorie_2.find_element(By.ID, "id_value_s_recette_2").text
            == expected_lignes["Sanglier"]
        )

        # Recettes / Intérêts - Livret A
        categorie_2 = self.browser.find_element(
            By.ID,
            f"id_recette_categorie_{self.sous_categorie_livret_a.categorie.pk}",
        )
        assert (
            categorie_2.find_element(By.ID, "id_text_recette_1").text
            == self.sous_categorie_livret_a.categorie.nom
        )
        assert (
            categorie_2.find_element(By.ID, "id_value_recette_1").text
            == expected_lignes["Intérêts - Livret A"]
        )

        # Recette masquée, autre année
        with pytest.raises(NoSuchElementException):
            self.browser.find_element(
                By.ID,
                f"id_recette_categorie_{self.sous_categorie_masque.categorie.pk}",
            )

        # Dépenses
        depenses = self.browser.find_element(By.ID, "id_depenses")
        assert (
            depenses.find_element(By.ID, "id_value_depenses").text
            == expected_lignes["Dépenses"]
        )

        # Dépenses / Grand gibier - Chevreuil
        categorie_2_bis = self.browser.find_element(
            By.ID,
            f"id_depense_categorie_{self.sous_categorie_chevreuil.categorie.pk}",
        )
        assert (
            categorie_2_bis.find_element(By.ID, "id_text_depense_1").text
            == self.sous_categorie_chevreuil.categorie.nom
        )
        assert (
            categorie_2_bis.find_element(By.ID, "id_value_depense_1").text
            == expected_lignes["Grand gibier - Chevreuil"]
        )
