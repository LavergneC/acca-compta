from typing import TYPE_CHECKING

from django.contrib.auth.decorators import login_required
from django.shortcuts import render

if TYPE_CHECKING:
    from django.http import HttpResponse


@login_required
def consulter_achats_ventes(request) -> HttpResponse:
    return render(
        request=request,
        template_name="achats_ventes/consulter.html",
    )
