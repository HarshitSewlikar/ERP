# Gate report: Milestone 3 (the database-driven shell)

Date: 1 Dec 2026. Result: **passed.** Checked again before Milestone 4: backend 267 tests, frontend 70 tests.

## Tasks

| Task | Result | Evidence |
|---|---|---|
| Public company name | done | `GET /api/core/company/` returns the name only |
| Public catalogue | done | `GET /api/users/modules/catalogue/`; a tile goes to `/login?next=/<module>` |
| Signed-in modules | done | `GET /api/users/modules/`, the user's modules in `Sr_no` order |
| Menu tree | done | `GET /api/users/menus/by-module/?module=` with the eight rights, ancestors, and hidden subtrees removed |
| Epoch | done | `GET /api/users/epochs/`; the menu cache key includes it |
| Hub, module home, sidebar, header | done | four groups, collapsing sidebar, report marks, Switch, module list on Ctrl+Shift+K |
| Not built yet | done | a menu with no screen opens that page; `show_unavailable_menus` off hides a routeless screen from non-superusers |
| Where the user lands | done | the requested module if they may open it, otherwise their only module, otherwise the hub |
| Breadcrumbs | done | hub, module, and the menu nodes down to the open screen |
| E-04 Router and guard | done | `router/modules.tsx` has one route per in-scope module with `handle.auth` and `handle.module`; the page refuses a screen without View and lands the user with `landingPath` |
| E-07 Rights and unavailable menus | done | `useRights(formName)`; `show_unavailable_menus` is applied in `applyUnavailable`; a route with no screen opens "Not built yet" |
| E-09 Search-first list | done | `SearchList` keeps the query in the URL and shows loading, empty, and error states; User management uses it |

## Checks

- Backend `pytest`: **267 passed** (1 min 26 s), including the 6.5 acceptance test: a new Sales report menu appears for `sales`, and `IsHide='Y'` removes it.
- Frontend: **70 passed**. ESLint with 0 warnings, Prettier, `tsc` clean.
- Browser, earlier this session, as `sales`: the hub showed only Sales and MIS. Sales showed Dashboard, Master, Transactions, and Reports. Invoice opened as "Not built yet."

## Still not in this milestone

- The customer Add button from the 6.4 check waits for the customer screen (Priority 2). The right is already on `/api/users/me/rights/`.
- Listing and ending other sessions is the Admin module (6.6). The header shows the current session.
- Transaction lists, which must filter by the session year (6.3), are not built yet. The year helper is in `core/scoping.py`.

## Open items

- Node on this machine is 22.17; the project asks for 22.18 or newer.
- The review database has login events from the browser checks. Reset it with `scripts/reset-demo-db.ps1` before a review, after SQL Server has enough memory.
