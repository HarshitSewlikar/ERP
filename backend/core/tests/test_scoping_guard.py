"""C-02 (6.3): fails if any module reads a unit or a year from the query string, the body, a header or a cookie.

Only core/scoping.py looks at those (to refuse another unit). The sign-in and switch-context views take the unit
the user chooses through their serializers; they are the only files allowed to read it from validated_data.
"""

import re
from pathlib import Path

import pytest
from django.conf import settings

SESSION_KEYS = r"(HTTP_X_)?(profcen(_cd)?|profit_cent(re|er)|financial_year|fin_year|fy|fy_start|fy_end)"
REQUEST_READ = re.compile(
    r"request\.(data|query_params|GET|POST|headers|META|COOKIES)\s*"
    r"(\.get\(|\.getlist\(|\[|\.pop\(|\.setdefault\()\s*[\"']" + SESSION_KEYS + r"[\"']",
    re.IGNORECASE,
)
VALIDATED_READ = re.compile(r"validated_data\s*(\.get\(|\[)\s*[\"'](profcen_cd|financial_year)[\"']", re.IGNORECASE)
APPS = ("core", "users", "authentication", "adminconsole", "materials", "sales", "mis", "erp_project")
ALLOWED = {Path("core/scoping.py")}
ALLOWED_VALIDATED = {Path("authentication/views.py")}


def offences(source: str) -> list[str]:
    return [m.group(0) for m in REQUEST_READ.finditer(source)]


def validated_offences(source: str) -> list[str]:
    return [m.group(0) for m in VALIDATED_READ.finditer(source)]


def _sources():
    base = Path(settings.BASE_DIR)
    for app in APPS:
        for path in sorted((base / app).rglob("*.py")):
            relative = path.relative_to(base)
            if "tests" in relative.parts or "migrations" in relative.parts:
                continue
            yield relative, path.read_text(encoding="utf-8")


def test_no_module_reads_a_unit_or_a_year_from_the_request():
    found = {
        str(relative): hits for relative, source in _sources() if relative not in ALLOWED and (hits := offences(source))
    }
    assert found == {}, "Read the unit and year with core.scoping only (house rule 2)"


def test_only_sign_in_and_switch_take_a_chosen_unit_from_validated_data():
    found = {
        str(relative): hits
        for relative, source in _sources()
        if relative not in ALLOWED_VALIDATED and (hits := validated_offences(source))
    }
    assert found == {}


def test_the_guard_scans_the_apps_it_should():
    scanned = {relative for relative, _ in _sources()}
    assert Path("core/scoping.py") in scanned
    assert Path("users/views.py") in scanned


@pytest.mark.parametrize(
    "line",
    [
        "unit = request.data.get('profcen_cd')",
        'unit = request.query_params.get("PROFCEN_CD", "1")',
        "unit = request.GET['profit_centre']",
        "unit = request.headers.get('profcen')",
        "unit = request.META.get('HTTP_X_PROFCEN_CD')",
        "year = request.data['financial_year']",
        "year = request.query_params.getlist('fy')",
        "unit = request.COOKIES.get('profcen_cd')",
    ],
)
def test_the_guard_catches_what_it_is_meant_to_catch(line):
    assert offences(line)


@pytest.mark.parametrize(
    "line",
    [
        "unit = scoping.session_profcen(request)",
        "fy = scoping.fin_year_bounds(request)",
        "item = request.data.get('item_code')",
        "unit_of_measure = request.data.get('unit')",
    ],
)
def test_the_guard_lets_the_right_way_through(line):
    assert offences(line) == []
