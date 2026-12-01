# Custpo_hed

Rows: 23. Key: heap / no PK.

## Columns

| # | Column | Type | Null | Identity | Default |
|---|---|---|---|---|---|
| 1 | CUST_CODE | nvarchar(4) | no |  |  |
| 2 | PO_ID | nvarchar(8) | no |  |  |
| 3 | PO_ID_DT | datetime | no |  |  |
| 4 | PO_NO | varchar(40) | yes |  |  |
| 5 | PO_DT | datetime | yes |  |  |
| 6 | PO_AMD_NO | nvarchar(15) | yes |  |  |
| 7 | PO_AMD_DT | datetime | yes |  |  |
| 8 | PO_VALID | datetime | yes |  |  |
| 9 | TRANSPORT | nvarchar(1) | yes |  |  |
| 10 | OCTROI | nvarchar(1) | yes |  |  |
| 11 | DISC_PER | float | yes |  |  |
| 12 | REMARK | nvarchar(50) | yes |  |  |
| 13 | REMARK1 | nvarchar(50) | yes |  |  |
| 14 | EMP_NO | nvarchar(5) | yes |  |  |
| 15 | suppl_cond | nvarchar(50) | yes |  |  |
| 16 | insurance | nvarchar(1) | yes |  |  |
| 17 | oa_type | nvarchar(10) | yes |  |  |
| 18 | profcen_cd | nvarchar(3) | no |  |  |
| 19 | user_name | nvarchar(15) | yes |  |  |
| 20 | Deli_Terms | nvarchar(50) | yes |  |  |
| 21 | CURR_CODE | nvarchar(6) | yes |  |  |
| 22 | form_no | nvarchar(10) | yes |  |  |
| 23 | form_type | nvarchar(10) | yes |  |  |
| 24 | form_date | datetime | yes |  |  |
| 25 | adv_amt | float | yes |  | `((0))` |
| 26 | Packing_flag | nvarchar(1) | yes |  |  |
| 27 | Packing_amt | float | yes |  | `((0))` |
| 28 | Packing_per | float | yes |  | `((0))` |
| 29 | ct3_valid_dt | datetime | yes |  |  |
| 30 | po_det1 | nvarchar(50) | yes |  |  |
| 31 | po_det2 | nvarchar(50) | yes |  |  |
| 32 | Pay_Details | ntext | yes |  |  |
| 33 | OA_Type_Addl | nvarchar(2) | no |  | `('')` |
| 34 | Our_Code | varchar(15) | yes |  | `('')` |

## Indexes

None.

## Sample rows (up to 5; secret-like columns masked)

| CUST_CODE | PO_ID | PO_ID_DT | PO_NO | PO_DT | PO_AMD_NO | PO_AMD_DT | PO_VALID | TRANSPORT | OCTROI | DISC_PER | REMARK | REMARK1 | EMP_NO | suppl_cond | insurance | oa_type | profcen_cd | user_name | Deli_Terms | CURR_CODE | form_no | form_type | form_date | adv_amt | Packing_flag | Packing_amt | Packing_per | ct3_valid_dt | po_det1 | po_det2 | Pay_Details | OA_Type_Addl | Our_Code |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| W001 | 250001 | 2026-03-03 00.00.00 | CPO-PY-001 | 2026-03-03 00.00.00 |  | NULL | 2026-03-31 00.00.00 | N | N | 0 |  |  | 1001 |  | N | EXCISE | 1 | demo.user |  | INR |  |  | NULL | 0 | N | 0 | 0 | NULL |  |  |  | MF |  |
| C001 | 250002 | 2026-03-05 00.00.00 | CPO-PY-002 | 2026-03-05 00.00.00 |  | NULL | 2026-03-31 00.00.00 | N | N | 0 |  |  | 1001 |  | N | EXCISE | 1 | demo.user |  | INR |  |  | NULL | 0 | N | 0 | 0 | NULL |  |  |  | MF |  |
| R001 | 250003 | 2026-03-07 00.00.00 | CPO-PY-003 | 2026-03-07 00.00.00 |  | NULL | 2026-03-31 00.00.00 | N | N | 0 |  |  | 1001 |  | N | EXCISE | 1 | demo.user |  | INR |  |  | NULL | 0 | N | 0 | 0 | NULL |  |  |  | MF |  |
| N001 | 250004 | 2026-03-09 00.00.00 | CPO-PY-004 | 2026-03-09 00.00.00 |  | NULL | 2026-03-31 00.00.00 | N | N | 0 |  |  | 1001 |  | N | EXCISE | 1 | demo.user |  | INR |  |  | NULL | 0 | N | 0 | 0 | NULL |  |  |  | MF |  |
| W001 | 260001 | 2026-11-03 00.00.00 | CPO-001 | 2026-11-03 00.00.00 |  | NULL | 2027-03-31 00.00.00 | N | N | 0 |  |  | 1001 |  | N | EXCISE | 1 | demo.user |  | INR |  |  | NULL | 0 | N | 0 | 0 | NULL |  |  |  | MF |  |
