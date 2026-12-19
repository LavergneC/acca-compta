import datetime as dt
from typing import TYPE_CHECKING

from django.db import models

if TYPE_CHECKING:
    from acca_compta.users.models import User


# TODO refactorer les .prefetch_related
# également le fonctionnement global, il faut d abord construire une liste de
# ligne, puis les regrouper en catégories
class CategorieManagerQuerySet(models.QuerySet):
    def categories_with_recettes(self, annee: int, user: User) -> models.query.QuerySet:
        from acca_compta.journal_comptable.models import Ligne  # noqa: PLC0415

        return self.filter(
            souscategorie__ligne__montant__gt=0,
            souscategorie__ligne__in=Ligne.objects.filter(user=user).for_annee(annee),
        ).distinct()

    def categories_with_depenses(self, annee: int, user: User) -> models.query.QuerySet:
        from acca_compta.journal_comptable.models import Ligne  # noqa: PLC0415

        return self.filter(
            souscategorie__ligne__montant__lt=0,
            souscategorie__ligne__in=Ligne.objects.filter(user=user).for_annee(annee),
        ).distinct()

    def categories_avec_depenses_annotated(
        self,
        annee: int,
        user: User,
    ) -> models.query.QuerySet:
        from acca_compta.journal_comptable.models import SousCategorie  # noqa: PLC0415

        return (
            self.categories_with_depenses(annee, user)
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

    def categories_avec_recettes_annotated(
        self,
        annee: int,
        user: User,
    ) -> models.query.QuerySet:
        from acca_compta.journal_comptable.models import SousCategorie  # noqa: PLC0415

        return (
            self.categories_with_recettes(annee, user)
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


class LigneManagerQuerySet(models.QuerySet):  # pyright: ignore[reportUndefinedVariable]
    def total_recette(self, annee: int) -> float:
        return sum(
            recette.montant for recette in self.filter(montant__gt=0).for_annee(annee)
        )

    def total_depenses(self, annee: int):
        return sum(
            recette.montant for recette in self.filter(montant__lt=0).for_annee(annee)
        )

    def for_annee(self, annee: int):
        start_date = dt.date(year=annee, month=5, day=1)
        end_date = dt.date(year=annee + 1, month=4, day=30)

        return self.filter(date__range=(start_date, end_date))
