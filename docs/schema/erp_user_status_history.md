# erp_user_status_history

Rows: 0. Key: PK (id).

## Columns

| # | Column | Type | Null | Identity | Default |
|---|---|---|---|---|---|
| 1 | id | bigint | no | yes |  |
| 2 | at | datetimeoffset | no |  |  |
| 3 | user_id | int | no |  |  |
| 4 | user_name | nvarchar(150) | no |  |  |
| 5 | status_from | nvarchar(20) | no |  |  |
| 6 | status_to | nvarchar(20) | no |  |  |
| 7 | event | nvarchar(30) | no |  |  |
| 8 | reason | nvarchar(500) | no |  |  |
| 9 | actor_id | int | yes |  |  |
| 10 | actor_name | nvarchar(150) | no |  |  |

## Indexes

| Name | Type | Unique | Columns |
|---|---|---|---|
| erp_user_status_history_at_dc54a864 | NONCLUSTERED | False | at |
| erp_user_status_history_user_id_a9baa3aa | NONCLUSTERED | False | user_id |
| PK__erp_user__3213E83F7672E554 | CLUSTERED (PK) | True | id |

## Sample rows (up to 5; secret-like columns masked)

Empty table.
