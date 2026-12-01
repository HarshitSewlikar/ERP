"""D-02: HasMenuCRUDPermission, the form check (section 4.5 wall 2)."""

import pytest

from users.models import Menu, User, UserRight

pytestmark = [pytest.mark.django_db, pytest.mark.demo_data, pytest.mark.urls("core.tests.permission_urls")]

INVOICES = "/api/sales/test-invoices/"
ONE = INVOICES + "7/"


def test_sales_in_unit_2_view_add_edit_but_not_delete(api, sign_in):
    sign_in("sales", unit="2")
    assert api.get(INVOICES).status_code == 200
    assert api.post(INVOICES, {}, format="json").status_code == 201
    assert api.put(ONE, {}, format="json").status_code == 200
    assert api.patch(ONE, {}, format="json").status_code == 200
    response = api.delete(ONE)
    assert response.status_code == 403
    error = response.json()["error"]
    assert error["code"] == "permission_denied"
    assert error["message"] == "You do not have the Delete right on Invoice."
    assert error["details"] == {"right": "can_delete", "module": "sales", "form_name": "frmInvoice"}


def test_action_flags_name_the_right_of_a_custom_action(api, sign_in):
    sign_in("sales", unit="2")
    assert api.get(ONE + "pdf/").status_code == 200
    assert api.get(ONE + "excel/").status_code == 403
    assert api.post(ONE + "approve/").status_code == 403


def test_viewer_views_and_changes_nothing(api, sign_in):
    sign_in("viewer")
    assert api.get(INVOICES).status_code == 200
    assert api.post(INVOICES, {}, format="json").status_code == 403
    assert api.put(ONE, {}, format="json").status_code == 403
    assert api.get(ONE + "pdf/").status_code == 403


def test_superuser_does_everything_but_approve(api, sign_in):
    sign_in("admin")
    assert api.get(INVOICES).status_code == 200
    assert api.delete(ONE).status_code == 204
    assert api.get(ONE + "excel/").status_code == 200
    response = api.post(ONE + "approve/")
    assert response.status_code == 403
    assert response.json()["error"]["message"] == "You do not have the Approve right on Invoice."


def test_a_users_own_exception_takes_effect_on_the_next_request(api, sign_in):
    sign_in("sales", unit="2")
    assert api.delete(ONE).status_code == 403
    sales = User.objects.get(user_name="sales")
    row = UserRight.objects.create(user_id=sales.id, menu_id=19, profcen_cd="2", delete_right="Y")
    assert api.delete(ONE).status_code == 204
    row.delete()
    assert api.delete(ONE).status_code == 403


def test_rights_are_those_of_the_session_unit(api, sign_in):
    sales = User.objects.get(user_name="sales")
    UserRight.objects.create(user_id=sales.id, menu_id=19, profcen_cd="1", delete_right="Y")
    sign_in("sales", unit="2")
    assert api.delete(ONE).status_code == 403


def test_checkright_off_on_every_row_opens_the_form(api, sign_in):
    sign_in("viewer")
    Menu.objects.filter(form_name="frmInvoice").update(check_right="N")
    assert api.post(INVOICES, {}, format="json").status_code == 201


def test_a_form_missing_from_the_menu_fails_closed(api, sign_in):
    sign_in("admin")
    for path in ("/api/sales/test-unknown/", "/api/sales/test-noform/"):
        response = api.get(path)
        assert response.status_code == 403
        assert response.json()["error"]["code"] == "menu_not_configured"


def test_naming_another_unit_is_403_before_any_right_is_read(api, sign_in):
    sign_in("sales", unit="2")
    response = api.get(INVOICES + "?profcen_cd=1")
    assert response.status_code == 403
    assert response.json()["error"]["code"] == "profit_centre_mismatch"


def test_without_a_token_401(api):
    assert api.get(INVOICES).status_code == 401
