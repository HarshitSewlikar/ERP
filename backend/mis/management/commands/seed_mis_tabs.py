"""Seed the four MIS extension tabs into genuinely empty legacy tables (manual, dry-run first).

Writes are insert-only: a table that already holds any row is skipped whole, so the command is idempotent and
never overwrites or deletes. Nothing here is called by the app; an operator runs it by hand. The real training
database is only written with an explicit --commit and acknowledgement after the server and database identity
reported by SQL Server match the expected values.
"""

from datetime import date

from django.core.management.base import BaseCommand, CommandError
from django.db import connection, transaction

from core import db
from core.dashboards import as_of
from core.fy import InvalidFinancialYear, parse_claim
from core.models import ModuleInfo

_TARGET_TABLES = (
    "CO_Report",
    "Budget_header",
    "Budget_detail",
    "budget_master",
    "Budget_Account",
    "att_detail",
    "mis_profcen",
)


class Command(BaseCommand):
    help = "Seed the Reports, Budget, Budget(Acc) and Payroll MIS tabs. Dry-run unless --commit is given."

    def add_arguments(self, parser):
        parser.add_argument("--unit", help="Profit centre to seed (for example 1).")
        parser.add_argument("--fy", help="Financial year as 04/2026-03/2027.")
        parser.add_argument("--dry-run", action="store_true", help="Plan and roll back (the default).")
        parser.add_argument("--commit", action="store_true", help="Write to the training database.")
        parser.add_argument("--expect-server", default="", help="Expected SERVERPROPERTY('ServerName').")
        parser.add_argument("--expect-database", default="", help="Expected DB_NAME().")
        parser.add_argument(
            "--acknowledge-training-db",
            action="store_true",
            help="Required with --commit: confirms this is the training database.",
        )
        parser.add_argument(
            "--enable-payroll-tab",
            action="store_true",
            help="Opt in to setting Module_Info PayRoll AFlag = Y. Off by default; never automatic.",
        )

    def handle(self, *args, **options):
        unit = (options.get("unit") or "").strip()
        claim = (options.get("fy") or "").strip()
        if not unit:
            raise CommandError("--unit is required.")
        if not claim:
            raise CommandError("--fy is required (for example 04/2026-03/2027).")
        try:
            fy = parse_claim(claim)
        except InvalidFinancialYear as error:
            raise CommandError(str(error)) from error

        dry_run = not options.get("commit")
        server = _value("SELECT CONVERT(nvarchar(256), SERVERPROPERTY('ServerName'))")
        database = _value("SELECT DB_NAME()")
        django_database = str(connection.settings_dict.get("NAME") or "")

        self.stdout.write("MIS seed (%s)" % ("dry run" if dry_run else "COMMIT"))
        self.stdout.write(f"  server instance  : {server}")
        self.stdout.write(f"  database (SQL)   : {database}")
        self.stdout.write(f"  database (Django): {django_database}")
        self.stdout.write(f"  unit             : {unit}")
        self.stdout.write(f"  financial year   : {fy.claim}  (as of {as_of(fy).strftime('%d/%m/%Y')})")

        if not dry_run:
            self._check_identity(server, database, django_database, options)

        report: list[tuple[str, int, str]] = []
        flag_report = "unchanged"
        try:
            with transaction.atomic():
                self._seed(unit, fy, report)
                if options.get("enable_payroll_tab"):
                    flag_report = self._enable_payroll()
                if dry_run:
                    transaction.set_rollback(True)
        except CommandError:
            raise
        except Exception as error:
            raise CommandError(f"Seeding failed and was rolled back: {error}") from error

        for table, inserted, status in report:
            self.stdout.write(f"  {table:<16} inserted {inserted:<4} {status}")
        self.stdout.write(f"  PayRoll flag     : {flag_report}")
        if dry_run:
            self.stdout.write("Dry run: every insert above was rolled back. Re-run with --commit to keep it.")
        else:
            self.stdout.write("Committed to the training database.")
        return "\n".join(f"{table}: {inserted}" for table, inserted, _ in report)

    def _check_identity(self, server: str, database: str, django_database: str, options) -> None:
        expected_server = (options.get("expect_server") or "").strip()
        expected_database = (options.get("expect_database") or "").strip()
        if not expected_server or not expected_database:
            raise CommandError("--commit requires --expect-server and --expect-database.")
        if not options.get("acknowledge_training_db"):
            raise CommandError("--commit requires --acknowledge-training-db.")
        if not _same(server, expected_server):
            raise CommandError(
                f"Server identity mismatch: SQL Server reports {server!r}, expected {expected_server!r}."
            )
        if not _same(database, expected_database):
            raise CommandError(f"Database mismatch: DB_NAME() is {database!r}, expected {expected_database!r}.")
        if not _same(django_database, expected_database):
            raise CommandError(
                f"Django database mismatch: settings NAME is {django_database!r}, expected {expected_database!r}."
            )

    def _seed(self, unit: str, fy, report: list[tuple[str, int, str]]) -> None:
        reference = _reference(unit, fy)
        self._seed_mis_profcen(unit, report)
        self._seed_budget_master(reference, report)
        self._seed_budget_account(reference, report)
        self._seed_budget_detail(unit, fy, reference, report)
        self._seed_budget_header(fy, reference, report)
        self._seed_co_report(unit, fy, reference, report)
        self._seed_attendance(unit, fy, report)

    def _seed_mis_profcen(self, unit: str, report: list[tuple[str, int, str]]) -> None:
        if _count("mis_profcen"):
            report.append(("mis_profcen", 0, _skipped("mis_profcen")))
            return
        db.execute("INSERT INTO mis_profcen (profcen_cd, [desc]) VALUES (%s, %s)", [unit, "Training unit"])
        report.append(("mis_profcen", 1, "seeded"))

    def _seed_budget_master(self, reference: dict, report: list[tuple[str, int, str]]) -> None:
        if _count("budget_master"):
            report.append(("budget_master", 0, _skipped("budget_master")))
            return
        inserted = 0
        for code, description in (("B1", "Training budget one"), ("B2", "Training budget two")):
            inserted += db.execute(
                "INSERT INTO budget_master (budget_code, budget_desc, [index]) VALUES (%s, %s, %s)",
                [code, description, code],
            )
        reference["budget_codes"] = ["B1", "B2"]
        report.append(("budget_master", inserted, "seeded"))

    def _seed_budget_account(self, reference: dict, report: list[tuple[str, int, str]]) -> None:
        if _count("Budget_Account"):
            reference["pairs"] = _existing_pairs()
            report.append(("Budget_Account", 0, _skipped("Budget_Account")))
            return
        accounts = reference["accounts"]
        codes = reference["budget_codes"][: len(accounts)]
        pairs = list(zip(codes, accounts, strict=False))
        inserted = 0
        for budget_code, acc_code in pairs:
            inserted += db.execute(
                "INSERT INTO Budget_Account (Budget_Code, Acc_Code) VALUES (%s, %s)",
                [budget_code, acc_code],
            )
        reference["pairs"] = pairs
        report.append(("Budget_Account", inserted, "seeded"))

    def _seed_budget_detail(self, unit: str, fy, reference: dict, report: list[tuple[str, int, str]]) -> None:
        inserted = 0
        if not _count("Budget_detail"):
            for period in reference["months_mm_yyyy"]:
                for index, (_, acc_code) in enumerate(reference["pairs"]):
                    inserted += db.execute(
                        "INSERT INTO Budget_detail "
                        "(period, budget_flag, item_code, acc_code, dept_code, "
                        "qty_budget, qty_used, amt_used, amt_budget) "
                        "VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)",
                        [
                            period,
                            "B",
                            reference["items"][index % len(reference["items"])],
                            acc_code,
                            reference["departments"][index % len(reference["departments"])],
                            100.0,
                            40.0,
                            4000.0,
                            10000.0,
                        ],
                    )
            report.append(("Budget_detail", inserted, "seeded"))
        else:
            report.append(("Budget_detail", 0, _skipped("Budget_detail")))

    def _seed_budget_header(self, fy, reference: dict, report: list[tuple[str, int, str]]) -> None:
        inserted = 0
        if not _count("Budget_header"):
            for period in reference["months_mm_yyyy"]:
                for index, (_, acc_code) in enumerate(reference["pairs"]):
                    inserted += db.execute(
                        "INSERT INTO Budget_header "
                        "(period, budget_flag, item_code, acc_code, qty, amount, available, purchase, purchased) "
                        "VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)",
                        [
                            period,
                            "B",
                            reference["items"][index % len(reference["items"])],
                            acc_code,
                            100.0,
                            10000.0,
                            6000.0,
                            10000.0,
                            4000.0,
                        ],
                    )
            report.append(("Budget_header", inserted, "seeded"))
        else:
            report.append(("Budget_header", 0, _skipped("Budget_header")))

    def _seed_co_report(self, unit: str, fy, reference: dict, report: list[tuple[str, int, str]]) -> None:
        inserted = 0
        if not _count("CO_Report"):
            for month_index, period in enumerate(reference["months_mmyyyy"]):
                for index, item in enumerate(reference["items"]):
                    customer = reference["customers"][index % len(reference["customers"])]
                    qty = 10.0
                    rate = 100.0
                    disp_qty = 4.0
                    inserted += db.execute(
                        "INSERT INTO CO_Report "
                        "(Period, Item_Code, Item_Desc, Qty, Rate, Tax_Per, PROFCEN_CD, Plan_Value, Tax_Amt, "
                        "CUST_CODE, Cust_name, Div_Name, Sr_No, CO_Name, Cust_Group, Disp_Qty, Disp_Rate, "
                        "Disp_Val, Disp_Tax, Plan_SrNo) "
                        "VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)",
                        [
                            period,
                            item,
                            reference["item_names"].get(item, "Training item"),
                            qty,
                            rate,
                            0.0,
                            unit,
                            qty * rate,
                            0.0,
                            customer,
                            reference["customer_names"].get(customer, "Training customer"),
                            "DEMO",
                            index,
                            "Training CO",
                            "Demo",
                            disp_qty,
                            rate,
                            disp_qty * rate,
                            0.0,
                            month_index,
                        ],
                    )
            report.append(("CO_Report", inserted, "seeded"))
        else:
            report.append(("CO_Report", 0, _skipped("CO_Report")))

    def _seed_attendance(self, unit: str, fy, report: list[tuple[str, int, str]]) -> None:
        inserted = 0
        if not _count("att_detail"):
            employees = ("TRN0001", "TRN0002", "TRN0003")
            for period in reference_months(fy):
                day = date(int(period[3:]), int(period[:2]), 15)
                for index, emp in enumerate(employees):
                    inserted += db.execute(
                        "INSERT INTO att_detail "
                        "(p_Date, emp_no, presenty, OT1, OT2, profcen_cd, ot1_cost, ot2_cost, cost, sheetno, "
                        "subtraction, TransFromLeave) "
                        "VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)",
                        [day, emp, "P", 0.0, 0.0, unit, 0.0, 0.0, 1000.0 * (index + 1), index + 1, 0.0, "N"],
                    )
            report.append(("att_detail", inserted, "seeded"))
        else:
            report.append(("att_detail", 0, _skipped("att_detail")))

    def _enable_payroll(self) -> str:
        updated = ModuleInfo.objects.filter(module_name__iexact="PayRoll").update(aflag="Y")
        if updated:
            return f"set to Y ({updated} row updated)"
        ModuleInfo.objects.create(module_name="PayRoll", aflag="Y")
        return "set to Y (row created)"


