"""D-03: the module gate (section 4.5 wall 1) and the 6.4 acceptance check on MIS."""

import pytest
from django.test import override_settings

from users.models import RoleRight

pytestmark = [pytest.mark.django_db, pytest.mark.demo_data]


def test_viewer_reaches_mis_and_an_unknown_path_is_a_json_404(api, sign_in):
    sign_in("viewer")
    response = api.get("/api/mis/")
    assert response.status_code == 404
    assert response.json()["error"]["code"] == "not_found"


@override_settings(DEBUG=True)
def test_an_unknown_api_path_is_a_json_404_with_debug_on_too(api):
    response = api.get("/api/no/such/thing/")
    assert response.status_code == 404
    assert response.json()["error"]["code"] == "not_found"


def test_removing_view_on_9001_closes_mis_on_the_next_request(api, sign_in):
    """6.4 acceptance: with SQL only, take VIEWER's View on 9001 away -> /api/mis/ answers 403."""
    sign_in("viewer")
    assert api.get("/api/mis/").status_code == 404
    RoleRight.objects.filter(role_name="VIEWER", menu_id=9001, profcen_cd="1").update(view_right="N")
    response = api.get("/api/mis/")
    assert response.status_code == 403
    error = response.json()["error"]
    assert error["code"] == "module_denied"
    assert error["details"] == {"module": "mis"}
    assert api.get("/api/mis/summary/").status_code == 403


@pytest.mark.parametrize(
    "user_name, path",
    [("stores", "/api/sales/anything/"), ("sales", "/api/materials/anything/"), ("md", "/api/admin/users/")],
)
def test_a_module_without_any_view_right_is_403(api, sign_in, user_name, path):
    sign_in(user_name)
    for method in (api.get, api.post, api.delete):
        response = method(path)
        assert response.status_code == 403
        assert response.json()["error"]["code"] == "module_denied"


def test_module_keys_compare_case_insensitively(api, sign_in):
    sign_in("stores")
    assert api.get("/api/SALES/x/").status_code == 403


def test_superuser_passes_every_module(api, sign_in):
    """The gate lets a superuser through. A real screen answers; an unknown path is 404, never 403."""
    sign_in("admin")
    assert api.get("/api/admin/users/").status_code == 200
    for path in ("/api/sales/x/", "/api/materials/x/", "/api/mis/"):
        assert api.get(path).status_code == 404


def test_paths_that_are_not_modules_are_not_gated(api, sign_in):
    sign_in("stores")
    assert api.get("/api/users/me/").status_code == 200
    assert api.get("/api/auth/switch-context/").status_code == 200


def test_auth_and_account_paths_never_open_the_menu_index(api, sign_in, monkeypatch):
    """Refresh, logout and /me must not pay for the rights fingerprint (and must not fail when it cannot)."""
    sign_in("stores")

    def fail():
        raise AssertionError("the module gate opened the menu index")

    monkeypatch.setattr("core.module_gate.rights.menu_index", fail)
    assert api.get("/api/users/me/").status_code == 200
    assert api.post("/api/auth/logout/").status_code == 204


def test_without_a_token_the_gate_stays_out_of_the_way(api, django_assert_num_queries):
    with django_assert_num_queries(1):
        assert api.get("/api/health/").status_code == 200
    assert api.get("/api/sales/x/").status_code == 404


def test_a_revoked_token_is_left_to_the_view(api, sign_in):
    sign_in("stores")
    api.post("/api/auth/logout/")
    assert api.get("/api/sales/x/").status_code == 404  # no such endpoint; a real one answers 401


@override_settings(MODULE_GATE_OPEN_PATHS=[r"^/api/sales/customers/picker/"])
def test_the_master_pickers_are_readable_from_any_module(api, sign_in):
    sign_in("stores")
    assert api.get("/api/sales/customers/picker/").status_code == 404
    assert api.post("/api/sales/customers/picker/").status_code == 403
    assert api.get("/api/sales/customers/").status_code == 403
