# material_para

Rows: 2. Key: heap / no PK.

## Columns

| # | Column | Type | Null | Identity | Default |
|---|---|---|---|---|---|
| 1 | profCen_cd | nvarchar(3) | yes |  |  |
| 2 | po_Trans | nvarchar(50) | yes |  |  |
| 3 | inspection_path | nvarchar(200) | yes |  |  |
| 4 | jc_pwd | nvarchar(10) | yes |  |  |
| 5 | underinsp_issue | nvarchar(1) | yes |  |  |
| 6 | CHKSTOCK | nvarchar(1) | yes |  |  |
| 7 | mat_issue_manual | nvarchar(1) | yes |  |  |
| 8 | excise_auto_flag | nvarchar(1) | yes |  | `('N')` |
| 9 | stockldg_Inspdate_Flag | nvarchar(1) | yes |  |  |
| 10 | VendorChallan_Barcode | nvarchar(1) | yes |  |  |
| 11 | AutoGateInNo | nvarchar(1) | yes |  |  |
| 12 | PO_AutoRate | nvarchar(1) | no |  | `('')` |
| 13 | Curr_Rate | nvarchar(1) | no |  | `('N')` |
| 14 | AllowLineRejection | varchar(1) | no |  | `('N')` |
| 15 | TDS_Per | float | yes |  | `((0))` |
| 16 | TDS_Appl_Amt | float | yes |  |  |
| 17 | TDS_Acc_no | varchar(6) | yes |  |  |
| 18 | TDS_SV_Flag | varchar(1) | no |  | `('Y')` |
| 19 | Auto_Rej_Invoice | varchar(1) | no |  | `('N')` |
| 20 | Sch_HeatCode | varchar(1) | no |  | `('')` |
| 21 | NoCustStockFifo | varchar(1) | no |  | `('N')` |
| 22 | WIP_Dummy_Lock | varchar(1) | no |  | `('N')` |
| 23 | evchal_Path | varchar(200) | no |  | `('')` |
| 24 | CO_AutoGIN | varchar(1) | yes |  |  |

## Indexes

None.

## Sample rows (up to 5; secret-like columns masked)

| profCen_cd | po_Trans | inspection_path | jc_pwd | underinsp_issue | CHKSTOCK | mat_issue_manual | excise_auto_flag | stockldg_Inspdate_Flag | VendorChallan_Barcode | AutoGateInNo | PO_AutoRate | Curr_Rate | AllowLineRejection | TDS_Per | TDS_Appl_Amt | TDS_Acc_no | TDS_SV_Flag | Auto_Rej_Invoice | Sch_HeatCode | NoCustStockFifo | WIP_Dummy_Lock | evchal_Path | CO_AutoGIN |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Y | NULL | NULL | N | Y | Y | N | N | Y | N |  | N | N | 0 | NULL | NULL | Y | N |  | N | Y |  |  |
| 2 | Y | NULL | NULL | N | Y | Y | N | N | Y | N |  | N | N | 0 | NULL | NULL | Y | N |  | N | Y |  |  |
