from http import HTTPStatus

import pytest
from freezegun import freeze_time

pytestmark = pytest.mark.django_db


class TestBaseViews:
    def test_homepage_redirige_vers_homepage_avec_annee(self, client):
        with freeze_time("2023-01-03"):
            response = client.get("/")
            assert response.status_code == HTTPStatus.FOUND
            assert response.url == "/2022"

        with freeze_time("2026-09-03"):
            response = client.get("/")
            assert response.url == "/2026"

    def test_homepage_avec_annee(self, client):
        response = client.get("/2026")
        assert response.status_code == HTTPStatus.OK
        assert "pages/home.html" in [t.name for t in response.templates]

        response = client.get("/2020")
        assert response.status_code == HTTPStatus.OK
        assert "pages/home.html" in [t.name for t in response.templates]
