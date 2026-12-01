"""Live acceptance checks of Milestone 2 (6.2 sessions, 6.3 scoping, 6.4 RBAC) against a running backend.

Uses the review database through the backend's own settings for the "with SQL only" steps; every SQL change is
undone in a finally block. Writes login events, so run scripts/reset-demo-db.ps1 before a review.

    backend\\.venv\\Scripts\\python.exe scripts\\acceptance-m2.py [--base-url http://127.0.0.1:8000]
"""

import argparse
import base64
import http.cookiejar
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

BACKEND = Path(__file__).resolve().parent.parent / "backend"
sys.path.insert(0, str(BACKEND))
os.chdir(BACKEND)
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "erp_project.settings")

import django  # noqa: E402

django.setup()

from django.db import connection  # noqa: E402
from rest_framework_simplejwt.tokens import AccessToken  # noqa: E402

PASSWORD = "Train@2026"  # noqa: S105 - the published password of the training users (section 5.3)
failures = 0


def check(name: str, ok: bool, detail: object = "") -> None:
    global failures
    print(("PASS  " if ok else "FAIL  ") + name + ("" if ok else f"  {detail}"))
    if not ok:
        failures += 1


class Session:
    def __init__(self, base: str):
        self.base = base
        self.jar = http.cookiejar.CookieJar()
        self.opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(self.jar))
        self.access: str | None = None

    def call(self, method: str, path: str, body: dict | None = None, headers: dict | None = None, bearer=True):
        data = json.dumps(body).encode() if body is not None else None
        request = urllib.request.Request(self.base + path, data=data, method=method)
        request.add_header("Accept", "application/json")
        if data is not None:
            request.add_header("Content-Type", "application/json")
        if bearer and self.access:
            request.add_header("Authorization", f"Bearer {self.access}")
        for key, value in (headers or {}).items():
            request.add_header(key, value)
        try:
            with self.opener.open(request) as response:
                return response.status, _json(response.read())
        except urllib.error.HTTPError as error:
            raw = error.read()
            return error.code, _json(raw)

    def cookie(self, name: str) -> str | None:
        return next((c.value for c in self.jar if c.name == name), None)

    def set_cookie(self, name: str, value: str) -> None:
        for c in list(self.jar):
            if c.name == name:
                c.value = value

    def sign_in(self, user: str, unit: str = "1", year: str = "04/2026") -> dict:
        body = {"user_name": user, "password": PASSWORD, "profcen_cd": unit, "financial_year": year}
        status, payload = self.call("POST", "/api/auth/login/finalize/", body, bearer=False)
        assert status == 200, (status, payload)
        self.access = payload["data"]["access"]
        return claims(self.access)


def _json(raw: bytes):
    if not raw:
        return None
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        return {"raw": raw[:300].decode("utf-8", "replace")}


def claims(token: str) -> dict:
    part = token.split(".")[1]
    return json.loads(base64.urlsafe_b64decode(part + "=" * (-len(part) % 4)))


def sql(statement: str, params: list) -> None:
    with connection.cursor() as cursor:
        cursor.execute(statement, params)


