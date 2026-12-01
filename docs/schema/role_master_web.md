# role_master_web

Rows: 5. Key: heap / no PK.

## Columns

| # | Column | Type | Null | Identity | Default |
|---|---|---|---|---|---|
| 1 | id | bigint | no | yes |  |
| 2 | role_name | nvarchar(50) | no |  |  |
| 3 | role_desc | nvarchar(100) | yes |  |  |
| 4 | scope_type | nvarchar(20) | no |  |  |
| 5 | allowed_modules | nvarchar(200) | yes |  |  |
| 6 | is_superuser_role | bit | no |  |  |
| 7 | HR_Admin | nvarchar(1) | no |  |  |
| 8 | created_at | datetimeoffset | yes |  |  |
| 9 | updated_at | datetimeoffset | yes |  |  |

## Indexes

None.

## Sample rows (up to 5; secret-like columns masked)

| id | role_name | role_desc | scope_type | allowed_modules | is_superuser_role | HR_Admin | created_at | updated_at |
|---|---|---|---|---|---|---|---|---|
| 1 | administrator | Full system admin | FULL_SYSTEM | NULL | True | N | 11/30/2026 15:26:59 +00:00 | 11/30/2026 15:26:59 +00:00 |
| 2 | MD | Managing Director | FORM_SCOPED | NULL | False | N | 11/30/2026 15:26:59 +00:00 | 11/30/2026 15:26:59 +00:00 |
| 3 | MATERIALS | Stores and purchase (training) | FORM_SCOPED | NULL | False | N | 11/30/2026 15:49:30 +00:00 | 11/30/2026 15:49:30 +00:00 |
| 4 | SALES | Sales and dispatch (training) | FORM_SCOPED | NULL | False | N | 11/30/2026 15:49:30 +00:00 | 11/30/2026 15:49:30 +00:00 |
| 5 | VIEWER | Read-only auditor (training) | FORM_SCOPED | NULL | False | N | 11/30/2026 15:49:30 +00:00 | 11/30/2026 15:49:30 +00:00 |
