<#
.SYNOPSIS
  Writes docs/schema/<table>.md for the tables Priority 1 reads or writes. Read-only.

.EXAMPLE
  ./scripts/schema-dictionary.ps1 -Server 'localhost\SQL2022'
#>
param(
    [string]$Server = 'localhost\SQL2022',
    [string]$Database = 'erp_training_demo',
    [int]$SampleRows = 5
)

$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$outDir = Join-Path $root 'docs\schema'
New-Item -ItemType Directory -Force -Path $outDir | Out-Null

$tables = @(
    # Section 5.7: sign-in, RBAC, menus, session, admin
    'user_master_web', 'user_profcen', 'role_master_web', 'right_master_web', 'erp_right_flags',
    'erp_user_right', 'erp_admin_capability_grant', 'Menu_Master', 'profcen', 'Finance_year',
    'parameter', 'erp_feature_flag', 'erp_admin_policy', 'erp_user_login_event', 'erp_login_lockout',
    'erp_user_account', 'erp_user_status_history', 'token_blacklist_outstandingtoken',
    'token_blacklist_blacklistedtoken', 'erp_admin_audit', 'erp_audit_diff', 'audit',
    'docsr_material', 'docsr_sales', 'docsr', 'Module_Info',
    # Web tables the statement implies but does not list
    'erp_approval_grant', 'erp_rights_snapshot', 'erp_rights_change_event', 'erp_rights_change_item',
    'erp_idempotency_key', 'erp_schema_version', 'erp_password_reset', 'erp_role_template',
    'admin_panel_adminsetting', 'admin_panel_systemlog', 'django_migrations', 'django_content_type',
    'django_session', 'material_para', 'close_financialyear', 'close_material',
    # Dashboard and MIS sources (sections 6.7, 6.8, Appendix C)
    'Po_head', 'Gin_head', 'GIN_TYPE', 'INVOICE_HED', 'Inv_type', 'custpo_hed', 'custpo_det',
    'Cust_mst', 'sales_summary', 'Stock', 'Item', 'Category', 'WorkInProcessMaster', 'DEPT',
    'item_rate_mast', 'Wip_rate_master', 'FAPARA', 'gl_master', 'Bank_master'
)

$maskPattern = '(?i)password|passwd|hash|secret|token$|^token|otp|totp|webauthn|credential'

$conn = New-Object System.Data.SqlClient.SqlConnection(
    "Server=$Server;Database=$Database;Integrated Security=SSPI;ApplicationIntent=ReadOnly;Encrypt=False")
$conn.Open()

function Invoke-Query([string]$sql, [hashtable]$params = @{}) {
    $cmd = $conn.CreateCommand()
    $cmd.CommandText = $sql
    $cmd.CommandTimeout = 60
    foreach ($k in $params.Keys) { [void]$cmd.Parameters.AddWithValue($k, $params[$k]) }
    $table = New-Object System.Data.DataTable
    $reader = $cmd.ExecuteReader()
    $table.Load($reader)
    return , $table
}

function Format-Cell($value) {
    if ($null -eq $value -or $value -is [System.DBNull]) { return 'NULL' }
    if ($value -is [datetime]) { return $value.ToString('yyyy-MM-dd HH:mm:ss') }
    $s = [string]$value
    $s = $s -replace '\r?\n', ' ' -replace '\|', '\|'
    if ($s.Length -gt 60) { $s = $s.Substring(0, 57) + '...' }
    if ($s -ne $s.TrimEnd()) { $s = "``$s``" }
    return $s
}

$index = @('# Schema dictionary', '', "Generated from ``$Database`` on $(Get-Date -Format 'yyyy-MM-dd HH:mm'). Do not edit by hand; rerun ``scripts/schema-dictionary.ps1``.", '', '| Table | Rows | Key | Columns |', '|---|---|---|---|')

