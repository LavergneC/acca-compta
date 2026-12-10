from datetime import datetime
from typing import TYPE_CHECKING

from django.shortcuts import redirect

if TYPE_CHECKING:
    from django.http import HttpRequest
    from django.http import HttpResponse


def homepage(request: HttpRequest) -> HttpResponse:
    maintenant = datetime.now()  # noqa: DTZ005
    annee_courante = maintenant.year

    mois_de_mai = 5
    if maintenant.month < mois_de_mai:
        annee_courante -= 1

    return redirect("/" + str(annee_courante))
