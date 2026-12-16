from django import forms

from acca_compta.journal_comptable.models import Annee


class AnneeSelectForm(forms.Form):
    annee_selection = forms.ModelChoiceField(
        queryset=Annee.objects.all().order_by("annee_debut").reverse(),
        label="Année sélectionnée",
        widget=forms.Select(attrs={"class": "form-select"}),
        empty_label=None,
    )

    def __init__(self, *args, pre_select_annee: int | None = None, **kwargs):
        super().__init__(*args, **kwargs)

        if pre_select_annee is None:
            self.fields["annee_selection"].initial = (
                Annee.objects.all().order_by("annee_debut").last()
            )
        else:
            self.fields["annee_selection"].initial = Annee.objects.get(
                annee_debut=pre_select_annee,
            )
