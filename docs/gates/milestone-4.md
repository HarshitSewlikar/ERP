# Gate report: Milestone 4 (Admin masters)

Date: 1 Dec 2026. Result: **not passed.** The six master screens and their rules are implemented and tested on `erp_training_demo_test`. The plan also requires that demonstration on a freshly reset review database, and that step has not been run.

## Tasks

| Task | Result | Evidence |
|---|---|---|
| F-00 Audit and access | done | `erp_admin_audit` row with a reason of at least 3 characters; rights version bumped |
| F-01 User Management | done | Search stays empty until there is a query; create writes the audit; deactivate does not delete |
| F-02 Role Management | done | Rename and describe; a role with users cannot be deleted |
| F-03 Profit Centres | done | Code is not editable; description, address, GSTIN and in-use flag are |
| F-04 Financial Years | done | Only the next April-to-March year can be added |
| F-05 Company | done | Name is edited; behaviour switches are read-only with an explanation |
| F-06 Menu Management | done | A new menu sits under its parent; a parent cannot be deleted; a leaf delete removes its rights |

## Checks

- `adminconsole/tests/test_admin.py` passed on the test database, inside transactions that roll back.
- Frontend master screens are forms and tables (`Masters.tsx`, `UsersScreen.tsx`).

## Open items

- Not demonstrated on a freshly reset `erp_training_demo`.
- One branch and one pull request per milestone was not used; the work is on `main`.
