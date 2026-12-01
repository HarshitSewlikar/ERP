# PARAMETER

Rows: 1. Key: heap / no PK.

## Columns

| # | Column | Type | Null | Identity | Default |
|---|---|---|---|---|---|
| 1 | COUNTRY | nvarchar(20) | yes |  |  |
| 2 | LPC_CODE | int | yes |  |  |
| 3 | LPROFCEN_CD | int | yes |  |  |
| 4 | LPROJ_CODE | int | yes |  |  |
| 5 | LDEPT_CODE | int | yes |  |  |
| 6 | SDEPT_CODE | int | yes |  |  |
| 7 | LOP_CODE | int | yes |  |  |
| 8 | LSTAX_CODE | int | yes |  |  |
| 9 | LETAX_CODE | int | yes |  |  |
| 10 | INDUS_TYPE | nvarchar(25) | yes |  |  |
| 11 | STATE | nvarchar(30) | yes |  |  |
| 12 | COMPANY | nvarchar(50) | yes |  |  |
| 13 | LOTAX_CODE | int | yes |  |  |
| 14 | PROFCEN_CD | nvarchar(3) | yes |  |  |
| 15 | MAX_PAYCOND | int | yes |  |  |
| 16 | MAX_AMMEND | int | yes |  |  |
| 17 | ADD1 | nvarchar(60) | yes |  |  |
| 18 | ADD2 | nvarchar(20) | yes |  |  |
| 19 | CITY | nvarchar(20) | yes |  |  |
| 20 | PIN | nvarchar(10) | yes |  |  |
| 21 | PHONE | nvarchar(15) | yes |  |  |
| 22 | FAX | nvarchar(10) | yes |  |  |
| 23 | EMAIL | nvarchar(50) | yes |  |  |
| 24 | start_dt | datetime | yes |  |  |
| 25 | end_dt | datetime | yes |  |  |
| 26 | pf_acc_no | nvarchar(15) | yes |  |  |
| 27 | pan_no | nvarchar(15) | yes |  |  |
| 28 | tan_no | nvarchar(15) | yes |  |  |
| 29 | oa_inv_amt | nvarchar(1) | yes |  |  |
| 30 | gross_wt | float | yes |  |  |
| 31 | itemno_width | smallint | yes |  | `((0))` |
| 32 | multiprofcen | nvarchar(1) | yes |  |  |
| 33 | commissionrate | nvarchar(20) | yes |  |  |
| 34 | Division | nvarchar(20) | yes |  |  |
| 35 | Range | nvarchar(20) | yes |  |  |
| 36 | ECCNo | nvarchar(20) | yes |  |  |
| 37 | PLANo | nvarchar(20) | yes |  |  |
| 38 | PFNo | nvarchar(20) | yes |  |  |
| 39 | MSTNo | nvarchar(20) | yes |  |  |
| 40 | MSTDate | datetime | yes |  |  |
| 41 | CSTNo | nvarchar(20) | yes |  |  |
| 42 | CSTDate | datetime | yes |  |  |
| 43 | FixedAsset | nvarchar(20) | yes |  |  |
| 44 | pslip_invoice | nvarchar(1) | yes |  |  |
| 45 | rejection_series | nvarchar(1) | yes |  |  |
| 46 | CENVAT_COMPULSORY | nvarchar(1) | yes |  |  |
| 47 | inv_item_nos | smallint | yes |  | `((0))` |
| 48 | manual_or_auto | nvarchar(1) | yes |  |  |
| 49 | gross_days | float | yes |  | `((0))` |
| 50 | transfer_wip | nvarchar(6) | yes |  |  |
| 51 | CurrentLiability | nvarchar(6) | yes |  |  |
| 52 | TRANSFER_TO_FA | nvarchar(1) | yes |  |  |
| 53 | EXTRAPVBOOK | nvarchar(1) | yes |  |  |
| 54 | wono_auto | nvarchar(1) | yes |  |  |
| 55 | pricelist_change | nvarchar(1) | yes |  |  |
| 56 | pricelist_change_para | nvarchar(50) | yes |  |  |
| 57 | grosswt | float | yes |  | `((0))` |
| 58 | trans_flag | nvarchar(1) | yes |  |  |
| 59 | inv_round | nvarchar(1) | yes |  |  |
| 60 | ct3_auto | nvarchar(1) | yes |  |  |
| 61 | inspection_report | nvarchar(1) | yes |  |  |
| 62 | gin_trip | nvarchar(1) | yes |  |  |
| 63 | Multi_Copy | nvarchar(1) | yes |  |  |
| 64 | inv_authentication | nvarchar(1) | yes |  |  |
| 65 | Exc_Tax_Round | nvarchar(1) | yes |  |  |
| 66 | duplicate_custpo | nvarchar(1) | yes |  |  |
| 67 | CurrentAsset | nvarchar(6) | yes |  |  |
| 68 | discount_digit | int | yes |  | `((0))` |
| 69 | Allow_camera | nvarchar(1) | yes |  |  |
| 70 | PO_LOCK | nvarchar(1) | yes |  |  |
| 71 | ProdAutoEntryFlag | nvarchar(1) | yes |  |  |
| 72 | OA_Approval | nvarchar(1) | no |  |  |
| 73 | IsKitchen | nvarchar(1) | no |  | `('N')` |
| 74 | EwayAllowChars | varchar(30) | yes |  |  |
| 75 | ServiceHSN | varchar(10) | yes |  |  |
| 76 | AutoPVNarration | varchar(1) | yes |  |  |

