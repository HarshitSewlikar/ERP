# erp_idempotency_key

Rows: 0. Key: PK (id).

## Columns

| # | Column | Type | Null | Identity | Default |
|---|---|---|---|---|---|
| 1 | id | bigint | no | yes |  |
| 2 | doc_type | nvarchar(20) | no |  |  |
| 3 | client_request_id | nvarchar(128) | no |  |  |
| 4 | profcen_cd | nvarchar(10) | no |  |  |
| 5 | fy | nvarchar(20) | no |  |  |
| 6 | doc_no | nvarchar(20) | no |  |  |
| 7 | created_at | datetimeoffset | no |  |  |

## Indexes

| Name | Type | Unique | Columns |
|---|---|---|---|
| PK__erp_idem__3213E83F43FDB7D8 | CLUSTERED (PK) | True | id |
| uniq_erp_idempotency_key | NONCLUSTERED | True | doc_type, client_request_id, profcen_cd, fy |

## Sample rows (up to 5; secret-like columns masked)

Empty table.
