from acca_compta.journal_comptable.models import Annee
from config.form import AnneeSelectForm


def annee_select(request) -> dict[str, AnneeSelectForm]:
    annee = request.resolver_match.kwargs.get("annee")

    if Annee.objects.filter(annee_debut=annee).exists():
        return {"annee_form": AnneeSelectForm(pre_select_annee=annee)}

    return {}
