"""Admin dashboard figures (menu 101). Real counts only; each one links to the screen that explains it."""

from django.db.models import Count
from django.utils import timezone

from authentication.models import LoginEvent, LoginLockout
from core.dashboards import route_for
from core.models import FeatureFlag, FinancialYearRow, ProfitCentre
from users.models import Role, RoleRight, User, UserRight

from .models import AdminAudit

_LINKS = {
    "active_users": ("admin", "UserManagement"),
    "inactive_users": ("admin", "UserManagement"),
    "locked_users": ("admin", "UserManagement"),
    "signins_today": ("admin", "rptAdminLoginHistory"),
    "failed_today": ("admin", "rptAdminLoginHistory"),
    "users_without_rights": ("admin", "RightsManagement"),
    "units_in_use": ("admin", "ProfitCentreMaster"),
    "years_in_use": ("admin", "FinancialYearMaster"),
    "switches_on": ("admin", "FeatureSwitches"),
}


def figures() -> dict:
    now = timezone.now()
    start = timezone.localtime(now).replace(hour=0, minute=0, second=0, microsecond=0)
    today = LoginEvent.objects.filter(at__gte=start)
    with_rights = set(RoleRight.objects.values_list("role_id", flat=True))
    user_exceptions = set(UserRight.objects.values_list("user_id", flat=True))
    no_rights = (
        User.objects.filter(is_superuser=False)
        .exclude(role__is_superuser_role=True)
        .exclude(role_id__in=with_rights)
        .exclude(id__in=user_exceptions)
        .count()
    )
    raw = [
        ("active_users", "Active users", User.objects.filter(is_active=True).count()),
        ("inactive_users", "Inactive users", User.objects.filter(is_active=False).count()),
        ("locked_users", "Locked users", LoginLockout.objects.filter(locked_until__gt=now).count()),
        ("signins_today", "Sign-ins today", today.filter(event=LoginEvent.SUCCESS).count()),
        (
            "failed_today",
            "Failed sign-ins today",
            today.filter(event__in=[LoginEvent.FAILURE, LoginEvent.LOCKOUT]).count(),
        ),
        ("users_without_rights", "Users with no rights", no_rights),
        ("units_in_use", "Units in use", sum(1 for row in ProfitCentre.objects.all() if row.in_use)),
        ("years_in_use", "Years in use", sum(1 for row in FinancialYearRow.objects.all() if row.in_use)),
        ("switches_on", "Feature switches on", FeatureFlag.objects.filter(enabled=True).count()),
    ]
    return {
        "figures": [_figure(key, label, value) for key, label, value in raw],
        "roles": [
            {"role_id": row["id"], "role_name": row["role_name"], "users": row["user_count"]}
            for row in Role.objects.annotate(user_count=Count("users"))
            .order_by("role_name")
            .values("id", "role_name", "user_count")
        ],
        "recent_changes": [
            {
                "at": row.at,
                "actor_name": row.actor_name,
                "action": row.action,
                "target_label": row.target_label,
                "reason": row.reason,
            }
            for row in AdminAudit.objects.order_by("-at")[:10]
        ],
    }


def _figure(key: str, label: str, value: int) -> dict:
    module, form_name = _LINKS[key]
    return {"key": key, "label": label, "value": value, "route": route_for(module, form_name)}
