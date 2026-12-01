# docsr_sales

Rows: 9. Key: heap / no PK.

## Columns

| # | Column | Type | Null | Identity | Default |
|---|---|---|---|---|---|
| 1 | DOCUMENT | nvarchar(11) | no |  |  |
| 2 | DOC_TYPE | nvarchar(50) | no |  |  |
| 3 | PERIOD | nvarchar(7) | no |  |  |
| 4 | START_NO | nvarchar(8) | yes |  |  |
| 5 | LAST_NO | nvarchar(8) | yes |  |  |
| 6 | iso_no | nvarchar(15) | yes |  |  |
| 7 | revno | nvarchar(5) | yes |  |  |
| 8 | DOC_DATE | datetime | yes |  |  |
| 9 | profcen_cd | nvarchar(3) | no |  |  |

## Indexes

None.

## Sample rows (up to 5; secret-like columns masked)

| DOCUMENT | DOC_TYPE | PERIOD | START_NO | LAST_NO | iso_no | revno | DOC_DATE | profcen_cd |
|---|---|---|---|---|---|---|---|---|
| POLOG | EXCISE | 04/2025 | 1 | 250004 | NULL | NULL | NULL | 1 |
| EXCISE | COMMON | 04/2025 | 1 | 2500004 | NULL | NULL | NULL | 1 |
| PEXCISE | COMMON | 04/2025 | 1 | 2500004 | NULL | NULL | NULL | 1 |
| POLOG | EXCISE | 04/2026 | 1 | 260013 | NULL | NULL | NULL | 1 |
| EXCISE | COMMON | 04/2026 | 1 | 2600013 | NULL | NULL | NULL | 1 |
