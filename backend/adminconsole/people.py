"""Users and roles (menus 102 and 104)."""

import secrets

from django.contrib.auth.hashers import make_password
from django.db import transaction
from django.utils import timezone

from authentication.models import LoginEvent, LoginLockout
from authentication.services.events import ClientInfo
from authentication.services.events import record as record_event
from core.errors import Conflict, NotFound, ValidationFailed
from users.models import Role, RoleRight, User, UserAccount, UserProfcen, UserStatusHistory

from .audit import record


def search_users(query: str) -> list[dict]:
    """Nothing until the administrator searches (search-first)."""
    text = (query or "").strip()
    if len(text) < 1:
        return []
    rows = User.objects.select_related("role").filter(user_name__icontains=text)[:50]
    return [_user_row(user) for user in rows]


def _user_row(user: User) -> dict:
    units = list(UserProfcen.objects.filter(user_id=user.id).values_list("profcen_cd", flat=True))
    lock = LoginLockout.objects.filter(user_name=user.user_name).first()
    locked = bool(lock and lock.locked_until and lock.locked_until > timezone.now())
    return {
        "id": user.id,
        "user_name": user.user_name,
        "email": (user.email or "").strip(),
        "role_id": user.role_id,
        "role_name": user.role.role_name if user.role else (user.role_name or ""),
        "units": [code.strip() for code in units],
        "is_active": user.is_active,
        "locked": locked,
        "last_login": user.last_login,
    }


def _sync_units(user: User, units: list[str]) -> None:
    codes = [code.strip() for code in units if code and code.strip()]
    UserProfcen.objects.filter(user_id=user.id).delete()
    now = timezone.now()
    UserProfcen.objects.bulk_create([UserProfcen(user_id=user.id, profcen_cd=code, created_at=now) for code in codes])
    user.profcen_cd = ",".join(codes)
    user.save(update_fields=["profcen_cd"])


def create_user(request, data: dict) -> dict:
    name = data["user_name"].strip()
    if User.objects.filter(user_name__iexact=name).exists():
        raise ValidationFailed(details={"user_name": ["That user name is already in use."]})
    role = Role.objects.filter(pk=data["role_id"]).first()
    if role is None:
        raise ValidationFailed(details={"role_id": ["Choose a role that exists."]})
    temporary = secrets.token_urlsafe(9)
    with transaction.atomic():
        user = User.objects.create(
            user_name=name,
            email=data.get("email") or "",
            role=role,
            role_name=role.role_name,
            is_active=bool(data.get("is_active", True)),
            password=make_password(temporary),
        )
        _sync_units(user, data.get("units") or [])
        UserAccount.objects.update_or_create(
            user_id=user.id,
            defaults={"must_change_password": True, "password_changed_at": None, "updated_at": timezone.now()},
        )
        record(
            request,
            capability="admin.users.manage",
            action="create",
            target_type="user",
            target_id=user.id,
            target_label=user.user_name,
            reason=data["reason"],
            after=_user_row(user),
        )
    return {**_user_row(user), "temporary_password": temporary}


def update_user(request, user_id: int, data: dict) -> dict:
    user = User.objects.select_related("role").filter(pk=user_id).first()
    if user is None:
        raise NotFound()
    before = _user_row(user)
    role = Role.objects.filter(pk=data["role_id"]).first()
    if role is None:
        raise ValidationFailed(details={"role_id": ["Choose a role that exists."]})
    with transaction.atomic():
        user.email = data.get("email") or ""
        user.role = role
        user.role_name = role.role_name
        user.is_active = bool(data["is_active"])
        user.save(update_fields=["email", "role", "role_name", "is_active"])
        _sync_units(user, data.get("units") or [])
        record(
            request,
            capability="admin.users.manage",
            action="edit",
            target_type="user",
            target_id=user.id,
            target_label=user.user_name,
            reason=data["reason"],
            before=before,
            after=_user_row(user),
        )
    return _user_row(user)


def deactivate_user(request, user_id: int, reason: str) -> dict:
    """Deactivate. A user is never deleted (6.6)."""
    user = User.objects.filter(pk=user_id).first()
    if user is None:
        raise NotFound()
    if not user.is_active:
        return _user_row(user)
    with transaction.atomic():
        user.is_active = False
        user.save(update_fields=["is_active"])
        UserStatusHistory.objects.create(
            at=timezone.now(),
            user_id=user.id,
            user_name=user.user_name,
            status_from="active",
            status_to="inactive",
            event="deactivate",
            reason=reason,
            actor_id=request.user.id,
            actor_name=request.user.user_name,
        )
        record(
            request,
            capability="admin.users.manage",
            action="deactivate",
            target_type="user",
            target_id=user.id,
            target_label=user.user_name,
            reason=reason,
            before={"is_active": True},
            after={"is_active": False},
        )
    return _user_row(user)


def reset_password(request, user_id: int, reason: str) -> dict:
    user = User.objects.filter(pk=user_id).first()
    if user is None:
        raise NotFound()
    temporary = secrets.token_urlsafe(9)
    now = timezone.now()
    with transaction.atomic():
        user.password = make_password(temporary)
        user.save(update_fields=["password"])
        UserAccount.objects.update_or_create(
            user_id=user.id,
            defaults={"must_change_password": True, "password_changed_at": None, "updated_at": now},
        )
        record(
            request,
            capability="admin.users.manage",
            action="reset_password",
            target_type="user",
            target_id=user.id,
            target_label=user.user_name,
            reason=reason,
            after={"must_change_password": True},
        )
    return {"user_name": user.user_name, "temporary_password": temporary}


