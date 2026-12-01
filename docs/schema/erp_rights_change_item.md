# erp_rights_change_item

Rows: 0. Key: PK (id).

## Columns

| # | Column | Type | Null | Identity | Default |
|---|---|---|---|---|---|
| 1 | id | bigint | no | yes |  |
| 2 | menu_id | int | no |  |  |
| 3 | profcen_cd | nvarchar(10) | no |  |  |
| 4 | column | nvarchar(10) | no |  |  |
| 5 | from_value | nvarchar(1) | yes |  |  |
| 6 | to_value | nvarchar(1) | yes |  |  |
| 7 | request_id | bigint | no |  |  |

## Indexes

| Name | Type | Unique | Columns |
|---|---|---|---|
| erp_rights_change_item_request_id_45be2ab9 | NONCLUSTERED | False | request_id |
| PK__erp_righ__3213E83FD75EE65C | CLUSTERED (PK) | True | id |

## Sample rows (up to 5; secret-like columns masked)

Empty table.
