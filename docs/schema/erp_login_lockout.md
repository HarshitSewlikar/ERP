# erp_login_lockout

Rows: 0. Key: PK (user_name).

## Columns

| # | Column | Type | Null | Identity | Default |
|---|---|---|---|---|---|
| 1 | user_name | nvarchar(150) | no |  |  |
| 2 | failures | int | no |  |  |
| 3 | locked_until | datetimeoffset | yes |  |  |
| 4 | last_failure_at | datetimeoffset | yes |  |  |
| 5 | updated_at | datetimeoffset | no |  |  |

## Indexes

| Name | Type | Unique | Columns |
|---|---|---|---|
| PK__erp_logi__7C9273C507D32754 | CLUSTERED (PK) | True | user_name |

## Check constraints

- `([failures]>=(0))`

## Sample rows (up to 5; secret-like columns masked)

Empty table.
