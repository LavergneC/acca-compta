from config.form import AnneeSelectForm


def annee_select(request) -> dict[str, AnneeSelectForm]:
    annee = request.resolver_match.kwargs.get("annee")
    return {"annee_form": AnneeSelectForm(pre_select_annee=annee)}