def _reference(unit: str, fy) -> dict:
    items = db.fetch_all("SELECT TOP 5 ITEM_CODE AS code, ISNULL([DESC], '') AS name FROM Item ORDER BY ITEM_CODE")
    if not items:
        items = [{"code": "TRNITEM1", "name": "Training item"}]
    customers = db.fetch_all(
        "SELECT TOP 3 Cust_code AS code, ISNULL(Cust_name, '') AS name FROM Cust_mst ORDER BY Cust_code"
    )
    if not customers:
        customers = [{"code": "TRN1", "name": "Training customer"}]
    accounts = [
        str(row["code"]).strip()
        for row in db.fetch_all(
            "SELECT TOP 5 acc_code AS code FROM gl_master WHERE profcen_cd = %s GROUP BY acc_code ORDER BY acc_code",
            [unit],
        )
    ]
    if not accounts:
        accounts = ["TRN001"]
    departments = [str(row["code"]).strip() for row in db.fetch_all("SELECT TOP 3 DEPT_CODE AS code FROM DEPT")]
    if not departments:
        departments = ["T01"]
    if not _count("budget_master"):
        budget_codes = ["B1", "B2"]
    else:
        budget_codes = [
            str(row["budget_code"]).strip()
            for row in db.fetch_all(
                "SELECT TOP 2 budget_code FROM budget_master WHERE budget_code IS NOT NULL ORDER BY budget_code"
            )
        ] or ["B1"]
    months_mm_yyyy = reference_months(fy, limit=3)
    return {
        "items": [str(row["code"]).strip() for row in items],
        "item_names": {str(row["code"]).strip(): str(row["name"]).strip() for row in items},
        "customers": [str(row["code"]).strip() for row in customers],
        "customer_names": {str(row["code"]).strip(): str(row["name"]).strip() for row in customers},
        "accounts": accounts,
        "departments": departments,
        "budget_codes": budget_codes,
        "months_mm_yyyy": months_mm_yyyy,
        "months_mmyyyy": [month[:2] + month[3:] for month in months_mm_yyyy],
        "pairs": [],
    }


