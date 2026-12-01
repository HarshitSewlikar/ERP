# Custpo_det

Rows: 23. Key: heap / no PK.

## Columns

| # | Column | Type | Null | Identity | Default |
|---|---|---|---|---|---|
| 1 | PO_ID | nvarchar(8) | no |  |  |
| 2 | PO_ID_DT | datetime | no |  |  |
| 3 | QUOT_NO | nvarchar(8) | yes |  |  |
| 4 | QUOT_DT | datetime | yes |  |  |
| 5 | ITEM_NAME | varchar(280) | yes |  |  |
| 6 | ITEM_CODE | nvarchar(15) | no |  |  |
| 7 | QUANTITY | float | yes |  |  |
| 8 | RATE | numeric(18,3) | yes |  |  |
| 9 | RATE_WEF | datetime | no |  |  |
| 10 | DISC_PER | float | yes |  |  |
| 11 | PC_CODE | nvarchar(3) | yes |  |  |
| 12 | DISPATCH_QTY | float | yes |  | `((0))` |
| 13 | CUST_ITEM_CODE | nvarchar(50) | yes |  |  |
| 14 | CURR_CODE | nvarchar(6) | yes |  |  |
| 15 | UOM | nvarchar(3) | yes |  |  |
| 16 | TARIFF_CD | nvarchar(10) | no |  |  |
| 17 | TARIFF_DESC | varchar(250) | yes |  |  |
| 18 | enq_no | nvarchar(8) | yes |  |  |
| 19 | enq_dt | datetime | yes |  |  |
| 20 | sr_no | nvarchar(3) | yes |  |  |
| 21 | open_oa | nvarchar(1) | no |  |  |
| 22 | oa_type | nvarchar(10) | yes |  |  |
| 23 | profcen_cd | nvarchar(3) | no |  |  |
| 24 | po_amd_no | nvarchar(15) | no |  |  |
| 25 | po_amd_date | datetime | yes |  |  |
| 26 | ul_location | nvarchar(15) | yes |  |  |
| 27 | INVOICE_NO | nvarchar(8) | yes |  |  |
| 28 | INVOICE_DT | datetime | yes |  |  |
| 29 | POENTRY_DATE | datetime | yes |  |  |
| 30 | PREV_RATE | float | yes |  | `((0))` |
| 31 | deg_issue_no | nvarchar(5) | yes |  |  |
| 32 | rate_diff_qty | float | yes |  | `((0))` |
| 33 | cumm_disp_qty | float | yes |  | `((0))` |
| 34 | approve_flag | nvarchar(1) | yes |  |  |
| 35 | approve_by | nvarchar(25) | yes |  |  |
| 36 | approve_date | datetime | yes |  |  |
| 37 | OP_CODE | nvarchar(5) | yes |  |  |
| 38 | amend_res | nvarchar(30) | yes |  |  |
| 39 | delivery_dt | datetime | yes |  |  |
| 40 | pkt_Fwd | float | yes |  | `((0))` |
| 41 | Last_Inv_dt | datetime | yes |  |  |
| 42 | HSN_Code | varchar(20) | yes |  |  |
| 43 | GIN_Qty | float | no |  | `((0))` |

## Indexes

| Name | Type | Unique | Columns |
|---|---|---|---|
| IX_Custpo_det_po | NONCLUSTERED | False | PO_ID, PO_ID_DT, ITEM_CODE, profcen_cd |

## Sample rows (up to 5; secret-like columns masked)

| PO_ID | PO_ID_DT | QUOT_NO | QUOT_DT | ITEM_NAME | ITEM_CODE | QUANTITY | RATE | RATE_WEF | DISC_PER | PC_CODE | DISPATCH_QTY | CUST_ITEM_CODE | CURR_CODE | UOM | TARIFF_CD | TARIFF_DESC | enq_no | enq_dt | sr_no | open_oa | oa_type | profcen_cd | po_amd_no | po_amd_date | ul_location | INVOICE_NO | INVOICE_DT | POENTRY_DATE | PREV_RATE | deg_issue_no | rate_diff_qty | cumm_disp_qty | approve_flag | approve_by | approve_date | OP_CODE | amend_res | delivery_dt | pkt_Fwd | Last_Inv_dt | HSN_Code | GIN_Qty |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 250001 | 2026-03-03 00.00.00 | 0 | NULL | CRANKSHAFT FLANGE | FPGEN0001 | 200 | 420.000 | 2026-03-03 00.00.00 | 0 | N | 40 |  | INR | NOS | 84879000 | PARTS OF MACHINERY |  | NULL | 1 | N | EXCISE | 1 | 0 | NULL |  | NULL | NULL | 2026-03-03 00.00.00 | 420 | . | 0 | 0 | NULL | NULL | NULL | - | NULL | 2026-03-17 00.00.00 | 0 | 2026-03-05 00.00.00 | NULL | 0 |
| 250002 | 2026-03-05 00.00.00 | 0 | NULL | GEAR BLANK 48T | FPGEN0002 | 200 | 365.000 | 2026-03-05 00.00.00 | 0 | N | 45 |  | INR | NOS | 84879000 | PARTS OF MACHINERY |  | NULL | 1 | N | EXCISE | 1 | 0 | NULL |  | NULL | NULL | 2026-03-05 00.00.00 | 365 | . | 0 | 0 | NULL | NULL | NULL | - | NULL | 2026-03-19 00.00.00 | 0 | 2026-03-07 00.00.00 | NULL | 0 |
| 250003 | 2026-03-07 00.00.00 | 0 | NULL | AXLE SHAFT LH | FPGEN0003 | 200 | 980.000 | 2026-03-07 00.00.00 | 0 | N | 50 |  | INR | NOS | 84879000 | PARTS OF MACHINERY |  | NULL | 1 | N | EXCISE | 1 | 0 | NULL |  | NULL | NULL | 2026-03-07 00.00.00 | 980 | . | 0 | 0 | NULL | NULL | NULL | - | NULL | 2026-03-21 00.00.00 | 0 | 2026-03-09 00.00.00 | NULL | 0 |
| 250004 | 2026-03-09 00.00.00 | 0 | NULL | AXLE SHAFT RH | FPGEN0004 | 200 | 980.000 | 2026-03-09 00.00.00 | 0 | N | 55 |  | INR | NOS | 84879000 | PARTS OF MACHINERY |  | NULL | 1 | N | EXCISE | 1 | 0 | NULL |  | NULL | NULL | 2026-03-09 00.00.00 | 980 | . | 0 | 0 | NULL | NULL | NULL | - | NULL | 2026-03-23 00.00.00 | 0 | 2026-03-11 00.00.00 | NULL | 0 |
| 260001 | 2026-11-03 00.00.00 | 0 | NULL | CRANKSHAFT FLANGE | FPGEN0001 | 200 | 420.000 | 2026-11-03 00.00.00 | 0 | N | 40 |  | INR | NOS | 84879000 | PARTS OF MACHINERY |  | NULL | 1 | N | EXCISE | 1 | 0 | NULL |  | NULL | NULL | 2026-11-03 00.00.00 | 420 | . | 0 | 0 | NULL | NULL | NULL | - | NULL | 2026-11-17 00.00.00 | 0 | 2026-11-05 00.00.00 | NULL | 0 |
