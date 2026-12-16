from datetime import datetime
from typing import TYPE_CHECKING

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect
from django.shortcuts import render
from django.views.decorators.http import require_POST

from acca_compta.journal_comptable.models import Annee

if TYPE_CHECKING:
    from django.http import HttpRequest
    from django.http import HttpResponse

from django.shortcuts import get_object_or_404


# La homepage par défaut (sans année passé dans le chemin) retourne vers
# "/YYYY" avec YYYY correspondant à l'année (modèle) la plus récente.
# S'il n'y a aucune année, on créer une instance d'année pour l'année fiscale
# courante.
# Le chemin "/YYYY" point vers homepage_annee ci-après
def homepage(request: HttpRequest) -> HttpResponse:
    derniere_annee: Annee | None = Annee.objects.order_by("annee_debut").last()

    if derniere_annee is None:
        maintenant = datetime.now()  # noqa: DTZ005
        annee_courante = maintenant.year

        mois_de_mai = 5
        if maintenant.month < mois_de_mai:
            annee_courante -= 1

        derniere_annee = Annee.objects.create(annee_debut=annee_courante)

    return redirect("/" + str(derniere_annee.annee_debut))


def homepage_annee(request: HttpRequest, annee: int) -> HttpResponse:
    get_object_or_404(Annee, annee_debut=annee)
    return render(request, "pages/home.html")


@login_required
@require_POST
def annee_selection(request: HttpRequest) -> HttpResponse:
    annee = get_object_or_404(Annee, pk=request.POST["annee_selection"])
    messages.success(request, f"Année comptable sélectionnée : {annee!s}")

    return redirect("/" + str(annee.annee_debut))
