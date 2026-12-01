# erp_rights_change_event

Rows: 0. Key: PK (id).

## Columns

| # | Column | Type | Null | Identity | Default |
|---|---|---|---|---|---|
| 1 | id | bigint | no | yes |  |
| 2 | at | datetimeoffset | no |  |  |
| 3 | action | nvarchar(20) | no |  |  |
| 4 | actor_id | int | yes |  |  |
| 5 | actor_name | nvarchar(150) | no |  |  |
| 6 | reason | nvarchar(500) | no |  |  |
| 7 | detail | nvarchar(max) | no |  |  |
| 8 | request_id | bigint | no |  |  |

## Indexes

| Name | Type | Unique | Columns |
|---|---|---|---|
| erp_rights_change_event_request_id_48ee53e7 | NONCLUSTERED | False | request_id |
| PK__erp_righ__3213E83F44320EF3 | CLUSTERED (PK) | True | id |

## Check constraints

- `(isjson([detail])=(1))`

## Sample rows (up to 5; secret-like columns masked)

Empty table.
