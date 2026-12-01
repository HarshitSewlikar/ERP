# docsr_material

Rows: 12. Key: heap / no PK.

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
| 8 | DOC_DATE | datetime | yes |  |  |
| 9 | profcen_cd | nvarchar(3) | no |  |  |

## Indexes

None.

## Sample rows (up to 5; secret-like columns masked)

| DOCUMENT | DOC_TYPE | PERIOD | START_NO | LAST_NO | iso_no | revno | DOC_DATE | profcen_cd |
|---|---|---|---|---|---|---|---|---|
| POS | RM | 04/2025 | S2500001 | S2500004 | NULL | NULL | NULL | 1 |
| GIN | RAW MATERIAL | 04/2025 | RM250001 | RM250004 | NULL | NULL | NULL | 1 |
| DPO | NON | 04/2025 | D0001 | D0004 | NULL | NULL | NULL | 1 |
| ADJUST | NON | 04/2025 | 25000001 | 25000001 | NULL | NULL | NULL | 1 |
| POS | RM | 04/2026 | S2600001 | S2600011 | NULL | NULL | NULL | 1 |
