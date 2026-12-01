from datetime import date

import pytest

from core.fy import InvalidFinancialYear, make_financial_year, parse_claim, year_for_from_date


def test_range_runs_from_1_april_to_31_march():
    fy = make_financial_year("04/2026", "03/2027")
    assert fy.start == date(2026, 4, 1)
    assert fy.end == date(2027, 3, 31)
    assert fy.next_day == date(2027, 4, 1)


def test_claim_label_and_period():
    fy = make_financial_year("04/2025", "03/2026")
    assert fy.claim == "04/2025-03/2026"
    assert fy.label == "2025-26"
    assert fy.period == "04/2025"


def test_parse_claim_round_trips():
    assert parse_claim("04/2026-03/2027") == make_financial_year("04/2026", "03/2027")


def test_year_for_from_date():
    assert year_for_from_date("04/2026").to_date == "03/2027"


def test_contains_both_ends_and_not_beyond():
    fy = make_financial_year("04/2026", "03/2027")
    assert fy.contains(date(2026, 4, 1))
    assert fy.contains(date(2027, 3, 31))
    assert not fy.contains(date(2026, 3, 31))
    assert not fy.contains(date(2027, 4, 1))


def test_century_boundary():
    fy = make_financial_year("04/2099", "03/2100")
    assert fy.label == "2099-00"
    assert fy.end == date(2100, 3, 31)


@pytest.mark.parametrize(
    ("from_date", "to_date"),
    [
        ("05/2026", "03/2027"),  # does not start in April
        ("04/2026", "04/2027"),  # does not end in March
        ("04/2026", "03/2028"),  # two years long
        ("04/2026", "03/2026"),  # ends before it starts
        ("4/2026", "03/2027"),  # malformed
        ("", "03/2027"),
        ("13/2026", "03/2027"),
    ],
)
def test_rejects_anything_but_april_to_march(from_date, to_date):
    with pytest.raises(InvalidFinancialYear):
        make_financial_year(from_date, to_date)


@pytest.mark.parametrize("claim", ["", "04/2026", "04/2026-03/2027-x", "2026-27"])
def test_rejects_malformed_claims(claim):
    with pytest.raises(InvalidFinancialYear):
        parse_claim(claim)
