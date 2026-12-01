# erp_right_flags

Rows: 195. Key: PK (id).

## Columns

| # | Column | Type | Null | Identity | Default |
|---|---|---|---|---|---|
| 1 | id | bigint | no | yes |  |
| 2 | right_id | int | no |  |  |
| 3 | print_right | nvarchar(1) | yes |  |  |
| 4 | approve_right | nvarchar(1) | yes |  |  |
| 5 | updated_by | nvarchar(150) | no |  |  |
| 6 | updated_at | datetimeoffset | no |  |  |
| 7 | pdf_right | nvarchar(1) | yes |  |  |
| 8 | excel_right | nvarchar(1) | yes |  |  |

## Indexes

| Name | Type | Unique | Columns |
|---|---|---|---|
| PK__erp_righ__3213E83F15E3CFAF | CLUSTERED (PK) | True | id |
| UQ__erp_righ__26A006E214405B8B | NONCLUSTERED | True | right_id |

## Sample rows (up to 5; secret-like columns masked)

| id | right_id | print_right | approve_right | updated_by | updated_at | pdf_right | excel_right |
|---|---|---|---|---|---|---|---|
| 1 | 9 | N | N | training-setup | 11/30/2026 15:49:30 +00:00 | N | N |
| 2 | 10 | N | N | training-setup | 11/30/2026 15:49:30 +00:00 | N | N |
| 3 | 11 | N | N | training-setup | 11/30/2026 15:49:30 +00:00 | N | N |
| 4 | 12 | N | N | training-setup | 11/30/2026 15:49:30 +00:00 | N | N |
| 5 | 13 | Y | N | training-setup | 11/30/2026 15:49:30 +00:00 | Y | N |
