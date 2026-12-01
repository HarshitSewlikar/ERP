# WorkInProcessMaster

Rows: 40. Key: PK (Item_code, Dept_Code, Item_Idnt, Period, profcen_cd, BATCH_NO, kanbanno).

## Columns

| # | Column | Type | Null | Identity | Default |
|---|---|---|---|---|---|
| 1 | Item_code | nvarchar(15) | no |  |  |
| 2 | Dept_Code | nvarchar(3) | no |  |  |
| 3 | Item_Idnt | nvarchar(10) | no |  |  |
| 4 | OP_BALANCE | float | yes |  | `((0))` |
| 5 | Issue | float | yes |  | `((0))` |
| 6 | Receipt | float | yes |  | `((0))` |
| 7 | Adjust_Qty | float | yes |  | `((0))` |
| 8 | Period | nvarchar(7) | no |  |  |
| 9 | UOM | nvarchar(3) | no |  |  |
| 10 | profcen_cd | nvarchar(3) | no |  |  |
| 11 | issue_date | datetime | yes |  |  |
| 12 | close_bal | float | yes |  | `((0))` |
| 13 | BURNT_TOT | float | yes |  | `((0))` |
| 14 | receipt_date | datetime | yes |  |  |
| 15 | line_rej | float | yes |  | `((0))` |
| 16 | BATCH_NO | nvarchar(10) | no |  |  |
| 17 | Line_rej_issue | float | yes |  | `((0))` |
| 18 | SR_NO | nvarchar(255) | yes |  |  |
| 19 | temp_issue | float | yes |  |  |
| 20 | kanbanno | nvarchar(20) | no |  | `('-')` |
| 21 | ht_charge_flag | nvarchar(1) | yes |  |  |
| 22 | priority | nvarchar(1) | yes |  |  |

## Indexes

| Name | Type | Unique | Columns |
|---|---|---|---|
| PK_WorkInProcessMaster | CLUSTERED (PK) | True | Item_code, Dept_Code, Item_Idnt, Period, profcen_cd, BATCH_NO, kanbanno |

## Sample rows (up to 5; secret-like columns masked)

| Item_code | Dept_Code | Item_Idnt | OP_BALANCE | Issue | Receipt | Adjust_Qty | Period | UOM | profcen_cd | issue_date | close_bal | BURNT_TOT | receipt_date | line_rej | BATCH_NO | Line_rej_issue | SR_NO | temp_issue | kanbanno | ht_charge_flag | priority |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| FPGEN0001 | 13 | 17 | 1000 | 40 | 0 | 0 | 04/2025 | NOS | 1 | 2026-03-05 00.00.00 | 960 | 0 | NULL | 0 | . | 0 | NULL | NULL | - | NULL | NULL |
| FPGEN0001 | 13 | 17 | 960 | 40 | 0 | 0 | 04/2026 | NOS | 1 | 2026-11-05 00.00.00 | 0 | 0 | NULL | 0 | . | 0 | . | 0 | - | N | N |
| FPGEN0001 | 13 | 17 | 1000 | 40 | 0 | 0 | 04/2026 | NOS | 2 | 2026-11-05 00.00.00 | 0 | 0 | NULL | 0 | . | 0 | NULL | NULL | - | NULL | NULL |
| FPGEN0001 | 21 | 20 | 120 | 0 | 0 | -6 | 04/2025 | NOS | 1 | NULL | 114 | 0 | NULL | 0 | . | 0 | . | 0 | - | N | N |
| FPGEN0001 | 21 | 20 | 114 | 0 | 0 | -5 | 04/2026 | NOS | 1 | NULL | 0 | 0 | NULL | 0 | . | 0 | . | 0 | - | N | N |
