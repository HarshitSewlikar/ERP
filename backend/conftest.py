import pytest
from django.contrib.auth.hashers import check_password, identify_hasher, make_password
from django.core.cache import cache
from django.db import connection
from rest_framework.test import APIClient

from erp_project.test_hashers import FastPBKDF2PasswordHasher

DEMO_PASSWORD = "Train@2026"  # noqa: S105 - the published password of the training users (section 5.3)


@pytest.fixture(scope="session")
def django_db_setup(django_db_blocker):
    """Use erp_training_demo_test as restored (decision D3): nothing is created, migrated or flushed.

    Each test that asks for the database runs inside a transaction that is rolled back afterwards. The one
    lasting change: the training users' known password is re-hashed with the fast test hasher, so a sign-in
    test does not spend 0.45 s per password check. scripts/reset-demo-db.ps1 undoes it.
    """
    from users.models import User

    with django_db_blocker.unblock():
        assert connection.settings_dict["NAME"].endswith("_test"), "tests must run on the _test database"
        for user in User.objects.all():
            encoded = user.password or ""
            try:
                hasher = identify_hasher(encoded)
            except ValueError:
                continue  # an unusable password (demo.user, demo.md) stays unusable
            if hasher.decode(encoded).get("iterations") == FastPBKDF2PasswordHasher.iterations:
                continue
            if check_password(DEMO_PASSWORD, encoded):
                User.objects.filter(pk=user.pk).update(password=make_password(DEMO_PASSWORD))


@pytest.fixture(autouse=True)
def _clear_cache():
    cache.clear()
    yield
    cache.clear()


@pytest.fixture
def api():
    return APIClient(REMOTE_ADDR="10.0.0.1", HTTP_USER_AGENT="pytest")


@pytest.fixture
def sign_in(api):
    """Signs `api` in through the real two-step flow; it then carries the bearer token and the session cookies."""

    def _sign_in(user_name: str, unit: str = "1", year: str = "04/2026", client: APIClient | None = None) -> str:
        client = client or api
        body = {"user_name": user_name, "password": DEMO_PASSWORD, "profcen_cd": unit, "financial_year": year}
        response = client.post("/api/auth/login/finalize/", body, format="json")
        assert response.status_code == 200, response.json()
        access = response.json()["data"]["access"]
        client.credentials(HTTP_AUTHORIZATION=f"Bearer {access}")
        return access

    return _sign_in
