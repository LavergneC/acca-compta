from config.form import AnneeSelectForm


def annee_select(request) -> dict[str, AnneeSelectForm]:
    return {"annee_form": AnneeSelectForm()}
