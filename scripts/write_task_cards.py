"""Write one docs/tasks card per roadmap task through Milestone 5."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "docs" / "tasks"

CARDS = {
    "P0-01": ("Restore the database", "5.1, 5.2", "The backup is restored and trainee_app can read menus but cannot create a table."),
    "P0-02": ("Toolchain", "4.2", "Python 3.12 virtualenv, Node, and pre-commit are installed."),
    "P0-03": ("Schema dictionary", "5.7, Appendix C", "docs/schema has a note per Priority 1 table."),
    "P0-04": ("Discovery report", "5.3 to 5.5", "docs/discovery.md records the demo facts the code relies on."),
    "P0-05": ("Decision gate", "Decisions 1 to 4", "DECISIONS.md records the cache, test database, and dashboard-key choices."),
    "P0-06": ("Reset script", "5.2", "scripts/reset-demo-db.ps1 re-restores the backup."),
    "A-01": ("Repository", "6.1", "backend/, frontend/, README, DECISIONS.md and docs/CONVENTIONS.md exist."),
    "A-02": ("Backend skeleton", "4.3, 6.1", "erp_project and the seven apps; settings come from the environment."),
    "A-03": ("API contract", "4.3, 4.10", "Success and error envelopes, paging at 50, ERPViewSet, If-Match helper."),
    "A-04": ("Health", "Appendix B", "GET /api/health/ checks the database."),
    "A-05": ("Backend tooling", "6.1", "ruff, pytest on erp_training_demo_test, and a validated OpenAPI file."),
    "A-06": ("Frontend skeleton", "4.8, 6.1", "Vite, React, TypeScript, Tailwind, ESLint, Prettier, Vitest, api:types."),
    "A-07": ("Models", "5.7", "Every model is managed = False. Migrations cannot create a table."),
    "B-01": ("Financial year and eligibility", "6.2 rules 2 and 4", "core/fy.py turns 04/YYYY into the April-March range."),
    "B-02": ("login/init", "4.4, 6.2", "Wrong password and unknown user look the same; inactive is 403; locked is 423."),
    "B-03": ("login/finalize", "4.4, 6.2", "Access token claims, erp_refresh and erp_csrf cookies, a login event for every outcome."),
    "B-04": ("Login screen", "4.8, 6.2 rule 7", "Two steps, role read-only, last unit and year remembered, token only in memory."),
    "B-05": ("Token refresh", "4.4", "Cookie plus X-CSRF-Token, rotation, 403 without the header."),
    "B-06": ("Logout", "4.4", "Refresh blacklisted, session revoked, a revoked access token is refused."),
    "B-07": ("Switch context", "4.4", "GET lists units and years; POST keeps the session id and writes a login event."),
    "B-08": ("Lockout", "6.2 rule 6", "Threshold from policy with the stated defaults; a success clears it."),
    "B-09": ("Password change", "6.2 rule 8", "Forced change at finalize and POST /api/users/me/change-password/."),
    "B-10": ("Me", "6.4", "GET /api/users/me/ returns identity, flags, company and capabilities."),
    "B-11": ("Frontend session", "4.8", "Refresh before expiry and once on 401; the client strips unit and year."),
    "C-01": ("Scoping", "4.4, 6.3", "Unit and year come from the token. Another unit is 403."),
    "C-02": ("Scoping guard test", "6.3", "A test fails if a module reads unit or year from the request."),
    "D-01": ("crud_for", "4.5", "The six steps, with a test per step."),
    "D-02": ("Permission class", "4.5", "module_code, form_name and action_flags. CheckRight off is open."),
    "D-03": ("Module gate", "4.5", "403 module_denied when the user has no View in the module."),
    "D-04": ("My rights", "6.4", "GET /api/users/me/rights/ returns eight flags per form."),
    "D-05": ("Cache version", "4.6, 6.4", "Version bump plus a per-request checksum, so a SQL edit shows on the next request."),
    "E-01": ("Menu tree", "4.6", "View plus ancestors, hidden subtrees removed, eight rights, superusers see every node."),
    "E-02": ("Modules and public hub", "6.5", "Signed-in modules, public catalogue, public company name."),
    "E-03": ("Flags and epochs", "4.6, 4.7", "Feature flags and the epochs endpoint the shell polls."),
    "E-04": ("Router and guard", "4.8", "One route file per module, handle auth/module/menuCode, guard checks sign-in then module then View."),
    "E-05": ("App shell", "6.5", "Header, Ctrl+Shift+K, sidebar from the tree, breadcrumbs, last module remembered."),
    "E-06": ("Hubs", "6.5", "Public hub, signed-in hub in Sr_no order, module home with its groups."),
    "E-07": ("Not built yet", "4.6, 4.8", "useRights(formName). A screen with no view shows Not built yet."),
    "E-08": ("Switch and cache", "4.8", "Query keys include unit and year, so a switch drops the other context."),
    "E-09": ("Shared components", "4.8", "Search-first list, data table, form controls, dialogs, loading, empty and error."),
    "F-00": ("Admin foundation", "6.6", "Audit row with a reason, version bump, access by the Admin menu."),
    "F-01": ("User Management", "6.6", "Search-first create, edit, deactivate, reset, unlock, sessions. Users are not deleted."),
    "F-02": ("Role Management", "6.6", "Create, rename, describe. Delete only when unused. Superuser flag by superusers only."),
    "F-03": ("Profit centres", "6.6", "Edit description, address, GSTIN and in-use. The code never changes."),
    "F-04": ("Financial years", "6.6", "Add only the next April-to-March year. Switch in-use."),
    "F-05": ("Company", "6.6", "Edit identity. Behaviour switches stay read-only with an explanation."),
    "F-06": ("Menu Management", "6.6", "Add, edit, reorder, delete a leaf and its rights. New id is MAX+1. Level is parent+1."),
    "F-07": ("Rights Management", "6.6", "Role grid, user exceptions, put back, snapshot and undo, explain via crud_for."),
    "F-08": ("Document numbering", "6.6", "Three registers, next year's rows, LAST_NO forward only, close sets DOC_DATE."),
    "F-09": ("Feature switches", "6.6", "Flags and policies edited with a reason."),
    "F-10": ("Report framework", "6.6", "Filters, table, server total, Excel and PDF behind those rights."),
    "F-11": ("User list", "6.6", "Users, role, units, active, last sign-in, locked."),
    "F-12": ("Rights report", "6.6", "By role, by user or by menu, for the session unit."),
    "F-13": ("Login history", "6.6", "Login events by date, user and event, for the session unit."),
    "F-14": ("System logs", "6.6", "Admin audit and document audit by date, module, user and document."),
    "F-15": ("Admin dashboard", "6.6", "Live figures, each linking to the screen that explains it, and the last 10 changes."),
    "G-01": ("Dashboard framework", "6.7", "A figure without View on its own screen is left out. A failed query is an error."),
    "G-02": ("Materials dashboard", "6.7", "PO and GIN counts, values against last month, receipts for eight weeks. Unit 1 shows 1 and 1."),
    "G-03": ("Sales dashboard", "6.7", "Invoice value, order book, top customers, OA approval, unprinted invoices, weekly billing."),
    "G-04": ("Dashboard screens", "6.7", "The figures and bar charts render in the module pages."),
    "H-01": ("MIS framework", "6.8", "Summary, tabs from Module_Info, stats/table/chart, five-minute cache, refresh=1."),
    "H-02": ("Sales tab", "Appendix C", "Cumulative, last month and current month, plus last invoice and packing-slip numbers."),
    "H-03": ("Material tab", "Appendix C", "Stock by category, WIP, vendor and finished value, PO and GIN numbers used."),
    "H-04": ("Accounting tab", "Appendix C", "Debtors, creditors as the negated balance, banks, GINs inspected and not booked."),
    "H-05": ("Unbuilt tabs", "6.8", "Reports, Budget, Budget(Acc) and a switched-on Payroll tab say they are not built."),
    "H-06": ("MIS screen", "6.8", "One screen of tabs for the session unit and year."),
    "X-01": ("Playwright flows", "6.9", "frontend/e2e/priority1.spec.ts: stores opens Materials; a granted view shows after refresh."),
    "X-02": ("Hard-coding audit", "6.9", "scripts/audit_hardcoding.py searches application code."),
    "X-03": ("Documentation", "6.9", "README, DECISIONS.md, and docs/modules for admin, materials, sales and mis."),
    "X-04": ("Priority 1 review", "6.9", "Reset the database and demonstrate 6.2 to 6.8. This review has not been run."),
}


def main() -> None:
    ROOT.mkdir(parents=True, exist_ok=True)
    for task_id, (goal, sections, acceptance) in CARDS.items():
        body = f"""# {task_id} {goal}

Goal: {goal}.

Statement: {sections}.

Files: the modules named in the roadmap for this task, under `backend/` and `frontend/src/`.

Rules: `docs/CONVENTIONS.md` and the house rules in section 8. Unit and year come from the token. No new tables.

Tests: the pytest and Vitest files that cover this task. A choice made while building it is a line in `DECISIONS.md`.

Acceptance: {acceptance}

Out of scope: Priority 2.
"""
        (ROOT / f"{task_id}.md").write_text(body, encoding="utf-8")
    print(f"wrote {len(CARDS)} cards")


if __name__ == "__main__":
    main()