def unlock_user(request, user_id: int, reason: str) -> None:
    user = User.objects.filter(pk=user_id).first()
    if user is None:
        raise NotFound()
    LoginLockout.objects.filter(user_name=user.user_name).update(
        failures=0, locked_until=None, updated_at=timezone.now()
    )
    record(
        request,
        capability="admin.users.manage",
        action="unlock",
        target_type="user",
        target_id=user.id,
        target_label=user.user_name,
        reason=reason,
    )


def sessions_of(user_id: int) -> list[dict]:
    user = User.objects.filter(pk=user_id).first()
    if user is None:
        raise NotFound()
    ended = set(
        LoginEvent.objects.filter(user_id=user.id, event=LoginEvent.LOGOUT).values_list("session_id", flat=True)
    )
    open_rows = (
        LoginEvent.objects.filter(user_id=user.id, event=LoginEvent.SUCCESS)
        .exclude(session_id="")
        .exclude(session_id__in=ended)
        .order_by("-at")
    )
    seen = set()
    result = []
    for row in open_rows:
        if row.session_id in seen:
            continue
        seen.add(row.session_id)
        result.append(
            {
                "session_id": row.session_id,
                "at": row.at,
                "profcen_cd": row.profcen_cd,
                "financial_year": row.financial_year,
            }
        )
    return result


def end_session(request, user_id: int, session_id: str, reason: str) -> None:
    user = User.objects.filter(pk=user_id).first()
    if user is None:
        raise NotFound()
    record_event(
        LoginEvent.LOGOUT,
        ClientInfo.from_request(request),
        user_name=user.user_name,
        user_id=user.id,
        detail="ended_by_admin",
        session_id=session_id,
    )
    record(
        request,
        capability="admin.users.manage",
        action="end_session",
        target_type="session",
        target_id=session_id,
        target_label=user.user_name,
        reason=reason,
    )


def list_roles() -> list[dict]:
    return [
        {
            "id": role.id,
            "role_name": role.role_name,
            "role_desc": (role.role_desc or "").strip(),
            "is_superuser_role": role.is_superuser_role,
            "users": role.users.count(),
        }
        for role in Role.objects.order_by("role_name")
    ]


def create_role(request, data: dict) -> dict:
    if data.get("is_superuser_role") and not request.user.is_superuser_any:
        raise ValidationFailed(details={"is_superuser_role": ["Only a superuser can create a superuser role."]})
    name = data["role_name"].strip()
    if Role.objects.filter(role_name__iexact=name).exists():
        raise ValidationFailed(details={"role_name": ["That role name is already in use."]})
    role = Role.objects.create(
        role_name=name, role_desc=data.get("role_desc") or "", is_superuser_role=bool(data.get("is_superuser_role"))
    )
    record(
        request,
        capability="admin.users.manage",
        action="create",
        target_type="role",
        target_id=role.id,
        target_label=role.role_name,
        reason=data["reason"],
        after={"role_name": name},
    )
    return {"id": role.id, "role_name": role.role_name}


def update_role(request, role_id: int, data: dict) -> dict:
    """Rename, describe, and set the superuser flag. Only a superuser may change that flag (6.6)."""
    role = Role.objects.filter(pk=role_id).first()
    if role is None:
        raise NotFound()
    name = (data.get("role_name") or role.role_name).strip()
    if Role.objects.filter(role_name__iexact=name).exclude(pk=role.id).exists():
        raise ValidationFailed(details={"role_name": ["That role name is already in use."]})
    making_super = bool(data.get("is_superuser_role", role.is_superuser_role))
    if making_super != bool(role.is_superuser_role) and not request.user.is_superuser_any:
        raise ValidationFailed(details={"is_superuser_role": ["Only a superuser can change this."]})
    before = {"role_name": role.role_name, "role_desc": role.role_desc, "is_superuser_role": role.is_superuser_role}
    role.role_name = name
    role.role_desc = data.get("role_desc", role.role_desc) or ""
    role.is_superuser_role = making_super
    role.save(update_fields=["role_name", "role_desc", "is_superuser_role"])
    RoleRight.objects.filter(role_id=role.id).update(role_name=name[:30])
    User.objects.filter(role_id=role.id).update(role_name=name)
    after = {"role_name": role.role_name, "role_desc": role.role_desc, "is_superuser_role": role.is_superuser_role}
    record(
        request,
        capability="admin.users.manage",
        action="edit",
        target_type="role",
        target_id=role.id,
        target_label=role.role_name,
        reason=data["reason"],
        before=before,
        after=after,
    )
    return {"id": role.id, **after}


def delete_role(request, role_id: int, reason: str) -> None:
    role = Role.objects.filter(pk=role_id).first()
    if role is None:
        raise NotFound()
    if role.users.exists():
        raise Conflict("This role still has users. Move them first.")
    with transaction.atomic():
        right_ids = list(RoleRight.objects.filter(role_id=role.id).values_list("id", flat=True))
        from users.models import RightFlags

        RightFlags.objects.filter(right_id__in=right_ids).delete()
        RoleRight.objects.filter(role_id=role.id).delete()
        record(
            request,
            capability="admin.users.manage",
            action="delete",
            target_type="role",
            target_id=role.id,
            target_label=role.role_name,
            reason=reason,
            before={"role_name": role.role_name},
        )
        role.delete()
