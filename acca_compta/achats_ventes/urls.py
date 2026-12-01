from django.urls import path

from acca_compta.achats_ventes.views import consulter_achats_ventes

app_name = "achats_ventes"


urlpatterns = [
    path("consulter", view=consulter_achats_ventes, name="consulter"),
]
