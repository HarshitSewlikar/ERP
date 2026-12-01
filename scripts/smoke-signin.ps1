<#
.SYNOPSIS
  Live check of Milestone 1 against a running backend: health, then both sign-in steps for every demo user
  into unit 1 / FY 2026-27, plus the 'stores cannot choose unit 2' check. Writes login events, so run
  scripts/reset-demo-db.ps1 before a review.

.EXAMPLE
  ./scripts/smoke-signin.ps1 -BaseUrl http://127.0.0.1:8000
#>
param(
    [string]$BaseUrl = 'http://127.0.0.1:8000',
    [string]$Password = 'Train@2026'
)

$ErrorActionPreference = 'Stop'
$failures = 0

Add-Type -AssemblyName System.Net.Http
$handler = New-Object System.Net.Http.HttpClientHandler
$handler.UseCookies = $false
$client = New-Object System.Net.Http.HttpClient($handler)

function Post([string]$path, [hashtable]$body) {
    $content = New-Object System.Net.Http.StringContent(($body | ConvertTo-Json), [System.Text.Encoding]::UTF8, 'application/json')
    $r = $client.PostAsync("$BaseUrl$path", $content).GetAwaiter().GetResult()
    $text = $r.Content.ReadAsStringAsync().GetAwaiter().GetResult()
    $cookies = @()
    $values = $null
    if ($r.Headers.TryGetValues('Set-Cookie', [ref]$values)) { $cookies = @($values) }
    return [pscustomobject]@{ Status = [int]$r.StatusCode; Body = ($text | ConvertFrom-Json); Cookies = $cookies }
}

function Get-Cookie($response, [string]$name) {
    return $response.Cookies | Where-Object { $_ -like "$name=*" } | Select-Object -First 1
}

function Check([string]$name, [bool]$ok, [string]$detail = '') {
    if ($ok) { Write-Output "PASS  $name" } else { Write-Output "FAIL  $name $detail"; $script:failures++ }
}

$health = Invoke-WebRequest -UseBasicParsing -Uri "$BaseUrl/api/health/"
Check 'health answers ok with the database' (($health.Content | ConvertFrom-Json).ok -eq $true)

foreach ($user in 'admin', 'md', 'stores', 'sales', 'viewer') {
    $init = Post '/api/auth/login/init/' @{ user_name = $user; password = $Password }
    $units = ($init.Body.data.eligible_profit_centers | ForEach-Object { $_.profcen_cd }) -join ','
    Check "$user init (units $units, role $($init.Body.data.available_roles -join ','))" ($init.Status -eq 200)

    $fin = Post '/api/auth/login/finalize/' @{ user_name = $user; password = $Password; profcen_cd = '1'; financial_year = '04/2026' }
    $refresh = Get-Cookie $fin 'erp_refresh'
    $csrf = Get-Cookie $fin 'erp_csrf'
    $parts = $fin.Body.data.access.Split('.')
    $payload = $parts[1].Replace('-', '+').Replace('_', '/')
    while ($payload.Length % 4) { $payload += '=' }
    $claims = [System.Text.Encoding]::UTF8.GetString([Convert]::FromBase64String($payload)) | ConvertFrom-Json
    Check "$user finalize unit 1 FY 2026-27 (claims $($claims.profcen_cd) / $($claims.financial_year))" `
    ($fin.Status -eq 200 -and $claims.profcen_cd -eq '1' -and $claims.financial_year -eq '04/2026-03/2027')
    Check "$user refresh cookie: HttpOnly, SameSite=Strict, Path=/api/auth/" `
    ($refresh -match '; HttpOnly' -and $refresh -match 'SameSite=Strict' -and $refresh -match 'Path=/api/auth/')
    Check "$user csrf cookie: readable by JavaScript, SameSite=Strict" ($csrf -and $csrf -notmatch 'HttpOnly' -and $csrf -match 'SameSite=Strict')
}

$denied = Post '/api/auth/login/finalize/' @{ user_name = 'stores'; password = $Password; profcen_cd = '2'; financial_year = '04/2026' }
Check 'stores cannot choose unit 2 (403 with the fixed text)' ($denied.Status -eq 403 -and $denied.Body.error.message -eq 'You are not authorized for this profit center.')

$wrong = Post '/api/auth/login/init/' @{ user_name = 'sales'; password = 'not-the-password' }
Check 'wrong password is 401 "Invalid username or password."' ($wrong.Status -eq 401 -and $wrong.Body.error.message -eq 'Invalid username or password.')

if ($failures) { Write-Output "$failures check(s) failed."; exit 1 }
Write-Output 'All live sign-in checks passed.'
