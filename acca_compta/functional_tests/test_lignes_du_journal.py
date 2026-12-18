import datetime as dt

import pytest
from functional_tests.base import FunctionalTest
from selenium.common.exceptions import NoSuchElementException
from selenium.webdriver.common.by import By
from selenium.webdriver.support.select import Select

from acca_compta.journal_comptable.models import Ligne
from acca_compta.journal_comptable.tests.factories import create_annee
from acca_compta.journal_comptable.tests.factories import create_compte
from acca_compta.journal_comptable.tests.factories import create_ligne
from acca_compta.journal_comptable.tests.factories import create_sous_categorie
from acca_compta.users.models import User


class LignesDuJournal(FunctionalTest):
    def setUp(self) -> None:
        super().setUp()
        self.login()
        create_annee(2025)
        create_annee(2026)
        self.ligne1 = create_ligne(
            date=dt.date(year=2026, month=7, day=4),
            compte=create_compte(nom="Banque"),
            sous_categorie=create_sous_categorie("Grand gibier", "chevreuil"),
            montant=-258.54,
            user=self.user,
        )
        self.ligne2 = create_ligne(
            date=dt.date(year=2026, month=7, day=1),
            compte=create_compte(nom="Livret A"),
            sous_categorie=create_sous_categorie("Intérêts", "Livret A"),
            montant=260.00,
            user=self.user,
        )
        self.ligne3 = create_ligne(
            date=dt.date(year=2026, month=4, day=1),
            compte=create_compte(nom="Autre"),
            sous_categorie=create_sous_categorie("Tasse", "Chiba"),
            montant=12.00,
            user=self.user,
        )
        create_sous_categorie(categorie="Frais généraux", nom="Papeterie")
        create_compte("Caisse")

        other_user = User.objects.create_user(
            username="Pierre",
            password="testpassword",  # noqa: S106
        )
        self.ligne4 = create_ligne(
            date=dt.date(year=2026, month=4, day=1),
            compte=create_compte(nom="Autre"),
            sous_categorie=create_sous_categorie("Tasse", "Chiba"),
            montant=12.00,
            user=other_user,
        )

    def test_consulter_journal(self):
        # Depuis la page de garde
        self.browser.get(self.live_server_url)
        self.wait_for_page("ACCA Compta")

        # L'utilisateur utilise le menu pour accéder à la lecture du Journal Comptable
        self.browser.find_element(By.LINK_TEXT, "Journal Comptable").click()
        self.wait_for_page("Journal comptable")

        # Les informations de la BDD sont correctement affichées
        pk1 = self.ligne1.pk
        ligne1 = self.browser.find_element(By.ID, f"id_ligne_{pk1}")
        assert ligne1.find_element(By.ID, f"id_date_{pk1}").text == "04/07/2026"
        assert ligne1.find_element(By.ID, f"id_compte_{pk1}").text == "Banque"
        assert (
            ligne1.find_element(By.ID, f"id_categorie_{pk1}").text
            == "Grand gibier - chevreuil"
        )
        assert ligne1.find_element(By.ID, f"id_montant_{pk1}").text == "-258,54 €"

        pk2 = self.ligne2.pk
        ligne2 = self.browser.find_element(By.ID, f"id_ligne_{pk2}")
        assert ligne2.find_element(By.ID, f"id_date_{pk2}").text == "01/07/2026"
        assert ligne2.find_element(By.ID, f"id_compte_{pk2}").text == "Livret A"
        assert (
            ligne2.find_element(By.ID, f"id_categorie_{pk2}").text
            == "Intérêts - Livret A"
        )
        assert ligne2.find_element(By.ID, f"id_montant_{pk2}").text == "+260,00 €"

        pk3 = self.ligne3.pk
        with pytest.raises(NoSuchElementException):
            self.browser.find_element(By.ID, f"id_ligne_{pk3}")

        annee_selection = Select(self.browser.find_element(By.ID, "id_annee_selection"))
        annee_selection.select_by_visible_text("2025 - 2026")
        self.browser.find_element(By.ID, "id_changer-d-annee").click()

        self.wait_for_page("ACCA Compta")
        self.browser.find_element(By.LINK_TEXT, "Journal Comptable").click()
        self.wait_for_page("Journal comptable")

        ligne3 = self.browser.find_element(By.ID, f"id_ligne_{pk3}")
        assert ligne3.find_element(By.ID, f"id_date_{pk3}").text == "01/04/2026"

        with pytest.raises(NoSuchElementException):
            self.browser.find_element(By.ID, f"id_ligne_{pk1}")

        with pytest.raises(NoSuchElementException):
            self.browser.find_element(By.ID, f"id_ligne_{pk2}")

        # Ligne de l'autre utilisateur non affichée
        with pytest.raises(NoSuchElementException):
            self.browser.find_element(By.ID, f"id_ligne_{self.ligne4.pk}")

    def test_ajouter_une_recette(self):
        # Depuis la page de garde
        self.browser.get(self.live_server_url)
        self.wait_for_page("ACCA Compta")

        # L'utilisateur utilise le menu pour accéder au journal
        self.browser.find_element(By.LINK_TEXT, "Journal Comptable").click()
        self.wait_for_page("Journal comptable")

        # Il clique sur le bouton d'ajout de ligne
        self.browser.find_element(By.ID, "id_ajouter-ligne-button").click()
        form = self.wait_for_element("id_form-nouvelle-ligne")

        # L'utilisateur sélectionne le compte
        compte_selection = Select(form.find_element(By.ID, "id_compte"))
        compte_selection.select_by_visible_text("Caisse")

        # La sous catégorie est verrouillée tant que la meta-catégorie n'est pas
        # sélectionnée
        sous_categorie = form.find_element(By.ID, "id_sous_categorie")
        assert not sous_categorie.is_enabled()

        # Sélectionne la meta-catégorie
        categorie = Select(form.find_element(By.ID, "id_categorie"))
        categorie.select_by_visible_text("Frais généraux")

        # Sélectionne la catégorie
        form = self.wait_for_element("id_form-nouvelle-ligne")
        categorie = Select(form.find_element(By.ID, "id_sous_categorie"))
        categorie.select_by_visible_text("Frais généraux - Papeterie")

        # Sélectionne la date
        date_element = self.browser.find_element(By.ID, "id_date")
        date_element.send_keys("2026-07-15")

        # Ajoute le montant de -10€50
        montant_element = self.browser.find_element(By.ID, "id_montant")
        montant_element.send_keys("-10.50")

        # Valide l'ajout
        self.browser.find_element(By.ID, "id_form-submit-button").click()

        # Un message de succès s'affiche
        self.wait_for_message("Ligne comptable ajoutée")

        # L'utilisateur va voir son ajout dans le journal comptable
        # depuis l'url
        self.browser.get(self.live_server_url + "/2026/journal_comptable/consulter")
        self.wait_for_page("Journal comptable")

        # Il repère la ligne qu'il vient d'ajouter
        new_id = Ligne.objects.last().pk
        ligne1 = self.browser.find_element(By.ID, f"id_ligne_{new_id}")

        # Les informations correspondent
        assert ligne1.find_element(By.ID, f"id_date_{new_id}").text == "15/07/2026"
        assert ligne1.find_element(By.ID, f"id_compte_{new_id}").text == "Caisse"
        assert (
            ligne1.find_element(By.ID, f"id_categorie_{new_id}").text
            == "Frais généraux - Papeterie"
        )
        assert ligne1.find_element(By.ID, f"id_montant_{new_id}").text == "-10,50 €"

    def test_modifier_une_ligne(self):
        # Depuis la page de garde
        self.browser.get(self.live_server_url)
        self.wait_for_page("ACCA Compta")

        # L'utilisateur utilise le menu pour accéder au journal
        self.browser.find_element(By.LINK_TEXT, "Journal Comptable").click()
        self.wait_for_page("Journal comptable")

        # La ligne 2 est présente
        pk2 = self.ligne2.pk
        ligne2 = self.browser.find_element(By.ID, f"id_ligne_{pk2}")
        assert ligne2.find_element(By.ID, f"id_date_{pk2}").text == "01/07/2026"
        assert ligne2.find_element(By.ID, f"id_compte_{pk2}").text == "Livret A"
        assert (
            ligne2.find_element(By.ID, f"id_categorie_{pk2}").text
            == "Intérêts - Livret A"
        )
        assert ligne2.find_element(By.ID, f"id_montant_{pk2}").text == "+260,00 €"

        # Il clique sur le bouton d'édition
        ligne2.find_element(By.ID, f"id_edit-button-{pk2}").click()

        # Il obtiens un formulaire
        form = self.wait_for_element(f"id_form-ligne-{pk2}")

        # il vérifies les informations pré-remplie
        assert form.find_element(By.ID, "id_date").text == "15/07/2026"
        assert form.find_element(By.ID, "id_compte").text == "Caisse"
        assert form.find_element(By.ID, "id_categorie").text == "Frais généraux"
        assert (
            form.find_element(By.ID, "id_sous_categorie").text
            == "Frais généraux - Papeterie"
        )
        assert form.find_element(By.ID, "id_montant").text == "-10,50 €"

        # Il modifie la catégorie
        categorie = Select(form.find_element(By.ID, "id_categorie"))
        categorie.select_by_visible_text("Grand gibier")
        sous_categorie = Select(form.find_element(By.ID, "id_sous_categorie"))
        sous_categorie.select_by_visible_text("Grand gibier - chevreuil")
        form.find_element(By.ID, f"id_form-{pk2}-submit-button").click()

        ligne2 = self.wait_for_element(f"id_ligne_{pk2}")
        assert ligne2.find_element(By.ID, f"id_date_{pk2}").text == "01/07/2026"
        assert ligne2.find_element(By.ID, f"id_compte_{pk2}").text == "Livret A"
        assert (
            ligne2.find_element(By.ID, f"id_categorie_{pk2}").text
            == "Grand gibier - chevreuil"
        )
        assert ligne2.find_element(By.ID, f"id_montant_{pk2}").text == "+260,00 €"

    def test_supprimer_une_ligne(self):
        # Depuis la page de garde
        self.browser.get(self.live_server_url)
        self.wait_for_page("ACCA Compta")

        # L'utilisateur utilise le menu pour accéder au journal
        self.browser.find_element(By.LINK_TEXT, "Journal Comptable").click()
        self.wait_for_page("Journal comptable")

        # La ligne 2 est présente
        pk2 = self.ligne2.pk
        ligne2 = self.browser.find_element(By.ID, f"id_ligne_{pk2}")
        assert ligne2.find_element(By.ID, f"id_date_{pk2}").text == "01/07/2026"
        assert ligne2.find_element(By.ID, f"id_compte_{pk2}").text == "Livret A"
        assert (
            ligne2.find_element(By.ID, f"id_categorie_{pk2}").text
            == "Intérêts - Livret A"
        )
        assert ligne2.find_element(By.ID, f"id_montant_{pk2}").text == "+260,00 €"

        # Il clique sur le bouton de suppression
        ligne2.find_element(By.ID, f"id_delete-button-{pk2}").click()
        self.wait_for_click_element("modal_delete_button_1_id")

        # Un message de succès s'affiche
        self.wait_for_message("Ligne comptable supprimée avec succès")

        # La ligne est supprimée
        with pytest.raises(NoSuchElementException):
            self.browser.find_element(By.ID, f"id_ligne_{pk2}")

        self.browser.find_element(By.LINK_TEXT, "Journal Comptable").click()
        self.wait_for_page("Journal comptable")

        with pytest.raises(NoSuchElementException):
            self.browser.find_element(By.ID, f"id_ligne_{pk2}")