def _existing_pairs() -> list[tuple[str, str]]:
    rows = db.fetch_all(
        "SELECT DISTINCT Budget_Code AS budget_code, Acc_Code AS acc_code FROM Budget_Account "
        "WHERE Budget_Code IS NOT NULL AND Acc_Code IS NOT NULL ORDER BY Budget_Code, Acc_Code"
    )
    return [(str(row["budget_code"]).strip(), str(row["acc_code"]).strip()) for row in rows]


def reference_months(fy, limit: int | None = None) -> list[str]:
    today = as_of(fy)
    months: list[str] = []
    year, month = fy.start.year, fy.start.month
    while (year, month) <= (today.year, today.month):
        months.append(f"{month:02d}/{year}")
        if month == 12:
            year, month = year + 1, 1
        else:
            month += 1
    return months[:limit] if limit else months


def _count(table: str) -> int:
    if table not in _TARGET_TABLES:
        raise CommandError(f"Unknown target table {table!r}.")
    return int(db.fetch_value(f"SELECT COUNT(*) FROM [{table}]") or 0)  # noqa: S608 - table is allow-listed


def _skipped(table: str) -> str:
    return f"skipped, {_count(table)} existing"


def _value(sql: str) -> str:
    return str(db.fetch_value(sql) or "")


def _same(left: str, right: str) -> bool:
    return (left or "").strip().casefold() == (right or "").strip().casefold()
