"""The hub and the sidebar (6.5): catalogue, the user's modules, and the menu tree."""

import pytest

from users.models import Menu, RoleRight

pytestmark = [pytest.mark.django_db, pytest.mark.demo_data]

CATALOGUE = "/api/users/modules/catalogue/"
MODULES = "/api/users/modules/"
TREE = "/api/users/menus/by-module/"
EPOCHS = "/api/users/epochs/"


def names(nodes) -> list[str]:
    found = []
    for node in nodes:
        found.append(node["menu_name"])
        found.extend(names(node["children"]))
    return found


def test_the_catalogue_is_public_and_ordered(api):
    response = api.get(CATALOGUE)
    assert response.status_code == 200
    data = response.json()["data"]
    by_module = {tile["module"]: tile for tile in data}
    assert by_module["sales"]["name"] == "Sales"
    assert by_module["sales"]["route"] == "/sales"
    assert by_module["materials"]["route"] == "/materials"


def test_the_public_company_endpoint_returns_the_name_only(api):
    response = api.get("/api/core/company/")
    assert response.status_code == 200
    assert response.json()["data"] == {"name": "Demo Engineering Pvt Ltd"}


def test_sales_sees_sales_and_not_materials(api, sign_in):
    sign_in("sales", unit="2")
    tiles = api.get(MODULES).json()["data"]
    modules = [tile["module"] for tile in tiles]
    assert modules.index("sales") < len(modules)
    assert "materials" not in modules
    assert [tile["menu_id"] for tile in tiles] == sorted(tile["menu_id"] for tile in tiles)


def test_a_module_disappears_when_its_last_view_right_goes(api, sign_in):
    sign_in("viewer")
    assert "mis" in [tile["module"] for tile in api.get(MODULES).json()["data"]]
    RoleRight.objects.filter(role_name="VIEWER", menu_id=9001, profcen_cd="1").update(view_right="N")
    assert "mis" not in [tile["module"] for tile in api.get(MODULES).json()["data"]]


def test_the_sales_tree_contains_invoice_under_its_group(api, sign_in):
    sign_in("sales", unit="1")
    response = api.get(TREE + "?module=sales")
    assert response.status_code == 200
    data = response.json()["data"]
    assert data["module_root_menu_id"] == 2
    assert "Invoice" in names(data["menus"])
    invoice = _find(data["menus"], "Invoice")
    assert invoice is not None
    assert invoice["permissions"]["can_view"] is True
    assert invoice["permissions"]["can_add"] is True
    assert invoice["is_report"] is False


def test_an_unknown_module_is_404(api, sign_in):
    sign_in("sales")
    response = api.get(TREE + "?module=no-such")
    assert response.status_code == 404


def test_a_new_menu_appears_for_sales_and_hides_with_is_hide(api, sign_in):
    """6.5 acceptance: a Menu_Master row plus View shows with no deploy; IsHide Y removes it."""
    sign_in("sales")
    menu_id = Menu.objects.order_by("-menu_id").values_list("menu_id", flat=True).first() + 1
    Menu.objects.create(
        menu_id=menu_id,
        menu_name="Acceptance Report",
        module="sales",
        menu_level=2,
        parent_id="10",
        is_hide="N",
        form_name="frmAcceptanceReport",
        check_right="Y",
        sr_no=99,
        is_report="1",
        route_path="/sales/acceptance-report",
    )
    RoleRight.objects.create(
        role_name="SALES", role_id=4, menu_id=menu_id, profcen_cd="1", module="sales", view_right="Y"
    )
    assert "Acceptance Report" in names(api.get(TREE + "?module=sales").json()["data"]["menus"])
    Menu.objects.filter(menu_id=menu_id).update(is_hide="Y")
    assert "Acceptance Report" not in names(api.get(TREE + "?module=sales").json()["data"]["menus"])


def test_superuser_is_offered_every_module(api, sign_in):
    sign_in("admin")
    modules = {tile["module"] for tile in api.get(MODULES).json()["data"]}
    assert {"materials", "sales", "admin", "mis"} <= modules


def test_epochs_change_when_the_rights_version_is_bumped(api, sign_in):
    from users.rights import bump_rights_version

    sign_in("sales")
    first = api.get(EPOCHS).json()["data"]["menus"]
    bump_rights_version()
    assert api.get(EPOCHS).json()["data"]["menus"] != first


def _find(nodes, name):
    for node in nodes:
        if node["menu_name"] == name:
            return node
        found = _find(node["children"], name)
        if found:
            return found
    return None
