# erp_admin_policy

Rows: 1. Key: PK (id).

## Columns

| # | Column | Type | Null | Identity | Default |
|---|---|---|---|---|---|
| 1 | id | bigint | no | yes |  |
| 2 | key | nvarchar(64) | no |  |  |
| 3 | value | nvarchar(200) | no |  |  |
| 4 | updated_by | nvarchar(150) | no |  |  |
| 5 | updated_at | datetimeoffset | no |  |  |
| 6 | reason | nvarchar(500) | no |  |  |

## Indexes

| Name | Type | Unique | Columns |
|---|---|---|---|
| PK__erp_admi__3213E83F868B3492 | CLUSTERED (PK) | True | id |
| UQ__erp_admi__DFD83CAFD93A03AC | NONCLUSTERED | True | key |

## Sample rows (up to 5; secret-like columns masked)

| id | key | value | updated_by | updated_at | reason |
|---|---|---|---|---|---|
| 1 | materials.po_print_any_time | N |  | 10/06/2026 07:06:38 +00:00 | testing done |
