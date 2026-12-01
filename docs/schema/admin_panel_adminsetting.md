# admin_panel_adminsetting

Rows: 1. Key: heap / no PK.

## Columns

| # | Column | Type | Null | Identity | Default |
|---|---|---|---|---|---|
| 1 | id | bigint | no | yes |  |
| 2 | key | nvarchar(100) | no |  |  |
| 3 | value | nvarchar(max) | no |  |  |
| 4 | description | nvarchar(max) | no |  |  |
| 5 | is_public | bit | no |  |  |
| 6 | created_at | datetimeoffset | no |  |  |
| 7 | updated_at | datetimeoffset | no |  |  |

## Indexes

None.

## Sample rows (up to 5; secret-like columns masked)

| id | key | value | description | is_public | created_at | updated_at |
|---|---|---|---|---|---|---|
| 1 | login_rate_limit_enabled | false | Toggle login/register IP rate limiting (10 attempts/hour). | False | 06/02/2026 16:09:18 +00:00 | 06/20/2026 07:18:55 +00:00 |
