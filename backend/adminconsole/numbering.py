"""Document numbers for the session unit and financial year (6.6). LAST_NO moves forward only."""

from datetime import date

from core import db
from core.errors import ValidationFailed
from core.fy import FinancialYear

from .audit import record

_TABLES = ("docsr_material", "docsr_sales", "Docsr")


def listing(unit: str, fy: FinancialYear) -> list[dict]:
    rows = []
    for table in _TABLES:
        found = db.fetch_all(
            f"SELECT DOCUMENT, DOC_TYPE, PERIOD, START_NO, LAST_NO, DOC_DATE, profcen_cd "  # noqa: S608
            f"FROM [{table}] WHERE profcen_cd = %s AND PERIOD = %s",
            [unit, fy.period],
        )
        for row in found:
            row["register"] = table
            row["DOC_DATE"] = row["DOC_DATE"].isoformat() if row.get("DOC_DATE") else ""
            rows.append(
                {
                    key.lower() if key != "register" else key: (value.strip() if isinstance(value, str) else value)
                    for key, value in row.items()
                }
            )
    return rows


def move_forward(
    request, register: str, document: str, doc_type: str, last_no: str, reason: str, unit: str, fy: FinancialYear
) -> None:
    if register not in _TABLES:
        raise ValidationFailed(details={"register": ["Unknown number register."]})
    current = db.fetch_value(
        f"SELECT LAST_NO FROM [{register}] WHERE DOCUMENT = %s AND DOC_TYPE = %s AND PERIOD = %s AND profcen_cd = %s",  # noqa: S608
        [document, doc_type, fy.period, unit],
    )
    if current is None:
        raise ValidationFailed(details={"document": ["That series was not found."]})
    if _digits(last_no) <= _digits(str(current)):
        raise ValidationFailed(details={"last_no": ["The number can only move forward."]})
    db.execute(
        f"UPDATE [{register}] SET LAST_NO = %s "  # noqa: S608
        "WHERE DOCUMENT = %s AND DOC_TYPE = %s AND PERIOD = %s AND profcen_cd = %s",
        [last_no, document, doc_type, fy.period, unit],
    )
    record(
        request,
        capability="admin.numbering.manage",
        action="edit",
        target_type="number_series",
        target_id=f"{register}:{document}",
        target_label=document,
        reason=reason,
        before={"last_no": str(current).strip()},
        after={"last_no": last_no},
    )


def copy_next_year(request, reason: str, unit: str, fy: FinancialYear) -> int:
    """Open next year's series from this year's. An existing row is left as it is."""
    next_period = f"04/{fy.start.year + 1}"
    created = 0
    for table in _TABLES:
        current = db.fetch_all(
            f"SELECT DOCUMENT, DOC_TYPE, START_NO, iso_no, revno FROM [{table}] "  # noqa: S608
            "WHERE profcen_cd = %s AND PERIOD = %s",
            [unit, fy.period],
        )
        for row in current:
            exists = db.fetch_value(
                f"SELECT COUNT(*) FROM [{table}] "  # noqa: S608
                "WHERE DOCUMENT = %s AND DOC_TYPE = %s AND PERIOD = %s AND profcen_cd = %s",
                [row["DOCUMENT"], row["DOC_TYPE"], next_period, unit],
            )
            if int(exists or 0):
                continue
            start = row["START_NO"]
            db.execute(
                f"INSERT INTO [{table}] "  # noqa: S608
                "(DOCUMENT, DOC_TYPE, PERIOD, START_NO, LAST_NO, iso_no, revno, DOC_DATE, profcen_cd) "
                "VALUES (%s, %s, %s, %s, %s, %s, %s, NULL, %s)",
                [row["DOCUMENT"], row["DOC_TYPE"], next_period, start, start, row["iso_no"], row["revno"], unit],
            )
            created += 1
    record(
        request,
        capability="admin.numbering.manage",
        action="add",
        target_type="number_series",
        target_id=next_period,
        target_label=next_period,
        reason=reason,
        before={"period": fy.period},
        after={"period": next_period, "created": created},
    )
    return created


def close_series(
    request, register: str, document: str, doc_type: str, reason: str, unit: str, fy: FinancialYear
) -> None:
    if register not in _TABLES:
        raise ValidationFailed(details={"register": ["Unknown number register."]})
    db.execute(
        f"UPDATE [{register}] SET DOC_DATE = %s "  # noqa: S608
        "WHERE DOCUMENT = %s AND DOC_TYPE = %s AND PERIOD = %s AND profcen_cd = %s",
        [date.today(), document, doc_type, fy.period, unit],
    )
    record(
        request,
        capability="admin.numbering.manage",
        action="close",
        target_type="number_series",
        target_id=f"{register}:{document}",
        target_label=document,
        reason=reason,
    )


def _digits(value: str) -> int:
    text = "".join(ch for ch in str(value) if ch.isdigit())
    return int(text or "0")
