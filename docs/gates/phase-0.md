# Gate report: Phase 0 (environment and discovery)

Date: 1 Dec 2026. Result: **passed for the tasks below; Milestone 1 waits on Decisions 2 and 3 and on the Node upgrade.**

## Tasks

| Task | Result | Evidence |
|---|---|---|
| P0-01 Restore database | done | object counts, compatibility level, collation identical to 5.1/5.2 ([discovery](../discovery.md) section 1) |
| P0-01 `trainee_app` login | done | `db_datareader`, `db_datawriter`, `EXECUTE`; no CREATE/ALTER/CONTROL; not sysadmin (checked by impersonation) |
| P0-02 Toolchain | partly | Python 3.12 present; Node 22.17.0 is below the product's `>=22.18` (see open items) |
| Repository | done | `git init` on `main`; `.gitignore` excludes `.env`, `*.bak`, `node_modules`; `backend/.env` confirmed ignored |
| P0-03 Schema dictionary | done | 61 tables in `docs/schema/`, all present; secret-like columns masked in samples |
| P0-04 Discovery report | done | `docs/discovery.md` |
| P0-06 Reset script | done | `scripts/reset-demo-db.ps1` run once: hash verified, restored, user re-attached, counts matched, `trainee_app` reads 1,014 menu rows |

## Decisions for you

The evidence for each is in the discovery report.

1. **Menu and rights cache versus SQL-only changes.** No trigger or version table exists. Recommended: key the
   cache on a cheap database fingerprint of the menu and rights tables, read once per request (about 1,200 rows),
   plus the application version bump. A SQL edit is then seen on the next request, as 4.7 and 6.4 require.
   Blocks D-05, E-01 (Milestones 2 and 3).
2. **Cache backend.** Recommended: Django's local-memory cache (single process, nothing to install). Alternative:
   install a Redis-compatible server. Blocks A-02.
3. **Test database.** Recommended: a second database `erp_training_demo_test` restored from the same backup, used only
   by the test suite. Alternative: tests in rolled-back transactions on `erp_training_demo`. Blocks A-05.
4. **Dashboard cache key.** Recommended: cache figure values per unit, year and day (plus user for per-user figures)
   and apply the user's rights after reading the cache, so per-user exceptions are honoured. Blocks G-01.
5. **Session revocation.** No session table exists. Recommended: a logout or admin "end session" writes an
   `erp_user_login_event` row for the token's `session_id` (indexed); authentication refuses a token whose session
   has such a row. Active sessions are the sign-in events with no ending event. No new table. Blocks B-06, F-01.
6. **How a cancelled invoice is recognised** for the Sales dashboard (6.7). The header has no flag. Options: an
   `audit` row with `eventid = 'CANCEL'` for the invoice (number + date + unit), `NET_AMT = 0`, or ask the
   Sanjeevani team. Blocks G-03 only (Milestone 5).

**Outcome (1 Dec 2026):** the project owner accepted the recommended option for all six decisions; they are recorded
in `DECISIONS.md` as D1 to D6.

## Open items

- **Node 22.17.0** is installed; the product's `package.json` requires 22.18 or newer. Please upgrade Node before
  Milestone 1's frontend skeleton (A-06).
