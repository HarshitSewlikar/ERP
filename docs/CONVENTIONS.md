# Conventions

Restated from the problem statement, sections 4.10 and 8. The statement wins if this note and the code ever disagree.

- No new tables and no schema changes. Every model is `managed = False`.
- The unit and the financial year of a request come only from the token, through `core/scoping.py`.
- Dates at midnight are written as naive datetimes. A period is `>= start AND < next day`.
- One validation response lists every problem. Do not delete a document; cancel it.
- Rights are decided only by `crud_for`. The server enforces them; the screen only hides buttons.
- Admin writes record who, when, what, and a reason of at least 3 characters, and bump the rights version.
- Parameterised SQL only. No secrets in Git. No hard-coded menu, role, user, unit, year, or module list in business rules.
- The API answers with the JSON envelope. The frontend's response types are generated from the OpenAPI schema.
