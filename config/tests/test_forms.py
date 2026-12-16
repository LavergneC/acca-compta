import pytest

from acca_compta.journal_comptable.tests.factories import create_annee
from config.form import AnneeSelectForm

pytestmark = pytest.mark.django_db


class TestAnneeSelectForm:
    def test_form_renders_fields(self):
        form = AnneeSelectForm()
        assert 'id="id_annee_selection"' in form.as_p()
        assert form.fields["annee_selection"].label == "Année sélectionnée"

    def test_annees_disponibles(self):
        create_annee(annee_debut=2025)
        create_annee(annee_debut=2016)
        create_annee(annee_debut=2026)

        form = AnneeSelectForm()

        choices = [str(annee) for annee in form.fields["annee_selection"].queryset]
        assert choices == [
            "2026 - 2027",
            "2025 - 2026",
            "2016 - 2017",
        ], choices

    def test_from_initial_value(self):
        create_annee(annee_debut=2025)
        annee_2026 = create_annee(annee_debut=2026)
        annee_2016 = create_annee(annee_debut=2016)

        assert AnneeSelectForm().fields["annee_selection"].initial == annee_2026
        assert (
            AnneeSelectForm(pre_select_annee=2016).fields["annee_selection"].initial
            == annee_2016
        )