foreach ($name in $tables) {
    $obj = Invoke-Query "SELECT t.object_id, t.name FROM sys.tables t WHERE t.name = @n" @{ '@n' = $name }
    if ($obj.Rows.Count -eq 0) {
        $index += "| $name | - | **missing** | - |"
        continue
    }
    $objectId = $obj.Rows[0].object_id
    $actual = $obj.Rows[0].name

    $cols = Invoke-Query @"
SELECT c.column_id, c.name, ty.name AS type_name, c.max_length, c.precision, c.scale, c.is_nullable,
       c.is_identity, c.collation_name, dc.definition AS default_def
FROM sys.columns c
JOIN sys.types ty ON ty.user_type_id = c.user_type_id
LEFT JOIN sys.default_constraints dc ON dc.object_id = c.default_object_id
WHERE c.object_id = @id ORDER BY c.column_id
"@ @{ '@id' = $objectId }

    $idx = Invoke-Query @"
SELECT i.name, i.type_desc, i.is_primary_key, i.is_unique,
       STRING_AGG(c.name, ', ') WITHIN GROUP (ORDER BY ic.key_ordinal) AS cols
FROM sys.indexes i
JOIN sys.index_columns ic ON ic.object_id = i.object_id AND ic.index_id = i.index_id AND ic.is_included_column = 0
JOIN sys.columns c ON c.object_id = ic.object_id AND c.column_id = ic.column_id
WHERE i.object_id = @id AND i.type > 0
GROUP BY i.name, i.type_desc, i.is_primary_key, i.is_unique
"@ @{ '@id' = $objectId }

    $checks = Invoke-Query "SELECT name, definition FROM sys.check_constraints WHERE parent_object_id = @id" @{ '@id' = $objectId }
    $rowCount = (Invoke-Query "SELECT SUM(rows) AS n FROM sys.partitions WHERE object_id = @id AND index_id IN (0,1)" @{ '@id' = $objectId }).Rows[0].n

    $pk = $idx.Rows | Where-Object { $_.is_primary_key }
    $keyText = if ($pk) { "PK ($($pk.cols))" } else { 'heap / no PK' }
    $index += "| [$actual]($actual.md) | $rowCount | $keyText | $($cols.Rows.Count) |"

    $md = @("# $actual", '', "Rows: $rowCount. Key: $keyText.", '', '## Columns', '',
        '| # | Column | Type | Null | Identity | Default |', '|---|---|---|---|---|---|')
    foreach ($c in $cols.Rows) {
        $type = $c.type_name
        if ($type -in 'nvarchar', 'nchar') { $type += "($(if ($c.max_length -eq -1) { 'max' } else { $c.max_length / 2 }))" }
        elseif ($type -in 'varchar', 'char', 'varbinary', 'binary') { $type += "($(if ($c.max_length -eq -1) { 'max' } else { $c.max_length }))" }
        elseif ($type -in 'decimal', 'numeric') { $type += "($($c.precision),$($c.scale))" }
        $def = if ($c.default_def -is [System.DBNull]) { '' } else { "``$($c.default_def)``" }
        $md += "| $($c.column_id) | $($c.name) | $type | $(if ($c.is_nullable) { 'yes' } else { 'no' }) | $(if ($c.is_identity) { 'yes' } else { '' }) | $def |"
    }

    $md += '', '## Indexes', ''
    if ($idx.Rows.Count -eq 0) { $md += 'None.' }
    else {
        $md += '| Name | Type | Unique | Columns |', '|---|---|---|---|'
        foreach ($i in $idx.Rows) { $md += "| $($i.name) | $($i.type_desc)$(if ($i.is_primary_key) { ' (PK)' }) | $($i.is_unique) | $($i.cols) |" }
    }
    if ($checks.Rows.Count -gt 0) {
        $md += '', '## Check constraints', ''
        foreach ($k in $checks.Rows) { $md += "- ``$($k.definition)``" }
    }

    $md += '', "## Sample rows (up to $SampleRows; secret-like columns masked)", ''
    $colNames = @($cols.Rows | ForEach-Object { $_.name })
    $selectList = ($colNames | ForEach-Object {
            $isBlob = ($cols.Rows | Where-Object name -eq $_).max_length -eq -1
            if ($_ -match $maskPattern) { "'***' AS [$_]" }
            elseif ($isBlob) { "LEFT(CAST([$_] AS nvarchar(max)), 80) AS [$_]" }
            else { "[$_]" }
        }) -join ', '
    $sample = Invoke-Query "SELECT TOP ($SampleRows) $selectList FROM [dbo].[$actual]"
    if ($sample.Rows.Count -eq 0) { $md += 'Empty table.' }
    else {
        $md += '| ' + ($colNames -join ' | ') + ' |'
        $md += '|' + ('---|' * $colNames.Count)
        foreach ($r in $sample.Rows) { $md += '| ' + (($colNames | ForEach-Object { Format-Cell $r[$_] }) -join ' | ') + ' |' }
    }

    Set-Content -LiteralPath (Join-Path $outDir "$actual.md") -Value $md -Encoding utf8
}

Set-Content -LiteralPath (Join-Path $outDir 'README.md') -Value $index -Encoding utf8
$conn.Close()
Write-Output "Wrote $($tables.Count) table entries to $outDir"
