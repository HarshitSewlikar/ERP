from django.urls import path

from . import views

urlpatterns = [
    path("dashboard/", views.DashboardView.as_view(), name="admin-dashboard"),
    path("users/", views.UserListView.as_view(), name="admin-users"),
    path("users/<int:user_id>/", views.UserDetailView.as_view(), name="admin-user"),
    path("users/<int:user_id>/deactivate/", views.UserDeactivateView.as_view(), name="admin-user-deactivate"),
    path("users/<int:user_id>/reset-password/", views.UserResetPasswordView.as_view(), name="admin-user-reset"),
    path("users/<int:user_id>/unlock/", views.UserUnlockView.as_view(), name="admin-user-unlock"),
    path("users/<int:user_id>/sessions/", views.UserSessionsView.as_view(), name="admin-user-sessions"),
    path("users/<int:user_id>/sessions/<str:session_id>/", views.UserSessionsView.as_view(), name="admin-user-session"),
    path("roles/", views.RoleListView.as_view(), name="admin-roles"),
    path("roles/<int:role_id>/", views.RoleDetailView.as_view(), name="admin-role"),
    path("profit-centres/", views.ProfitCentreView.as_view(), name="admin-centres"),
    path("profit-centres/<str:code>/", views.ProfitCentreView.as_view(), name="admin-centre"),
    path("financial-years/", views.FinancialYearView.as_view(), name="admin-years"),
    path("company/", views.CompanyView.as_view(), name="admin-company"),
    path("feature-switches/", views.FeatureSwitchView.as_view(), name="admin-switches"),
    path("feature-switches/policies/<int:policy_id>/", views.PolicyView.as_view(), name="admin-policy"),
    path("feature-switches/<int:flag_id>/", views.FeatureSwitchView.as_view(), name="admin-switch"),
    path("rights/grid/", views.RightsGridView.as_view(), name="admin-rights-grid"),
    path("rights/put-back/", views.RightsPutBackView.as_view(), name="admin-rights-put-back"),
    path("rights/undo/", views.RightsUndoView.as_view(), name="admin-rights-undo"),
    path("rights/explain/", views.RightsExplainView.as_view(), name="admin-rights-explain"),
    path("reports/users/", views.UserListReportView.as_view(), name="admin-report-users"),
    path("reports/login-history/", views.LoginHistoryView.as_view(), name="admin-report-logins"),
    path("reports/rights/", views.RightsReportView.as_view(), name="admin-report-rights"),
    path("system-logs/", views.SystemLogView.as_view(), name="admin-logs"),
    path("numbering/", views.NumberingView.as_view(), name="admin-numbering"),
    path("menus/", views.MenuView.as_view(), name="admin-menus"),
    path("menus/<int:menu_id>/", views.MenuView.as_view(), name="admin-menu"),
]
