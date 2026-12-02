from rest_framework.response import Response
from rest_framework.views import APIView

from core import scoping
from core.errors import Forbidden, ValidationFailed
from core.permissions import HasMenuCRUDPermission
from core.schema import documented
from users.rights import form_rights

from . import dashboard, menus, numbering, org, people, reports, rights_grid
from .audit import require_reason
from .exporting import file_response


class AdminView(APIView):
    permission_classes = [HasMenuCRUDPermission]
    module_code = "admin"
    form_name = ""


class DashboardView(AdminView):
    form_name = "AdminDashboard"

    def get(self, request):
        return Response(dashboard.figures())


class UserListView(AdminView):
    form_name = "UserManagement"

    def get(self, request):
        return Response(people.search_users(request.query_params.get("q", "")))

    def post(self, request):
        return Response(people.create_user(request, request.data), status=201)


class UserDetailView(AdminView):
    form_name = "UserManagement"

    def patch(self, request, user_id: int):
        return Response(people.update_user(request, user_id, request.data))


class UserDeactivateView(AdminView):
    form_name = "UserManagement"
    action_flags = {"post": "can_edit"}

    def post(self, request, user_id: int):
        return Response(people.deactivate_user(request, user_id, require_reason(request.data.get("reason"))))


class UserResetPasswordView(AdminView):
    form_name = "UserManagement"
    action_flags = {"post": "can_edit"}

    def post(self, request, user_id: int):
        return Response(people.reset_password(request, user_id, require_reason(request.data.get("reason"))))


class UserUnlockView(AdminView):
    form_name = "UserManagement"
    action_flags = {"post": "can_edit"}

    def post(self, request, user_id: int):
        people.unlock_user(request, user_id, require_reason(request.data.get("reason")))
        return Response(status=204)


class UserSessionsView(AdminView):
    form_name = "UserManagement"

    def get(self, request, user_id: int):
        return Response(people.sessions_of(user_id))

    def delete(self, request, user_id: int, session_id: str):
        people.end_session(request, user_id, session_id, require_reason(request.data.get("reason")))
        return Response(status=204)


class RoleListView(AdminView):
    form_name = "RoleManagement"

    def get(self, request):
        return Response(people.list_roles())

    def post(self, request):
        return Response(people.create_role(request, request.data), status=201)


class RoleDetailView(AdminView):
    form_name = "RoleManagement"
    action_flags = {"delete": "can_delete"}

    def patch(self, request, role_id: int):
        return Response(people.update_role(request, role_id, request.data))

    def delete(self, request, role_id: int):
        people.delete_role(request, role_id, require_reason(request.query_params.get("reason")))
        return Response(status=204)


class ProfitCentreView(AdminView):
    form_name = "ProfitCentreMaster"

    def get(self, request):
        return Response(org.list_profit_centres())

    def patch(self, request, code: str):
        return Response(org.update_profit_centre(request, code, request.data))


class FinancialYearView(AdminView):
    form_name = "FinancialYearMaster"

    def get(self, request):
        return Response(org.list_years())

    def post(self, request):
        return Response(org.add_next_year(request, require_reason(request.data.get("reason"))), status=201)

    def patch(self, request):
        return Response(
            org.set_year_in_use(
                request,
                request.data.get("from_date", ""),
                request.data.get("inuse_flag", ""),
                require_reason(request.data.get("reason")),
            )
        )


class CompanyView(AdminView):
    form_name = "CompanyMaster"

    def get(self, request):
        return Response(org.company())

    def patch(self, request):
        data = {**request.data, "reason": require_reason(request.data.get("reason"))}
        return Response(org.update_company(request, data))


class FeatureSwitchView(AdminView):
    form_name = "FeatureSwitches"

    def get(self, request):
        return Response(org.list_switches())

    def patch(self, request, flag_id: int):
        return Response(
            org.set_feature_flag(
                request, flag_id, bool(request.data.get("enabled")), require_reason(request.data.get("reason"))
            )
        )


class PolicyView(AdminView):
    form_name = "FeatureSwitches"
    action_flags = {"patch": "can_edit"}

    def patch(self, request, policy_id: int):
        return Response(
            org.set_policy(
                request, policy_id, request.data.get("value", ""), require_reason(request.data.get("reason"))
            )
        )


class UserListReportView(AdminView):
    form_name = "rptAdminUserList"

    def get(self, request):
        payload = reports.user_list(request.query_params)
        return _download(request, self.form_name, "user-list", payload)


