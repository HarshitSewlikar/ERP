"""What a user may choose at sign-in (6.2 rule 2): their units that are in use, and the years in use."""

import logging

from core.fy import FinancialYear, InvalidFinancialYear, make_financial_year
from core.models import FinancialYearRow, ProfitCentre
from users.models import User, UserProfcen

log = logging.getLogger(__name__)


def user_unit_codes(user: User) -> set[str]:
    """The units in user_profcen for this user, whether or not they are in use."""
    codes = UserProfcen.objects.filter(user_id=user.id).values_list("profcen_cd", flat=True)
    return {code.strip() for code in codes if code and code.strip()}


def eligible_profit_centres(user: User) -> list[ProfitCentre]:
    """user_profcen ∩ profcen.INUSE_FLAG = 'Y', in the units' own order."""
    codes = user_unit_codes(user)
    if not codes:
        return []
    units = [pc for pc in ProfitCentre.objects.filter(profcen_cd__in=codes) if pc.in_use]
    return sorted(units, key=lambda pc: (pc.srno is None, pc.srno or 0, pc.profcen_cd))


def financial_years_in_use() -> list[FinancialYear]:
    """Finance_year rows with inuse_flag = 'Y', newest first."""
    years = []
    for row in FinancialYearRow.objects.all():
        if not row.in_use:
            continue
        try:
            years.append(make_financial_year(row.from_date or "", row.to_date or ""))
        except InvalidFinancialYear:
            log.warning("Finance_year row %r-%r is malformed and is not offered", row.from_date, row.to_date)
    return sorted(years, key=lambda fy: fy.start, reverse=True)


def find_year_in_use(from_date: str) -> FinancialYear | None:
    wanted = (from_date or "").strip()
    return next((fy for fy in financial_years_in_use() if fy.from_date == wanted), None)