## Indexes

None.

## Sample rows (up to 5; secret-like columns masked)

| COUNTRY | LPC_CODE | LPROFCEN_CD | LPROJ_CODE | LDEPT_CODE | SDEPT_CODE | LOP_CODE | LSTAX_CODE | LETAX_CODE | INDUS_TYPE | STATE | COMPANY | LOTAX_CODE | PROFCEN_CD | MAX_PAYCOND | MAX_AMMEND | ADD1 | ADD2 | CITY | PIN | PHONE | FAX | EMAIL | start_dt | end_dt | pf_acc_no | pan_no | tan_no | oa_inv_amt | gross_wt | itemno_width | multiprofcen | commissionrate | Division | Range | ECCNo | PLANo | PFNo | MSTNo | MSTDate | CSTNo | CSTDate | FixedAsset | pslip_invoice | rejection_series | CENVAT_COMPULSORY | inv_item_nos | manual_or_auto | gross_days | transfer_wip | CurrentLiability | TRANSFER_TO_FA | EXTRAPVBOOK | wono_auto | pricelist_change | pricelist_change_para | grosswt | trans_flag | inv_round | ct3_auto | inspection_report | gin_trip | Multi_Copy | inv_authentication | Exc_Tax_Round | duplicate_custpo | CurrentAsset | discount_digit | Allow_camera | PO_LOCK | ProdAutoEntryFlag | OA_Approval | IsKitchen | EwayAllowChars | ServiceHSN | AutoPVNarration |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| INDIA | 1 | 1 | 5 | 0 | 1 | 29 | 25 | 0 | Manu | MAHARASHTRA | Demo Engineering Pvt Ltd | 18 | 1 | 10 | NULL | Plot 12, MIDC Bhosari | Pune | Pune | 411026 | 020-27000000 | NULL | accounts@demo-engineering.example | 2026-04-01 00.00.00 | 2027-03-31 00.00.00 | N | AAGCD0001A | PNED00001D | N | 0 | 4 | Y | NULL | NULL | NULL | NULL | NULL | NULL | NULL | NULL | NULL | NULL | NULL | Y | Y | Y | 50 | N | 0 | NULL | NULL | N | N | Y | NULL | NULL | 0 | N | Y | N | N | N | N | Y | N | N | NULL | 2 | Y | Y | Y | N | N | _,-.` | 998898 | Y |
