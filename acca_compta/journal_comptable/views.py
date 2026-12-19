import datetime as dt
from typing import TYPE_CHECKING

from django.contrib.auth.decorators import login_required
from django.shortcuts import render

from acca_compta.journal_comptable.models import Ligne

if TYPE_CHECKING:
    from django.http import HttpResponse


@login_required
def consulter_journal(request, annee: int) -> HttpResponse:
    start_date = dt.date(year=annee, month=5, day=1)
    end_date = dt.date(year=annee + 1, month=4, day=30)
    lignes = (
        Ligne.objects.filter(date__range=(start_date, end_date), user=request.user)
        .order_by("date")
        .reverse()
    )

    return render(
        request=request,
        template_name="journal_comptable/consulter.html",
        context={"lignes": lignes},
    )
