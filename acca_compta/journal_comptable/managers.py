from django.db import models


class CategorieManager(models.Manager["Categorie"]):  # pyright: ignore[reportUndefinedVariable]
    def categories_with_recettes(self):
        return self.filter(souscategorie__ligne__montant__gt=0).distinct()

    def categories_with_depenses(self):
        return self.filter(souscategorie__ligne__montant__lt=0).distinct()

    def categories_avec_depenses_annotated(self):
        from acca_compta.journal_comptable.models import SousCategorie  # noqa: PLC0415

        return (
            self.categories_with_depenses()
            .annotate(
                total=models.Sum(
                    "souscategorie__ligne__montant",
                    filter=models.Q(souscategorie__ligne__montant__lt=0),
                ),
            )
            .prefetch_related(
                models.Prefetch(
                    "souscategorie_set",
                    queryset=SousCategorie.objects.annotate(
                        total=models.Sum(
                            "ligne__montant",
                            filter=models.Q(ligne__montant__lt=0),
                        ),
                    ),
                ),
            )
        )

    def categories_avec_recettes_annotated(self):
        from acca_compta.journal_comptable.models import SousCategorie  # noqa: PLC0415

        return (
            self.categories_with_recettes()
            .annotate(
                total=models.Sum(
                    "souscategorie__ligne__montant",
                    filter=models.Q(souscategorie__ligne__montant__gt=0),
                ),
            )
            .prefetch_related(
                models.Prefetch(
                    "souscategorie_set",
                    queryset=SousCategorie.objects.annotate(
                        total=models.Sum(
                            "ligne__montant",
                            filter=models.Q(ligne__montant__gt=0),
                        ),
                    ),
                ),
            )
        )


class LigneManager(models.Manager["Ligne"]):  # pyright: ignore[reportUndefinedVariable]
    def total_recette(self) -> float:
        return sum(recette.montant for recette in self.filter(montant__gt=0))

    def total_depenses(self):
        return sum(recette.montant for recette in self.filter(montant__lt=0))
