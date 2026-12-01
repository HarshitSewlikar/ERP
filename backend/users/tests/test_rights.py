"""D-01 crud_for, step by step (section 4.5), and D-05 the cache epoch (6.4)."""

import pytest
from django.db import connection

from core.request_context import request_scope_var
from users import rights
from users.models import Menu, RightFlags, RoleRight, User, UserRight
from users.rights import NOTHING, SUPERUSER, Rights, combine


def role_row(view=None, add=None, edit=None, delete=None):
    return RoleRight(view_right=view, add_right=add, edit_right=edit, delete_right=delete)


def flags_row(printing=None, pdf=None, excel=None, approve=None):
    return RightFlags(print_right=printing, pdf_right=pdf, excel_right=excel, approve_right=approve)


def own_row(**flags):
    return UserRight(**{f"{name}_right": value for name, value in flags.items()})


# --- steps 3 to 6 without the database ----------------------------------------------------------------------


def test_step_3_neither_row_gives_nothing():
    assert combine(None, None, None) == NOTHING


def test_step_4_the_role_decides_when_the_user_has_no_exception():
    result = combine(role_row("Y", "Y", "N", None), None, None)
    assert (result.can_view, result.can_add, result.can_edit, result.can_delete) == (True, True, False, False)


def test_step_4_own_y_gives_and_own_n_takes_away():
    result = combine(role_row("Y", "N", "Y", "N"), None, own_row(add="Y", edit="N"))
    assert (result.can_view, result.can_add, result.can_edit, result.can_delete) == (True, True, False, False)


def test_step_4_own_null_lets_the_role_decide():
    assert combine(role_row("Y"), None, own_row(view=None)).can_view is True


@pytest.mark.parametrize("value, expected", [("y", True), (" Y ", True), ("n", False), ("X", True), ("", True)])
def test_flag_values_are_trimmed_and_anything_but_y_or_n_counts_as_unset(value, expected):
    assert combine(role_row("Y"), None, own_row(view=value)).can_view is expected


def test_role_column_must_be_exactly_y_after_trimming():
    assert combine(role_row("1"), None, None).can_view is False
    assert combine(role_row("y "), None, None).can_view is True


def test_a_users_own_row_alone_is_enough():
    result = combine(None, None, own_row(view="Y", add="Y"))
    assert result == Rights(can_view=True, can_add=True)


def test_step_5_outputs_need_view():
    result = combine(role_row("N"), flags_row("Y", "Y", "Y"), None)
    assert (result.can_print, result.can_pdf, result.can_excel) == (False, False, False)


def test_step_5_outputs_with_view_follow_own_else_role_flags():
    result = combine(role_row("Y"), flags_row("Y", "N", None), own_row(pdf="Y", excel=None))
    assert (result.can_print, result.can_pdf, result.can_excel) == (True, True, False)


def test_step_5_taking_view_away_takes_the_outputs_too():
    result = combine(role_row("Y"), flags_row("Y", "Y", "Y"), own_row(view="N"))
    assert result == NOTHING


def test_step_5_no_flags_row_means_no_outputs():
    result = combine(role_row("Y"), None, None)
    assert (result.can_print, result.can_pdf, result.can_excel) == (False, False, False)


@pytest.mark.parametrize(
    "own, role_flag, edit, expected",
    [
        ("Y", "N", "N", True),  # own first
        ("N", "Y", "Y", False),
        (None, "Y", "N", True),  # else the role's flag
        (None, "N", "Y", False),
        (None, None, "Y", True),  # else it follows Edit
        (None, None, "N", False),
    ],
)
def test_step_6_approve(own, role_flag, edit, expected):
    result = combine(role_row("Y", edit=edit), flags_row(approve=role_flag), own_row(approve=own))
    assert result.can_approve is expected


def test_step_6_approve_follows_the_effective_edit():
    assert combine(role_row("Y", edit="N"), None, own_row(edit="Y")).can_approve is True


def test_superuser_has_everything_but_approve():
    assert SUPERUSER.can_approve is False
    assert all(getattr(SUPERUSER, flag) for flag in rights.FLAGS if flag != "can_approve")


def test_or_combines_flags():
    assert (Rights(can_view=True) | Rights(can_add=True)) == Rights(can_view=True, can_add=True)


# --- crud_for on the demo data (section 5.3) -----------------------------------------------------------------


def user(name: str) -> User:
    return User.objects.select_related("role").get(user_name=name)


