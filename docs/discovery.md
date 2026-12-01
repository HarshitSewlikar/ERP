# Discovery report (Phase 0, task P0-04)

Database `erp_training_demo` restored on `localhost\SQL2022` (SQL Server 2022 Developer, 16.0.1220.3) on
1 Dec 2026 from the supplied backup (SHA-256 verified). Per-table detail is in [schema/README.md](schema/README.md).

## 1. The restore matches the problem statement

| Check (section) | Expected | Found |
|---|---|---|
| Objects (5.1) | 1,172 tables, 372 views, 56 procedures, 6 functions, 1 trigger, 230 indexes | identical |
| Compatibility level (5.2) | 140 | 140 |
| Collation (4.2) | `SQL_Latin1_General_CP1_CI_AS` | same |
| Menu rows (5.6, App. A) | 1,003 product + training rows | 1,014 |
| Admin menu (5.6) | 101, 13001-13003, 102-106, 13011-13013, 13021-13022, 13031-13033 | identical, routes and Form_Names as listed |
| Units (5.4) | 1 "Unit 1 - Bhosari", 2 "Unit 2 - Chakan", both in use | same |
| Years (5.4) | 04/2025-03/2026, 04/2026-03/2027, both in use | same |
| Roles (5.3) | administrator (superuser role), MD, MATERIALS, SALES, VIEWER | same |
| User units (5.3) | stores and viewer unit 1 only; others 1 and 2 | same in `user_profcen` |
| POs awaiting approval (6.7) | 1 in unit 1 | `D0011`, unit 1, 28 Nov 2026, `approval_flag = 'T'` |
| GINs awaiting inspection (6.7) | 1 in unit 1 | `RM260011`, unit 1, 27 Nov 2026, billable |
| `Module_Info` (5.5) | FA, Sales, Materials, MIS, Admin on | same; PayRoll, Excise, Security, Calibration, PPC, TPM off |
| Feature switches (5.5) | `mfa` off, `show_unavailable_menus` off | both off; `module_dashboards` on |
| Dates at midnight (4.10) | all document dates midnight | every `INVOICE_HED.INV_DT` and `Po_head.PO_DATE` is midnight |

`trainee_app` holds `db_datareader`, `db_datawriter` and `EXECUTE` only: no schema rights, not sysadmin.

## 2. Connection facts

- TCP/IP and SQL Browser are disabled on the instance. `localhost\SQL2022` connects through shared memory,
  which works for a backend on this machine. `DB_HOST=localhost\SQL2022`, `DB_PORT` empty.
- The SQL Server service account cannot read the Downloads folder; the backup is kept at
  `C:\Training\erp_training_demo.bak` (the path section 5.2 uses).

## 3. Web tables the statement does not list but which exist

These answer gaps in the plan without any new table:

| Table | Use in Priority 1 |
|---|---|
| `erp_rights_snapshot` (`role_id`, `taken_at`, `taken_by`, `reason`, `rows` JSON) | Rights Management before-snapshot and undo (6.6) |
| `erp_rights_change_event`, `erp_rights_change_item` | change log of rights saves |
| `erp_idempotency_key` | invoice idempotency (Priority 2) |
| `erp_approval_grant` (empty) | approval authority (Priority 2) |
| `erp_password_reset` | not needed: reset is by admin with a temporary password (6.6) |
| `django_session` (empty) | not used; the API is token-based |

## 4. Findings that affect the design

1. **No session table and no version mechanism.** The only trigger (`TR_PO_TAX_DELETE` on `Po_tax`) logs deletes
   and is unrelated. Nothing in the database records a revoked session or a menu/rights version. See Decisions 1
   and 6 in the Phase 0 gate report.
2. **`erp_user_login_event.session_id`** (`nvarchar(32)`, indexed) exists, with `event` (20), `detail` (40),
   `ip`, `user_agent`, `profcen_cd`, `financial_year`, `request_id`. Every column is NOT NULL, so the writer must
   send `''` rather than NULL.
3. **`erp_admin_capability_grant`** holds 27 `admin.*` / `chat.*` capabilities for `administrator` and only
   `chat.use` for the other roles. The statement enforces Admin screens through menu rights (6.6), so
   capabilities are reported by `/api/users/me/` and not used for enforcement.
4. **`erp_admin_policy`** holds one key (`materials.po_print_any_time`). The lockout keys are absent, so the
   defaults apply: 10 failures, 15 minutes.
5. **`admin_panel_adminsetting`** holds `login_rate_limit_enabled = false` and no `list_search.*` keys, so each list
   needs default search fields.
6. **Rights integrity.** 197 `right_master_web` rows, no duplicate (role, menu, unit), no rights row without a menu,
   no duplicate `Menu_id`. Two rows (MD on menu 315, units 1 and 2) have no `erp_right_flags` row: `crud_for`
   must treat a missing flags row as "not given".
7. **`right_master_web.module`** does not always equal `Menu_Master.Module` (`'Finance Management'`). The module of a
   right is taken from `Menu_Master`.
8. **Level-0 roots** include out-of-scope modules (Finance Management 275, Dashboard 3, PPC 107, Payroll 3000,
   Security 5000, TPM 7000, Calibration 8000). MD holds View on 315 (Finance Management), so the hub rule would
   give MD a Finance tile whose only screen is unbuilt.
9. **`demo.md`**: comma list `user_master_web.profcen_cd = '1'`, but `user_profcen` gives units 1 and 2 as section 5.3
   says. `user_profcen` is treated as authoritative (6.2 rule 2). Nobody signs in as `demo.md`.
10. **`user_master_web.emp_no` is NULL for every user**, so no employee name exists to take initials from.
11. **Cancelled invoices have no flag.** Invoice `2600013` (unit 1) kept its row with `NET_AMT = 0`,
    `TOTAL_AMT = 0`, `PRINT_FLG = 'N'`; the cancel is recorded only in `audit` (`eventid = 'CANCEL'`) and
    `erp_audit_diff` (`event = 'CANCEL'`). The Sales dashboard must exclude cancelled invoices (6.7).
12. **`RCMINV`** is not a column. The only match is the table `INVOICE_HED_RCM` (empty).
13. **Migrations already recorded** under the app labels the statement prescribes (`core` 33, `users` 14,
    `authentication` 5, `adminconsole` 9, `materials` 3, `sales` 3) and for every built-in app, including
    `token_blacklist` up to `0013`. Our apps will ship without migrations (`MIGRATION_MODULES` set to `None`),
    so nothing is faked and nothing can alter a table.
14. **`token_blacklist_outstandingtoken.user_id`** is an int with no foreign key; the user model therefore maps to
    `user_master_web` (`id` int PK).
15. **Datetime columns of web tables are `datetimeoffset`** (aware); legacy document dates are `datetime` (naive
    midnight). Section 4.10's raw-SQL rule applies to the legacy ones.

## 5. Numbering registers (read by Document Numbering, MIS and the dashboards)

`docsr_material`: POS (final PO, `S…`), DPO (draft, `D…`), GIN, ADJUST per unit and period. `docsr_sales`: POLOG
(OA), the invoice series `EXCISE`/`COMMON` and slips `PEXCISE`/`COMMON`. Both `Inv_type` rows have `Series = 'C'`,
so MIS reads the `COMMON` series.
