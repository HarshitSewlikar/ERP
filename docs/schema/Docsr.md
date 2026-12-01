# Docsr

Rows: 9. Key: heap / no PK.

## Columns

| # | Column | Type | Null | Identity | Default |
|---|---|---|---|---|---|
| 1 | DOCUMENT | nvarchar(10) | no |  |  |
| 2 | DOC_TYPE | nvarchar(50) | no |  |  |
| 3 | PERIOD | nvarchar(7) | no |  |  |
| 4 | START_NO | nvarchar(8) | yes |  |  |
| 5 | LAST_NO | nvarchar(8) | yes |  |  |
| 6 | iso_no | nvarchar(15) | yes |  |  |
| 7 | revno | nvarchar(5) | yes |  |  |
| 8 | doc_date | datetime | yes |  |  |
| 9 | profcen_cd | nvarchar(3) | no |  |  |

## Indexes

None.

## Sample rows (up to 5; secret-like columns masked)

| DOCUMENT | DOC_TYPE | PERIOD | START_NO | LAST_NO | iso_no | revno | doc_date | profcen_cd |
|---|---|---|---|---|---|---|---|---|
| PURVOU | PV | 03/2026 | 1 | 4 | NULL | NULL | NULL | 1 |
| PAYVOU | NON | 03/2026 | 1 | 0 | NULL | NULL | NULL | 1 |
| RECVOU | NON | 03/2026 | 1 | 0 | NULL | NULL | NULL | 1 |
| PURVOU | PV | 11/2026 | 1 | 10 | NULL | NULL | NULL | 1 |
| PAYVOU | NON | 11/2026 | 1 | 5 | NULL | NULL | NULL | 1 |
