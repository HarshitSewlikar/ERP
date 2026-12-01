# erp_password_reset

Rows: 0. Key: PK (id).

## Columns

| # | Column | Type | Null | Identity | Default |
|---|---|---|---|---|---|
| 1 | id | bigint | no | yes |  |
| 2 | token_hash | nvarchar(64) | no |  |  |
| 3 | created_at | datetimeoffset | no |  |  |
| 4 | created_by | nvarchar(150) | no |  |  |
| 5 | expires_at | datetimeoffset | no |  |  |
| 6 | sent_at | datetimeoffset | yes |  |  |
| 7 | channel | nvarchar(20) | no |  |  |
| 8 | used_at | datetimeoffset | yes |  |  |
| 9 | revoked_at | datetimeoffset | yes |  |  |
| 10 | user_id | int | no |  |  |

## Indexes

| Name | Type | Unique | Columns |
|---|---|---|---|
| erp_password_reset_user | NONCLUSTERED | False | user_id, created_at |
| erp_password_reset_user_id_793608bf | NONCLUSTERED | False | user_id |
| PK__erp_pass__3213E83FC0D9B9B0 | CLUSTERED (PK) | True | id |
| UQ__erp_pass__9F6BDB13BA224499 | NONCLUSTERED | True | token_hash |

## Sample rows (up to 5; secret-like columns masked)

Empty table.
