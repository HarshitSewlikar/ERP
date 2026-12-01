# erp_rights_snapshot

Rows: 0. Key: PK (id).

## Columns

| # | Column | Type | Null | Identity | Default |
|---|---|---|---|---|---|
| 1 | id | bigint | no | yes |  |
| 2 | role_id | int | no |  |  |
| 3 | role_name | nvarchar(50) | no |  |  |
| 4 | taken_at | datetimeoffset | no |  |  |
| 5 | taken_by | nvarchar(150) | no |  |  |
| 6 | reason | nvarchar(500) | no |  |  |
| 7 | change_request_id | bigint | yes |  |  |
| 8 | rows | nvarchar(max) | no |  |  |

## Indexes

| Name | Type | Unique | Columns |
|---|---|---|---|
| erp_rights_snapshot_role_id_c5a96055 | NONCLUSTERED | False | role_id |
| erp_rights_snapshot_taken_at_6127b6c8 | NONCLUSTERED | False | taken_at |
| PK__erp_righ__3213E83F42B6C774 | CLUSTERED (PK) | True | id |

## Check constraints

- `(isjson([rows])=(1))`

## Sample rows (up to 5; secret-like columns masked)

Empty table.