def main(base: str) -> int:
    print(f"Database: {connection.settings_dict['NAME']}   Server: {base}\n")

    print("6.2 Sign-in: refresh, switch, logout")
    s = Session(base)
    first = s.sign_in("sales", unit="1")
    old_refresh = s.cookie("erp_refresh")
    status, body = s.call("POST", "/api/auth/token/refresh/", bearer=False)
    check("refresh without X-CSRF-Token -> 403", status == 403 and body["error"]["code"] == "csrf_failed", body)
    status, body = s.call(
        "POST", "/api/auth/token/refresh/", headers={"X-CSRF-Token": s.cookie("erp_csrf")}, bearer=False
    )
    renewed = claims(body["data"]["access"]) if status == 200 else {}
    check(
        "refresh with it -> a new access token for the same session",
        status == 200 and renewed.get("sid") == first["sid"] and renewed.get("jti") != first["jti"],
        (status, body),
    )
    s.access = body["data"]["access"]
    current_refresh = s.cookie("erp_refresh")
    s.set_cookie("erp_refresh", old_refresh)
    status, body = s.call(
        "POST", "/api/auth/token/refresh/", headers={"X-CSRF-Token": s.cookie("erp_csrf")}, bearer=False
    )
    check("the old refresh token is blacklisted (reuse -> 401)", status == 401, (status, body))
    s.set_cookie("erp_refresh", current_refresh)

    status, body = s.call("POST", "/api/auth/switch-context/", {"profcen_cd": "2", "financial_year": "04/2025"})
    switched = claims(body["data"]["access"]) if status == 200 else {}
    check(
        "switch to unit 2 / FY 2025-26 without signing in again (same sid)",
        status == 200
        and switched.get("profcen_cd") == "2"
        and switched.get("financial_year") == "04/2025-03/2026"
        and switched.get("sid") == first["sid"],
        (status, body),
    )
    s.access = body["data"]["access"]
    status, body = s.call("GET", "/api/users/me/")
    session = body["data"]["session"] if status == 200 else {}
    check(
        "/api/users/me/ follows the switch (unit 2, 2025-26)",
        session.get("profcen_cd") == "2" and session.get("fy_label") == "2025-26",
        (status, body),
    )
    status, body = s.call("POST", "/api/auth/switch-context/", {"profcen_cd": "2", "financial_year": "04/2026"})
    s.access = body["data"]["access"] if status == 200 else s.access

    stores = Session(base)
    stores.sign_in("stores")
    status, body = stores.call("POST", "/api/auth/switch-context/", {"profcen_cd": "2", "financial_year": "04/2026"})
    check("stores cannot switch to unit 2 (403)", status == 403 and body["error"]["code"] == "profit_centre_denied")

    before_logout = s.access
    status, _ = s.call("POST", "/api/auth/logout/")
    check("logout -> 204", status == 204)
    s.access = before_logout
    status, body = s.call("GET", "/api/users/me/")
    check("the old access token is refused at once (401)", status == 401, (status, body))

    print("\n6.3 Session scoping")
    s = Session(base)
    s.sign_in("sales", unit="2")
    status, body = s.call("GET", "/api/users/me/?profcen_cd=1")
    check("a request naming another unit -> 403", status == 403 and body["error"]["code"] == "profit_centre_mismatch")
    status, body = s.call("GET", "/api/users/me/", headers={"X-Profcen-Cd": "1"})
    check("... also in a header -> 403", status == 403)
    status, body = s.call("POST", "/api/users/me/change-password/", {"profcen_cd": "1"})
    check("... also in a body -> 403", status == 403)
    status, _ = s.call("GET", "/api/users/me/?profcen_cd=2")
    check("naming the session's own unit is harmless", status == 200)
    for claim in ("profcen_cd", "financial_year"):
        token = AccessToken(s.access)
        del token[claim]
        probe = Session(base)
        probe.access = str(token)
        status, body = probe.call("GET", "/api/users/me/")
        check(
            f"a token without {claim} -> 400 with the fixed text",
            status == 400
            and body["error"]["message"] == "Your session has no profit centre / financial year. Please sign in again.",
            (status, body),
        )

    print("\n6.4 RBAC")
    viewer = Session(base)
    viewer.sign_in("viewer")
    viewer_id = claims(viewer.access)["user_id"]
    status, body = viewer.call("GET", "/api/users/me/rights/")
    check(
        "viewer: View only on Customer Master (15) in unit 1",
        status == 200 and body["data"]["menus"].get("15", {}).get("can_add") is False,
        body,
    )
    try:
        sql(
            "INSERT INTO erp_user_right (user_id, menu_id, profcen_cd, add_right, updated_by, updated_at) "
            "VALUES (%s, 15, '1', 'Y', 'acceptance-m2', SYSDATETIME())",
            [viewer_id],
        )
        status, body = viewer.call("GET", "/api/users/me/rights/")
        check(
            "SQL: erp_user_right add_right='Y' on 15 -> /me/rights/ shows Add on the next request",
            body["data"]["menus"]["15"]["can_add"] is True and body["data"]["forms"]["FRMCUSTMST"]["can_add"] is True,
            body["data"]["menus"].get("15"),
        )
    finally:
        sql("DELETE FROM erp_user_right WHERE user_id = %s AND updated_by = 'acceptance-m2'", [viewer_id])
    status, body = viewer.call("GET", "/api/users/me/rights/")
    check("delete the row -> Add is gone on the next request", body["data"]["menus"]["15"]["can_add"] is False)

    status, body = viewer.call("GET", "/api/mis/")
    check("viewer reaches MIS (no endpoint yet -> 404, not 403)", status == 404, (status, body))
    try:
        sql(
            "UPDATE right_master_web SET view_right = 'N' WHERE role_name = 'VIEWER' AND menu_id = 9001 "
            "AND profcen_cd = '1'",
            [],
        )
        status, body = viewer.call("GET", "/api/mis/")
        check(
            "SQL: remove VIEWER's View on 9001 -> /api/mis/ answers 403 module_denied",
            status == 403 and body["error"]["code"] == "module_denied",
            (status, body),
        )
    finally:
        sql(
            "UPDATE right_master_web SET view_right = 'Y' WHERE role_name = 'VIEWER' AND menu_id = 9001 "
            "AND profcen_cd = '1'",
            [],
        )
    status, _ = viewer.call("GET", "/api/mis/")
    check("put back -> MIS reachable again", status == 404)

    status, body = stores.call("GET", "/api/sales/anything/")
    check("stores -> /api/sales/ 403 module_denied", status == 403 and body["error"]["code"] == "module_denied")
    sales = Session(base)
    sales.sign_in("sales")
    status, body = sales.call("GET", "/api/materials/anything/")
    check("sales -> /api/materials/ 403 module_denied", status == 403 and body["error"]["code"] == "module_denied")
    admin = Session(base)
    admin.sign_in("admin")
    status, body = admin.call("GET", "/api/users/me/rights/")
    menus = body["data"]["menus"]
    check(
        "admin (superuser): every menu, every flag but Approve",
        body["data"]["superuser"] is True
        and all(f["can_view"] and not f["can_approve"] for f in menus.values())
        and len(menus) > 1000,
        len(menus),
    )
    md = Session(base)
    md.sign_in("md")
    status, body = md.call("GET", "/api/users/me/rights/")
    check("md approves Purchase Orders (208)", body["data"]["menus"]["208"]["can_approve"] is True)

    for client in (stores, sales, admin, md, viewer, s):
        client.call("POST", "/api/auth/logout/")

    print()
    print(f"{failures} check(s) failed." if failures else "All Milestone 2 acceptance checks passed.")
    return 1 if failures else 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--base-url", default="http://127.0.0.1:8000")
    sys.exit(main(parser.parse_args().base_url))
