<#
.SYNOPSIS
  Puts erp_training_demo back to the state of the supplied backup, so acceptance checks that change data
  with SQL can be repeated before every gate and review.

.DESCRIPTION
  Verifies the backup's SHA-256, restores it over erp_training_demo (WITH REPLACE), re-creates the database
  user for the existing trainee_app login with the least-privilege roles of section 5.2, and checks the object
  counts of section 5.1. Runs with Windows authentication; the login's password is never read or changed.

.EXAMPLE
  ./scripts/reset-demo-db.ps1
.EXAMPLE
  ./scripts/reset-demo-db.ps1 -Database erp_training_demo_test    # the test suite's copy (decision D3)
#>
param(
    [string]$Server = 'localhost\SQL2022',
    [string]$Backup = 'C:\Training\erp_training_demo.bak',
    [ValidateSet('erp_training_demo', 'erp_training_demo_test')]
    [string]$Database = 'erp_training_demo'
)

$ErrorActionPreference = 'Stop'
$ExpectedSha256 = '761938d4c740d31e3f38810b96336e389f79a9d505cc422e79f990905b10352b'
$Expected = @{ tables = 1172; views = 372; procs = 56; funcs = 6; triggers = 1; indexes = 230 }

function Invoke-Sql([string]$sql, [string]$db = 'master') {
    $out = sqlcmd -S $Server -E -C -l 15 -b -W -h -1 -d $db -Q "SET NOCOUNT ON; $sql" 2>&1
    if ($LASTEXITCODE -ne 0) { throw "SQL failed:`n$($out -join "`n")" }
    return $out
}

if (-not (Test-Path -LiteralPath $Backup)) { throw "Backup not found: $Backup" }
$hash = (Get-FileHash -Algorithm SHA256 -LiteralPath $Backup).Hash.ToLower()
if ($hash -ne $ExpectedSha256) { throw "Backup hash $hash does not match the problem statement's $ExpectedSha256" }
Write-Output "Backup hash verified."

$dataPath = (Invoke-Sql "SELECT CAST(SERVERPROPERTY('InstanceDefaultDataPath') AS nvarchar(400));" | Select-Object -First 1).Trim()
$mdf = Join-Path $dataPath "$Database.mdf"
$ldf = Join-Path $dataPath "${Database}_log.ldf"

Write-Output "Restoring $Database on $Server ..."
Invoke-Sql @"
IF DB_ID(N'$Database') IS NOT NULL ALTER DATABASE [$Database] SET SINGLE_USER WITH ROLLBACK IMMEDIATE;
RESTORE DATABASE [$Database] FROM DISK = N'$Backup'
  WITH MOVE N'erp_training_demo' TO N'$mdf', MOVE N'erp_training_demo_log' TO N'$ldf', REPLACE, RECOVERY;
ALTER DATABASE [$Database] SET MULTI_USER;
"@ | Out-Null

$hasLogin = (Invoke-Sql "SELECT COUNT(*) FROM sys.server_principals WHERE name = 'trainee_app';" | Select-Object -First 1).Trim()
if ($hasLogin -eq '1') {
    Invoke-Sql @"
IF EXISTS (SELECT 1 FROM sys.database_principals WHERE name = 'trainee_app') ALTER USER trainee_app WITH LOGIN = trainee_app;
ELSE CREATE USER trainee_app FOR LOGIN trainee_app;
ALTER ROLE db_datareader ADD MEMBER trainee_app;
ALTER ROLE db_datawriter ADD MEMBER trainee_app;
GRANT EXECUTE TO trainee_app;
"@ $Database | Out-Null
    Write-Output "Database user trainee_app re-attached (db_datareader, db_datawriter, EXECUTE)."
}
else {
    Write-Warning "Login trainee_app does not exist; create it as in section 5.2 before running the backend."
}

$counts = Invoke-Sql @"
SELECT CONCAT(
  (SELECT COUNT(*) FROM sys.tables WHERE is_ms_shipped = 0), ',',
  (SELECT COUNT(*) FROM sys.views WHERE is_ms_shipped = 0), ',',
  (SELECT COUNT(*) FROM sys.procedures WHERE is_ms_shipped = 0), ',',
  (SELECT COUNT(*) FROM sys.objects WHERE type IN ('FN','IF','TF') AND is_ms_shipped = 0), ',',
  (SELECT COUNT(*) FROM sys.triggers WHERE is_ms_shipped = 0), ',',
  (SELECT COUNT(*) FROM sys.indexes i JOIN sys.objects o ON o.object_id = i.object_id WHERE o.is_ms_shipped = 0 AND i.type > 0));
"@ $Database | Select-Object -First 1
$t, $v, $p, $f, $tr, $ix = $counts.Trim().Split(',')
$actual = @{ tables = [int]$t; views = [int]$v; procs = [int]$p; funcs = [int]$f; triggers = [int]$tr; indexes = [int]$ix }
$bad = $Expected.Keys | Where-Object { $Expected[$_] -ne $actual[$_] }
if ($bad) { throw "Object counts differ from section 5.1: $(($bad | ForEach-Object { "$_ expected $($Expected[$_]) got $($actual[$_])" }) -join '; ')" }
Write-Output "Object counts match section 5.1 ($counts). Reset complete."
