from django.db import models

from acca_compta.journal_comptable.managers import CategorieManagerQuerySet
from acca_compta.journal_comptable.managers import LigneManagerQuerySet


class Categorie(models.Model):
    nom = models.CharField(unique=True)

    objects = CategorieManagerQuerySet().as_manager()

    def __str__(self) -> str:
        return self.nom


class SousCategorie(models.Model):
    nom = models.CharField()
    categorie = models.ForeignKey(
        "journal_comptable.Categorie",
        on_delete=models.CASCADE,
    )

    def __str__(self) -> str:
        return str(self.categorie) + " - " + self.nom


class Ligne(models.Model):
    date = models.DateField()
    compte = models.ForeignKey("journal_comptable.Compte", on_delete=models.CASCADE)
    sous_categorie = models.ForeignKey(
        "journal_comptable.SousCategorie",
        on_delete=models.CASCADE,
    )
    montant = models.DecimalField(decimal_places=2, max_digits=9)
    user = models.ForeignKey(
        "users.User",
        on_delete=models.CASCADE,
        default=None,
        null=True,
    )

    objects = LigneManagerQuerySet().as_manager()

    def __str__(self) -> str:
        return (
            f"{self.date!s}-{self.compte!s}-{self.sous_categorie!s}- {self.montant} €"
        )


class Compte(models.Model):
    nom = models.CharField()

    def __str__(self) -> str:
        return self.nom


class Annee(models.Model):
    annee_debut = models.IntegerField(unique=True)

    def __str__(self) -> str:
        return f"{self.annee_debut} - {self.annee_debut + 1}"
