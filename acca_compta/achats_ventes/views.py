from typing import TYPE_CHECKING

from django.contrib.auth.decorators import login_required
from django.shortcuts import render

from acca_compta.journal_comptable.models import Categorie
from acca_compta.journal_comptable.models import Ligne

if TYPE_CHECKING:
    from django.http import HttpResponse


@login_required
def consulter_achats_ventes(request, annee: int) -> HttpResponse:
    return render(
        request=request,
        template_name="achats_ventes/consulter.html",
        context={
            "recettes": {
                "total": Ligne.objects.total_recette(annee),
                "categories": Categorie.objects.categories_avec_recettes_annotated(
                    annee,
                )
                .order_by("total")
                .reverse(),
            },
            "depenses": {
                "total": Ligne.objects.total_depenses(annee),
                "categories": Categorie.objects.categories_avec_depenses_annotated(
                    annee,
                )
                .order_by("total")
                .reverse(),
            },
        },
    )
