# Gate report: Milestone 1 (skeleton and first sign-in)

Date: 1 Dec 2026. Result: **passed.** Branch `milestone-1`, commits `e68868b` (backend) and `c4e6ec8` (frontend).

## Tasks

| Task | Result | Evidence |
|---|---|---|
| A-01 Repository | done | `backend/`, `frontend/`, README with run commands, `.env.example`, pre-commit (ruff, no `.env`, no DB files) |
| A-02 Backend skeleton | done | settings from env; CORS for `:5173`; request id on every log line, checked live (`[probe-live-0003] django.request: Not Found`) |
| A-03 API contract | done | envelope, error codes with `request_id`, paging 50, `ERPViewSet`, ETag/If-Match 428/412 (tests in `core/tests`) |
| A-04 Health | done | live `GET /api/health/` answers `{"ok":true,"data":{"database":"ok"}}`; an unreachable DB or refused login answers 503 |
| A-05 Backend tooling | done | ruff, pytest on `erp_training_demo_test`, drf-spectacular `openapi.json` validated |
| A-06 Frontend skeleton | done | Vite, React 19, strict TS, Tailwind light/dark, Router, TanStack Query, RHF + zod, ESLint (0 warnings), Prettier, Vitest, `api:types` |
| A-07 Models | done | every model `managed = False`; `migrate`/`makemigrations` refuse (test) |
| B-01 FY and eligibility | done | one FY helper; units = `user_profcen` ∩ in use; years in use newest first |
| B-02 `login/init` | done | 401 same text for wrong password and unknown user; 403 inactive; 423 locked; `must_change_password` |
| B-03 `login/finalize` | done | re-checks password, unit, year; claims; `erp_refresh` HttpOnly + `erp_csrf`; login event per outcome |
| B-04 Login screen | done | two steps; role read-only; last unit/year per user name; forced password change; token in memory only |

## Checks

- `scripts/check-all.ps1`: all green. Backend 111 tests, frontend 42 tests, lint, format, type check, schema in step.
- Browser, against `erp_training_demo` through the Vite dev server:
  - `admin` with a wrong password: "Invalid username or password."
  - `sales`: role `SALES` read-only, units 1 and 2, years 2026-27 then 2025-26; signed in to unit 2, FY 2026-27.
  - After sign-in, no JWT in `localStorage` or `sessionStorage`; `erp_refresh` not visible to scripts (HttpOnly);
    `erp.lastContext` remembers `sales` → unit 2, `04/2026`.
  - `stores`: offered unit 1 only (6.2 acceptance check). Finalize with unit 2 → 403 is covered by
    `test_login_finalize.py` and the UI test for `profit_centre_denied`.

## Acceptance checks of 6.2 reached in this milestone

- [x] `stores` sees only unit 1; finalize with unit 2 → 403 and a `failure` login event (tests and browser).
- [x] Year or unit set not in use disappears from `init`; finalizing with it → 400 (tests on the test copy).
- [x] 10 wrong passwords lock the account for 15 minutes; `erp_login_lockout` shows it; a success clears it (tests).
- [x] The access token is never in localStorage or sessionStorage; the refresh cookie is HttpOnly (browser).
- [ ] Refresh with/without `X-CSRF-Token`, switch context, logout refusing the old token: Milestone 2 (B-05 to B-07).

## Open items

- **Node 22.17.0** is still installed; the project requires 22.18 or newer. Run `winget install OpenJS.NodeJS.22`.
- **Review database**: sign-in tests in the browser wrote login events to `erp_training_demo`. The last scripted
  reset failed with "insufficient memory available in the buffer pool" (max server memory 2048 MB), leaving the
  database offline; it was restored by hand. Before the next gate, free memory or restart SQL Server, then run
  `scripts/reset-demo-db.ps1`.
- One backend test run inside `check-all` failed once while SQL Server was slow (52 s instead of 2.5 s) and passed on
  two re-runs; it was not reproduced. Watch for it.
- Several stale dev servers were left running by earlier sessions (the venv `python.exe` is a launcher, so stopping
  it leaves the real interpreter running). Stop servers by command line, not by the launcher's PID.
