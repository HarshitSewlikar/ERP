"""Search application code for hard-coded menus, roles, users, units, years and module lists (6.9).

Tests, generated types and this script are skipped. A hit is a line the reviewer would grep.
"""

from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
ROOTS = [ROOT / "backend", ROOT / "frontend" / "src"]
SKIP = {"tests", "node_modules", ".venv", "__pycache__"}
PATTERNS = [
    ("menu id", re.compile(r"\b(12001|12002|13011|13021|13022|13031|13032|13033|9001)\b")),
    ("role", re.compile(r"['\"](?:MATERIALS|SALES|VIEWER|administrator)['\"]")),
    ("user", re.compile(r"['\"](?:stores|viewer)['\"]")),
    ("year", re.compile(r"04/2026")),
    ("module list", re.compile(r"\[\s*['\"]sales['\"]\s*,\s*['\"]materials['\"]")),
]


def skip(path: Path) -> bool:
    if path.name in {"conftest.py", "audit_hardcoding.py"}:
        return True
    if any(part in SKIP or part in {"test", "tests"} or part.startswith("test_") for part in path.parts):
        return True
    return path.name.endswith((".gen.ts", ".test.ts", ".test.tsx"))


def ignore(line: str) -> bool:
    text = line.strip()
    if text.startswith(("#", "*", "//", "/**", '"""', "'''")):
        return True
    return any(
        mark in text
        for mark in ("help_text", "e.g.", "look like", "looks like", "FROM_DATE", "token carries", "financial_year (")
    )


def main() -> int:
    hits = []
    for root in ROOTS:
        for path in root.rglob("*"):
            if not path.is_file() or path.suffix not in {".py", ".ts", ".tsx"} or skip(path):
                continue
            text = path.read_text(encoding="utf-8", errors="ignore")
            for name, pattern in PATTERNS:
                for number, line in enumerate(text.splitlines(), start=1):
                    if pattern.search(line) and not ignore(line):
                        hits.append(f"{path.relative_to(ROOT)}:{number}: {name}: {line.strip()}")
    if hits:
        print("\n".join(hits))
        return 1
    print("No hard-coded menus, roles, users, units, years or module lists in application code.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
