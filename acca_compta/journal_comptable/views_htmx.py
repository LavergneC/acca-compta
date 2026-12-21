from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
from django.shortcuts import redirect
from django.shortcuts import render
from django.urls import reverse
from django.views.decorators.http import require_GET
from django.views.decorators.http import require_POST

from acca_compta.journal_comptable.forms import NouvelleLigneForm
from acca_compta.journal_comptable.models import Ligne
from acca_compta.utils import dans_l_annee_fiscale
from acca_compta.utils import require_htmx


@login_required
@require_GET
@require_htmx
def edit_nouvelle_ligne(request, annee: int) -> HttpResponse:
    return render(
        request,
        template_name="journal_comptable/components/edit_nouvelle_ligne.html",
        context={"form": NouvelleLigneForm()},
    )


@login_required
@require_GET
@require_htmx
def cancel_edit_nouvelle_ligne(request, annee: int) -> HttpResponse:
    return HttpResponse()


@login_required
@require_POST
@require_htmx
def submit_half_nouvelle_ligne(request, annee: int) -> HttpResponse:
    form = NouvelleLigneForm(initial=request.POST.dict())
    return render(
        request,
        template_name="journal_comptable/components/edit_nouvelle_ligne.html",
        context={"form": form},
    )


@login_required
@require_POST
@require_htmx
def submit_nouvelle_ligne(request, annee: int) -> HttpResponse:
    form = NouvelleLigneForm(data=request.POST)
    if form.is_valid() is False:
        return render(
            request,
            template_name="journal_comptable/components/edit_nouvelle_ligne.html",
            context={"form": form},
        )

    if dans_l_annee_fiscale(date=form.cleaned_data["date"], annee=annee) is False:
        msg = (
            "La date indiquée est en dehors de l'année fiscale sélectionnée : "
            f"{annee} - {annee + 1}."
        )
        messages.error(request, msg)

        return render(
            request,
            template_name="journal_comptable/components/edit_nouvelle_ligne.html",
            context={"form": form},
        )

    messages.success(request, "Ligne comptable ajoutée")

    ligne = form.save()
    ligne.user = request.user
    ligne.save()

    return redirect(
        reverse(
            "journal_comptable:text_ligne",
            kwargs={"pk": ligne.pk, "annee": annee},
        ),
    )


@require_GET
@require_htmx
def text_ligne(request, annee: int, pk: int) -> HttpResponse:
    return render(
        request,
        template_name="journal_comptable/components/text_ligne.html",
        context={"ligne": Ligne.objects.get(pk=pk)},
    )


@require_POST
@require_htmx
@login_required
def supprimer_ligne(request, annee: int, pk: int) -> HttpResponse:
    Ligne.objects.get(pk=pk).delete()
    messages.success(request, "Ligne supprimée avec succès")
    return HttpResponse(request)