@pytest.mark.django_db
@pytest.mark.demo_data
class TestCrudFor:
    def test_sales_on_invoice_in_unit_2(self):
        assert rights.crud_for(user("sales"), 19, "2") == Rights(
            can_view=True, can_add=True, can_edit=True, can_print=True, can_pdf=True
        )

    def test_step_1_a_unit_that_is_not_the_users_gives_nothing(self):
        assert rights.crud_for(user("stores"), 570, "2") == NOTHING
        assert rights.rights_map(user("stores"), "2") == {}

    def test_step_1_applies_to_superusers_too(self):
        assert rights.crud_for(user("admin"), 19, "3") == NOTHING

    def test_step_2_superuser_every_menu_every_flag_but_approve(self):
        admin = user("admin")
        assert rights.crud_for(admin, 19, "1") == SUPERUSER
        assert rights.crud_for(admin, 208, "2") == SUPERUSER
        assert len(rights.rights_map(admin, "1")) == Menu.objects.count()

    def test_md_approves_purchase_orders_but_not_invoices(self):
        md = user("md")
        assert rights.crud_for(md, 208, "1").can_approve is True
        assert rights.crud_for(md, 19, "1").can_approve is False
        assert rights.crud_for(md, 19, "1").can_excel is True

    def test_viewer_only_views(self):
        assert rights.crud_for(user("viewer"), 15, "1") == Rights(can_view=True)

    def test_a_menu_without_rows_gives_nothing(self):
        assert rights.crud_for(user("sales"), 570, "1") == NOTHING

    def test_the_users_own_row_overrides_the_role(self):
        viewer = user("viewer")
        UserRight.objects.create(user_id=viewer.id, menu_id=15, profcen_cd="1", add_right="Y", view_right="N")
        assert rights.crud_for(viewer, 15, "1") == Rights(can_add=True)

    def test_an_sql_change_shows_on_the_next_call_without_a_version_bump(self):
        """6.4 acceptance: SQL alone; the fingerprint notices."""
        viewer = user("viewer")
        assert rights.crud_for(viewer, 15, "1").can_add is False
        with connection.cursor() as cursor:
            cursor.execute(
                "INSERT INTO erp_user_right (user_id, menu_id, profcen_cd, add_right, updated_by, updated_at) "
                "VALUES (%s, 15, '1', 'Y', 'test', SYSDATETIME())",
                [viewer.id],
            )
        assert rights.crud_for(viewer, 15, "1").can_add is True
        with connection.cursor() as cursor:
            cursor.execute("DELETE FROM erp_user_right WHERE user_id = %s AND menu_id = 15", [viewer.id])
        assert rights.crud_for(viewer, 15, "1").can_add is False

    def test_an_edit_to_a_role_flag_row_shows_too(self):
        sales = user("sales")
        right_id = RoleRight.objects.get(role_id=sales.role_id, menu_id=19, profcen_cd="2").id
        assert rights.crud_for(sales, 19, "2").can_excel is False
        RightFlags.objects.filter(right_id=right_id).update(excel_right="Y")
        assert rights.crud_for(sales, 19, "2").can_excel is True

    def test_view_on_the_module_root_alone_does_not_reach_the_module(self):
        viewer = user("viewer")
        RoleRight.objects.filter(role_id=viewer.role_id, menu_id=9001).update(view_right="N")
        assert rights.crud_for(viewer, 9000, "1").can_view is True
        assert rights.can_reach_module(viewer, "1", "mis") is False

    def test_form_rights_and_module_reach(self):
        assert rights.form_rights(user("stores"), "1", "MATERIALS", " Purchase Order ").can_delete is True
        assert rights.can_reach_module(user("viewer"), "1", "mis") is True
        assert rights.can_reach_module(user("stores"), "1", "sales") is False
        assert rights.can_reach_module(user("sales"), "2", "materials") is False


@pytest.mark.django_db
@pytest.mark.demo_data
class TestEpoch:
    def test_the_fingerprint_is_read_once_per_request_and_the_map_comes_from_the_cache(self, django_assert_num_queries):
        sales = user("sales")
        token = request_scope_var.set({})
        try:
            rights.rights_map(sales, "2")
            with django_assert_num_queries(0):
                rights.rights_map(sales, "2")
                rights.crud_for(sales, 19, "2")
        finally:
            request_scope_var.reset(token)

    def test_within_one_request_the_epoch_is_stable(self):
        token = request_scope_var.set({})
        try:
            first = rights.rights_epoch()
            UserRight.objects.create(user_id=user("viewer").id, menu_id=15, profcen_cd="1", add_right="Y")
            assert rights.rights_epoch() == first
        finally:
            request_scope_var.reset(token)
        assert rights.rights_epoch() != first

    def test_a_version_bump_changes_the_epoch(self):
        before = rights.rights_epoch()
        rights.bump_rights_version()
        assert rights.rights_epoch() != before

    def test_a_menu_change_shows_in_the_menu_index(self):
        assert rights.menu_index().nodes[19].check_right is True
        Menu.objects.filter(menu_id=19).update(check_right="N")
        assert rights.menu_index().nodes[19].check_right is False
