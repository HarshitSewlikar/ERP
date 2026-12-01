<#
.SYNOPSIS
  Every check a gate requires, in one command: lint, formatting, OpenAPI schema, backend tests, and the
  frontend's lint, type check and tests once the frontend exists. Exits non-zero on the first failure.

.EXAMPLE
  ./scripts/check-all.ps1
#>
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$backend = Join-Path $root 'backend'
$frontend = Join-Path $root 'frontend'
$py = Join-Path $backend '.venv\Scripts\python.exe'

function Step([string]$name, [scriptblock]$action) {
    Write-Output "==> $name"
    & $action
    if ($LASTEXITCODE -ne 0) { throw "FAILED: $name" }
}

Push-Location $backend
try {
    Step 'backend: ruff check' { & $py -m ruff check . }
    Step 'backend: ruff format --check' { & $py -m ruff format --check . }
    Step 'backend: django check' { & $py manage.py check --fail-level WARNING }
    Step 'backend: OpenAPI schema (validated)' { & $py manage.py spectacular --format openapi-json --file openapi.json --validate --fail-on-warn }
    Step 'backend: pytest' { & $py -m pytest -q -p no:cacheprovider }
}
finally { Pop-Location }

if (Test-Path (Join-Path $frontend 'package.json')) {
    Push-Location $frontend
    try {
        Step 'frontend: API types in step with the schema' { npm run --silent api:types; git diff --exit-code -- src/lib/api/types.gen.ts }
        Step 'frontend: lint' { npm run --silent lint:check }
        Step 'frontend: format' { npm run --silent format:check }
        Step 'frontend: typecheck' { npm run --silent typecheck }
        Step 'frontend: unit tests' { npm run --silent test -- --run }
    }
    finally { Pop-Location }
}

Write-Output 'All checks passed.'
