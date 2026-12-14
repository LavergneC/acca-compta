from django import forms

from acca_compta.journal_comptable.models import Annee


class AnneeSelectForm(forms.Form):
    annee_selection = forms.ModelChoiceField(
        queryset=Annee.objects.all().order_by("annee_debut").reverse(),
        label="Année sélectionnée",
        widget=forms.Select(attrs={"class": "form-select"}),
    )
