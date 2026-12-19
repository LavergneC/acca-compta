from django.contrib import admin

from acca_compta.journal_comptable.models import Annee
from acca_compta.journal_comptable.models import Categorie
from acca_compta.journal_comptable.models import Compte
from acca_compta.journal_comptable.models import Ligne
from acca_compta.journal_comptable.models import SousCategorie

admin.site.register(Ligne)
admin.site.register(Annee)
admin.site.register(Compte)
admin.site.register(Categorie)
admin.site.register(SousCategorie)
