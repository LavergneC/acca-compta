from http import HTTPStatus

import pytest
from django.urls import reverse

from acca_compta.users.models import User

pytestmark = pytest.mark.django_db


class TestConsulterAchatVentes:
    @pytest.fixture
    def url(self) -> str:
        return reverse("achats_ventes:consulter")

    @pytest.fixture(autouse=True)
    def login(self, client, request) -> None:
        if "no_login" in request.keywords:
            return
        client.force_login(User.objects.create_user("acca_bordeaux"))

    def test_access_consulter_achats_ventes(self, client, url: str):
        response = client.get(url)
        assert response.status_code == HTTPStatus.OK

    def test_consulter_achats_ventes_render_correct_template(self, client, url: str):
        response = client.get(url)

        assert "achats_ventes/consulter.html" in [t.name for t in response.templates]

    @pytest.mark.no_login
    def test_not_logged_user_cant_access(self, client, url: str):
        response = client.get(url)
        assert response.status_code == HTTPStatus.FOUND
