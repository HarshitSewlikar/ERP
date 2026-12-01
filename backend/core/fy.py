"""The financial year, computed in one place (6.2 rule 4).

A year is stored as FROM_DATE '04/2026' and TO_DATE '03/2027'. Its range is 1 April of FROM_DATE's year to
31 March of TO_DATE's year. The token carries it as "04/2026-03/2027".
"""

import re
from dataclasses import dataclass
from datetime import date, timedelta

_PART = re.compile(r"^(0[1-9]|1[0-2])/(\d{4})$")


class InvalidFinancialYear(ValueError):
    pass


@dataclass(frozen=True)
class FinancialYear:
    from_date: str
    to_date: str

    @property
    def start(self) -> date:
        return date(int(self.from_date[3:]), 4, 1)

    @property
    def end(self) -> date:
        return date(int(self.to_date[3:]), 3, 31)

    @property
    def next_day(self) -> date:
        """Periods are filtered col >= start AND col < next_day (house rule 8)."""
        return self.end + timedelta(days=1)

    @property
    def claim(self) -> str:
        return f"{self.from_date}-{self.to_date}"

    @property
    def label(self) -> str:
        """'2026-27', as MIS shows it."""
        return f"{self.start.year}-{str(self.end.year)[2:]}"

    @property
    def period(self) -> str:
        """The PERIOD value of stock and number registers: the FROM_DATE."""
        return self.from_date

    def contains(self, day: date) -> bool:
        return self.start <= day <= self.end


def _part(value: str, field: str) -> tuple[int, int]:
    match = _PART.match((value or "").strip())
    if not match:
        raise InvalidFinancialYear(f"{field} must look like 04/2026.")
    return int(match.group(1)), int(match.group(2))


def make_financial_year(from_date: str, to_date: str) -> FinancialYear:
    from_month, from_year = _part(from_date, "FROM_DATE")
    to_month, to_year = _part(to_date, "TO_DATE")
    if from_month != 4 or to_month != 3 or to_year != from_year + 1:
        raise InvalidFinancialYear("A financial year runs from 04/YYYY to 03/YYYY+1.")
    return FinancialYear(from_date.strip(), to_date.strip())


def parse_claim(claim: str) -> FinancialYear:
    """'04/2026-03/2027' -> FinancialYear."""
    parts = (claim or "").split("-")
    if len(parts) != 2:
        raise InvalidFinancialYear("A financial year looks like 04/2026-03/2027.")
    return make_financial_year(parts[0], parts[1])


def year_for_from_date(from_date: str) -> FinancialYear:
    """'04/2026' -> the year 04/2026-03/2027."""
    _, year = _part(from_date, "FROM_DATE")
    return make_financial_year(from_date, f"03/{year + 1}")
