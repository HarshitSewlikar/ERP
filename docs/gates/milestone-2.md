# Gate report: Milestone 2 (session, scoping and rights)

Date: 1 Dec 2026. Result: **passed.** Branch `milestone-2`.

## Tasks

| Task | Result | Evidence |
|---|---|---|
| B-05 Refresh | done | `POST /api/auth/token/refresh/` needs `X-CSRF-Token` = `erp_csrf`; rotates and blacklists; same `sid` |
| B-06 Logout | done | blacklists the refresh token, writes `LOGOUT` for the `sid`, clears cookies; the old access token is 401 at once |
| B-07 Switch context | done | GET lists units, years and the current context; POST issues a new pair, same `sid`, writes `SWITCH` |
| B-08 Lockout re-check | done | threshold still comes from `erp_admin_policy` (Milestone 1 tests); refresh and change-password are rate-limited |
| B-09 Change password | done | current password, Django validators, confirmation; every problem together; throttled per user |
| B-10 `/api/users/me/` | done | identity, superuser flags, session unit and year, company block, capabilities, feature flags |
| B-11 Frontend session | done | refresh 60 s before expiry and on focus; one retry on 401; restore after reload; logout; `/me` and switch on the placeholder |
| C-01 Scoping | done | `core/scoping.py`; another unit in query, body or header is 403; a token without unit or year is 400 with the fixed text |
| C-02 Scoping guard | done | `core/tests/test_scoping_guard.py` fails if any module reads a unit or year off the request |
| D-01 `crud_for` | done | `users/rights.py`, the six steps of 4.5, used by the permission class and `/me/rights/` |
| D-02 Form check | done | `HasMenuCRUDPermission`: method or `action_flags`; CheckRight off opens the form; a missing form fails closed |
| D-03 Module gate | done | `/api/<module>/` needs a View somewhere in that module; master-picker paths are a setting |
| D-04 `/api/users/me/rights/` | done | eight flags per menu and per form for the session unit |
| D-05 Cache epoch | done | app version plus a per-request checksum, so a SQL-only change shows on the next request |

## Checks

- Backend: ruff clean. OpenAPI schema validated and `frontend/src/lib/api/types.gen.ts` regenerated from it.
- Backend tests on `erp_training_demo_test`: **258 passed**. An earlier run failed one sign-in test with SQL Server
  error 802 (buffer pool) and that test passed on its own; the full suite then passed clean.
- Frontend: 65 Vitest tests, ESLint with 0 warnings, Prettier, `tsc` clean.
- Live acceptance, `scripts/acceptance-m2.py` against `erp_training_demo` on `:8000`: every check of 6.2, 6.3 and 6.4
  below passed, including the two SQL-only steps (the rows were put back).
- Browser, through the Vite server on `:5173`:
  - A reload restored the `admin` session from the refresh cookie. The header showed Demo Engineering Pvt Ltd,
    Unit 1 - Bhosari, FY 2026-27, from `/api/users/me/`.
  - Switch to unit 2 / FY 2025-26 updated the chips without a new sign-in, and `erp.lastContext` remembered it.
  - No access token in `localStorage` or `sessionStorage`. `document.cookie` showed `erp_csrf` only.
  - Sign out called the API and landed on `/login`.
  - `sales` then signed in: role SALES read-only, units 1 and 2, years newest first, and the remembered unit 2.
    The placeholder showed Unit 2 - Chakan, FY 2026-27.

## Acceptance checks of 6.2, 6.3 and 6.4

- [x] Refresh without `X-CSRF-Token` → 403; with it → a new access token, and the old refresh token is blacklisted.
- [x] Switch to unit 2 / FY 2025-26 without signing in again; `/api/users/me/` and the header chips follow.
- [x] Logout → the old access token is refused at once (401).
- [x] A request naming another unit (query, header or body) → 403. A token without unit or year → 400 with
      "Your session has no profit centre / financial year. Please sign in again."
- [x] With SQL only, `erp_user_right.add_right='Y'` for `viewer` on menu 15 in unit 1 shows Add on `/me/rights/`
      (form `FRMCUSTMST`). Deleting the row removes it on the next request. The customer screen itself is Priority 2.
- [x] Removing VIEWER's View on 9001 makes `/api/mis/` answer 403 `module_denied`. Putting it back, `/api/mis/` is
      reachable again (404 until the MIS endpoint exists). The hub tile is Milestone 3.
- [x] `stores` is 403 on `/api/sales/`; `sales` is 403 on `/api/materials/`. `admin` holds every menu and approves
      nothing. `md` approves Purchase Orders (menu 208).

## Open items

- **Node 22.17.0** is still installed; the project requires 22.18 or newer. Run `winget install OpenJS.NodeJS.22`.
- **Review database**: the acceptance script and the browser session wrote login events to `erp_training_demo`.
  Before a review, restart SQL Server if it is short of memory, then run `scripts/reset-demo-db.ps1`.
- SQL Server (max server memory 2048 MB, about 8 GB RAM) sometimes answers 802 or a login timeout while the test
  suite and the dev server run together. Re-run the failed check on its own; it is not an application failure.
- The menu tree, hub tiles and module home are Milestone 3. Until then `/` stays the signed-in placeholder.
