# Stock

Rows: 30. Key: heap / no PK.

## Columns

| # | Column | Type | Null | Identity | Default |
|---|---|---|---|---|---|
| 1 | ITEM_CODE | varchar(15) | no |  |  |
| 2 | ITEM_IDNT | varchar(10) | no |  |  |
| 3 | OP_BALANCE | numeric(18,3) | yes |  | `((0))` |
| 4 | TOT_ISSUE | numeric(18,3) | yes |  | `((0))` |
| 5 | TOT_RECEIPT | numeric(18,3) | yes |  | `((0))` |
| 6 | TOT_ADJUST | numeric(18,3) | yes |  | `((0))` |
| 7 | TOT_RESERVED | numeric(18,3) | yes |  | `((0))` |
| 8 | P_WT_AVG_RATE | numeric(18,3) | yes |  | `((0))` |
| 9 | C_WT_AVG_RATE | numeric(18,3) | yes |  | `((0))` |
| 10 | PERIOD | varchar(7) | no |  |  |
| 11 | UOM | varchar(3) | yes |  |  |
| 12 | CURRWT_AVG_PRICE | numeric(18,3) | yes |  | `((0))` |
| 13 | LASTPUR_PRICE | numeric(18,3) | yes |  | `((0))` |
| 14 | TOT_REJECT | numeric(18,3) | yes |  | `((0))` |
| 15 | profcen_cd | varchar(3) | no |  |  |
| 16 | receipt_date | datetime | yes |  |  |
| 17 | issue_date | datetime | yes |  |  |
| 18 | close_bal | numeric(18,3) | yes |  | `((0))` |
| 19 | TOT_ADJ_ISS | numeric(18,3) | yes |  | `((0))` |
| 20 | line_rej | numeric(18,3) | yes |  | `((0))` |
| 21 | Line_rej_issue | numeric(18,3) | yes |  | `((0))` |
| 22 | returned | numeric(18,3) | yes |  | `((0))` |
| 23 | kanbanno | varchar(20) | yes |  |  |
| 24 | Heat_Code | varchar(10) | yes |  |  |

## Indexes

| Name | Type | Unique | Columns |
|---|---|---|---|
| IX_Stock_item | NONCLUSTERED | False | ITEM_CODE, ITEM_IDNT, profcen_cd, PERIOD |

## Sample rows (up to 5; secret-like columns masked)

| ITEM_CODE | ITEM_IDNT | OP_BALANCE | TOT_ISSUE | TOT_RECEIPT | TOT_ADJUST | TOT_RESERVED | P_WT_AVG_RATE | C_WT_AVG_RATE | PERIOD | UOM | CURRWT_AVG_PRICE | LASTPUR_PRICE | TOT_REJECT | profcen_cd | receipt_date | issue_date | close_bal | TOT_ADJ_ISS | line_rej | Line_rej_issue | returned | kanbanno | Heat_Code |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| RMGEN0001 | 0 | 400.000 | 0.000 | 100.000 | 0.000 | 0.000 | 0.000 | 78.000 | 04/2025 | KGS | 0.000 | 78.000 | 0.000 | 1 | 2026-11-30 00.00.00 | NULL | 500.000 | 0.000 | 0.000 | 0.000 | 0.000 | - | . |
| RMGEN0002 | 0 | 450.000 | 0.000 | 125.000 | 0.000 | 0.000 | 0.000 | 96.000 | 04/2025 | KGS | 0.000 | 96.000 | 0.000 | 1 | 2026-11-30 00.00.00 | NULL | 575.000 | 0.000 | 0.000 | 0.000 | 0.000 | - | . |
| RMGEN0003 | 0 | 500.000 | 0.000 | 150.000 | 0.000 | 0.000 | 0.000 | 72.000 | 04/2025 | KGS | 0.000 | 72.000 | 0.000 | 1 | 2026-11-30 00.00.00 | NULL | 650.000 | 0.000 | 0.000 | 0.000 | 0.000 | - | . |
| RMGEN0004 | 0 | 550.000 | 0.000 | 175.000 | 0.000 | 0.000 | 0.000 | 64.000 | 04/2025 | KGS | 0.000 | 64.000 | 0.000 | 1 | 2026-11-30 00.00.00 | NULL | 725.000 | 0.000 | 0.000 | 0.000 | 0.000 | - | . |
| RMGEN0005 | 0 | 600.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 118.000 | 04/2025 | KGS | 0.000 | 0.000 | 0.000 | 1 | NULL | NULL | 600.000 | 0.000 | 0.000 | 0.000 | 0.000 | - | . |
