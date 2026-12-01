# Sanjeevani Mini

Training rebuild of the Sanjeevani ERP: Django 5.2 + DRF backend, React 19 + TypeScript frontend, SQL Server
training database `erp_training_demo`. The specification is `TRAINEE_PROJECT_PROBLEM_STATEMENT.md`; decisions are
in `DECISIONS.md`; verified database facts are in `docs/discovery.md`; table dictionaries are in `docs/schema/`.

## Prerequisites

- Windows, SQL Server 2022 instance `localhost\SQL2022`, ODBC Driver 17 for SQL Server
- Python 3.12+, Node 22.18+
- The backup at `C:\Training\erp_training_demo.bak` (the SQL service account must be able to read it)

## Run it

```powershell
.\scripts\reset-demo-db.ps1                                   # restore erp_training_demo and re-attach trainee_app
cd backend; python -m venv .venv; .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt -r requirements-dev.txt
Copy-Item .env.example .env                                   # then fill in DB_PASSWORD and the two keys
python manage.py runserver                                    # http://localhost:8000/api/health/
cd ..\frontend; npm install; npm run dev                      # http://localhost:5173 (proxies /api to :8000)
```

Sign in with any demo user from section 5.3 (password `Train@2026`). The access token is held in memory, so a page
reload signs you out until token refresh arrives in Milestone 2.

## Checks

```powershell
.\scripts\reset-demo-db.ps1 -Database erp_training_demo_test  # tests run on the _test copy, never the review DB
.\scripts\check-all.ps1                                       # backend: ruff, django check, OpenAPI, pytest
                                                              # frontend: API types, ESLint, Prettier, tsc, Vitest
.\scripts\smoke-signin.ps1                                    # live sign-in checks against a running server
```

After a live smoke run, reset the review database again: sign-in writes login events.

## House rules that shape the code

- The schema belongs to the database. Every model is `managed = False`; `migrate` and `makemigrations` refuse to run.
- Unit and financial year come only from the signed-in session, never from the request.
- Raw SQL is parameterised (`core.db`).
- Secrets live in `backend/.env`, which is git-ignored.
"# ERP" 
"# ERP" 