class LoginHistoryView(AdminView):
    form_name = "rptAdminLoginHistory"

    def get(self, request):
        payload = reports.login_history(scoping.session_profcen(request), request.query_params)
        return _download(request, self.form_name, "login-history", payload)


class RightsReportView(AdminView):
    form_name = "rptAdminRights"

    def get(self, request):
        payload = reports.rights_report(scoping.session_profcen(request), request.query_params)
        return _download(request, self.form_name, "rights-report", payload)


class NumberingView(AdminView):
    form_name = "DocumentNumbering"

    def get(self, request):
        context = scoping.session_context(request)
        return Response(numbering.listing(context.profcen_cd, context.fy))

    def post(self, request):
        context = scoping.session_context(request)
        reason = require_reason(request.data.get("reason"))
        action = (request.data.get("action") or "move").strip()
        if action == "close":
            numbering.close_series(
                request,
                request.data.get("register", ""),
                request.data.get("document", ""),
                request.data.get("doc_type", ""),
                reason,
                context.profcen_cd,
                context.fy,
            )
        elif action == "copy_next_year":
            numbering.copy_next_year(request, reason, context.profcen_cd, context.fy)
        else:
            numbering.move_forward(
                request,
                request.data.get("register", ""),
                request.data.get("document", ""),
                request.data.get("doc_type", ""),
                request.data.get("last_no", ""),
                reason,
                context.profcen_cd,
                context.fy,
            )
        return Response(status=204)


class MenuView(AdminView):
    form_name = "MenuManagement"

    def get(self, request):
        return Response(menus.list_menus(request.query_params.get("module", "")))

    def post(self, request):
        return Response(menus.add_menu(request, request.data), status=201)

    def patch(self, request, menu_id: int):
        return Response(menus.edit_menu(request, menu_id, request.data))

    def delete(self, request, menu_id: int):
        menus.delete_leaf(request, menu_id, require_reason(request.query_params.get("reason")))
        return Response(status=204)


class SystemLogView(AdminView):
    form_name = "SystemLogs"

    def get(self, request):
        payload = reports.system_logs(scoping.session_profcen(request), request.query_params)
        return _download(request, self.form_name, "system-logs", payload)


class RightsGridView(AdminView):
    form_name = "RightsManagement"
    action_flags = {"post": "can_edit"}

    def get(self, request):
        return Response(
            rights_grid.grid(
                request.query_params.get("subject", "role"),
                int(request.query_params.get("role_id") or 0),
                int(request.query_params["user_id"]) if request.query_params.get("user_id") else None,
                request.query_params.get("module", ""),
                request.query_params.get("unit", ""),
                request.user,
            )
        )

    def post(self, request):
        return Response(rights_grid.save(request, request.data))


class RightsPutBackView(AdminView):
    form_name = "RightsManagement"
    action_flags = {"post": "can_edit"}

    def post(self, request):
        return Response(rights_grid.put_back(request, request.data))


class RightsUndoView(AdminView):
    form_name = "RightsManagement"
    action_flags = {"post": "can_edit"}

    def post(self, request):
        return Response(rights_grid.undo(request, request.data))


class RightsExplainView(AdminView):
    form_name = "RightsManagement"

    def get(self, request):
        return Response(
            rights_grid.explain(
                int(request.query_params.get("user_id") or 0),
                int(request.query_params.get("menu_id") or 0),
                request.query_params.get("unit") or scoping.session_profcen(request),
            )
        )


for _name, _cls in list(globals().items()):
    if isinstance(_cls, type) and issubclass(_cls, AdminView) and _cls is not AdminView and _cls.__module__ == __name__:
        documented("admin")(_cls)


def _download(request, form_name: str, title: str, payload: dict):
    fmt = (request.query_params.get("export") or "").lower()
    if not fmt:
        return Response(payload)
    flags = form_rights(request.user, scoping.session_profcen(request), "admin", form_name)
    if fmt == "xlsx" and not flags.can_excel:
        raise Forbidden("You do not have the Excel right on this report.")
    if fmt == "pdf" and not flags.can_pdf:
        raise Forbidden("You do not have the PDF right on this report.")
    if fmt not in {"xlsx", "pdf"}:
        raise ValidationFailed(details={"export": ["Choose xlsx or pdf."]})
    return file_response(fmt, title, payload["columns"], payload["rows"], payload["total"])
