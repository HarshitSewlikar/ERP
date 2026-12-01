# INVOICE_HED

Rows: 23. Key: PK (INV_DT, INV_NO, INV_TYPE, SALES_TYPE, profcen_cd).

## Columns

| # | Column | Type | Null | Identity | Default |
|---|---|---|---|---|---|
| 1 | INV_TYPE | varchar(15) | no |  |  |
| 2 | SALES_TYPE | varchar(15) | no |  |  |
| 3 | INV_NO | varchar(8) | no |  |  |
| 4 | INV_DT | datetime | no |  |  |
| 5 | PO_DT | datetime | yes |  |  |
| 6 | CUST_CODE | varchar(4) | no |  |  |
| 7 | CONSIN_NAME | varchar(70) | yes |  |  |
| 8 | CONSIN_ADD1 | varchar(150) | yes |  |  |
| 9 | CONSIN_ADD2 | varchar(150) | yes |  |  |
| 10 | CONSIN_CITY | varchar(20) | yes |  |  |
| 11 | CONSIN_PIN | varchar(10) | yes |  |  |
| 12 | CONSIN_COUNTRY | varchar(20) | yes |  |  |
| 13 | CONSIN_STATE | varchar(25) | yes |  |  |
| 14 | CONSIN_TEL | varchar(15) | yes |  |  |
| 15 | TRANSPORTER_CODE | varchar(4) | yes |  |  |
| 16 | TRANSPORT_AMT | float | yes |  |  |
| 17 | VEHICLE_NO | varchar(15) | yes |  |  |
| 18 | DELEVERY_BY | varchar(15) | yes |  |  |
| 19 | TARIFF_CODE | varchar(10) | yes |  |  |
| 20 | TRANSPORT | varchar(1) | yes |  |  |
| 21 | 57F3_NO | varchar(15) | yes |  |  |
| 22 | 57F3_DT | datetime | yes |  |  |
| 23 | D3_NO | varchar(20) | yes |  |  |
| 24 | D3_DT | datetime | yes |  |  |
| 25 | OCTROI | varchar(1) | yes |  |  |
| 26 | DISC_PER | float | yes |  |  |
| 27 | DISC_AMT | float | yes |  |  |
| 28 | TOTAL_AMT | float | yes |  |  |
| 29 | NET_AMT | float | yes |  |  |
| 30 | PLA_NO | float | yes |  | `((0))` |
| 31 | PLA_AMT | float | yes |  |  |
| 32 | REMOVAL_DT | datetime | yes |  |  |
| 33 | REMOVAL_TIME | datetime | yes |  |  |
| 34 | EMP_NO | varchar(5) | yes |  |  |
| 35 | REMARK | varchar(70) | yes |  |  |
| 36 | INTEREST_AMT | float | yes |  |  |
| 37 | PC_CODE | varchar(4) | yes |  |  |
| 38 | TRANS_MODE | varchar(15) | yes |  |  |
| 39 | PACK_AMT | float | yes |  |  |
| 40 | ISSUE_DATE | datetime | yes |  |  |
| 41 | ISSUE_TIME | datetime | yes |  |  |
| 42 | NATURE_REMOVAL | varchar(30) | yes |  |  |
| 43 | GC_NO | varchar(20) | yes |  |  |
| 44 | GC_DATE | datetime | yes |  |  |
| 45 | PACKING_DETAILS | varchar(70) | yes |  |  |
| 46 | INSPECTION_NO | varchar(30) | yes |  |  |
| 47 | LAB_NO | varchar(30) | yes |  |  |
| 48 | OLD_INV | varchar(8) | yes |  |  |
| 49 | OLD_INVDT | datetime | yes |  |  |
| 50 | AUTHORISED | float | yes |  | `((0))` |
| 51 | PRINT_FLG | varchar(1) | yes |  |  |
| 52 | PO_ID | varchar(8) | yes |  |  |
| 53 | insurance | varchar(1) | yes |  |  |
| 54 | user_name | varchar(15) | yes |  |  |
| 55 | profcen_cd | varchar(3) | no |  |  |
| 56 | PACKING_WT | float | yes |  | `((0))` |
| 57 | PO_NO | varchar(40) | yes |  |  |
| 58 | PO_NO_DT | datetime | yes |  |  |
| 59 | PO_AMD_NO | varchar(15) | yes |  |  |
| 60 | PO_AMD_DATE | datetime | yes |  |  |
| 61 | trip_no | smallint | yes |  |  |
| 62 | RATE_UOM | varchar(10) | yes |  |  |
| 63 | Other_charges | float | yes |  |  |
| 64 | AddExc_amt | float | yes |  | `((0))` |
| 65 | AddCess_Amt | float | yes |  | `((0))` |
| 66 | AddHCess_Amt | float | yes |  | `((0))` |
| 67 | Stax_Amt | float | yes |  | `((0))` |
| 68 | ack_flag | varchar(1) | yes |  | `('N')` |
| 69 | phy_print | varchar(1) | yes |  | `('N')` |
| 70 | LoadingSlipNo | varchar(50) | yes |  | `('N')` |
| 71 | LDate | datetime | yes |  |  |
| 72 | add_duty | float | yes |  | `((0))` |
| 73 | cvd | float | yes |  |  |
| 74 | cvd_cess | float | yes |  |  |
| 75 | cvd_hcess | float | yes |  | `((0))` |
| 76 | approve_flag | varchar(1) | yes |  |  |
| 77 | tot_Pallet | int | yes |  | `((0))` |
| 78 | tot_Boxes | int | yes |  | `((0))` |
| 79 | pallet_tot_wt | float | yes |  | `((0))` |
| 80 | less | float | yes |  | `((0))` |
| 81 | less_remark | varchar(100) | yes |  |  |
| 82 | Add_Amt | float | yes |  | `((0))` |
| 83 | Add_remark | varchar(100) | yes |  |  |
| 84 | form_type | varchar(10) | yes |  |  |
| 85 | material_cost | float | yes |  | `((0))` |
| 86 | barcode_inv | varchar(1) | yes |  |  |
| 87 | phy_print_date | datetime | yes |  |  |
| 88 | Are1_No | varchar(10) | yes |  |  |
| 89 | STAX_AMT_gst1 | float | yes |  |  |
| 90 | CONSIN_PROV_GST_ID | varchar(20) | yes |  |  |
| 91 | CONSIN_GST_NO | varchar(20) | yes |  |  |
| 92 | GSTR1_TYPE | varchar(10) | yes |  |  |
| 93 | CUST_STATE_CD | varchar(2) | yes |  |  |
| 94 | CONSIN_STATE_CD | varchar(2) | yes |  |  |
| 95 | asn_code | varchar(15) | yes |  |  |
| 96 | asn_date | datetime | yes |  |  |
| 97 | Org_Inv_No | varchar(15) | yes |  |  |
| 98 | Org_Inv_Dt | datetime | yes |  |  |
| 99 | TCS_Amt | float | no |  | `((0))` |

## Indexes

| Name | Type | Unique | Columns |
|---|---|---|---|
| PK_INVOICE_HED | CLUSTERED (PK) | True | INV_DT, INV_NO, INV_TYPE, SALES_TYPE, profcen_cd |

## Sample rows (up to 5; secret-like columns masked)

| INV_TYPE | SALES_TYPE | INV_NO | INV_DT | PO_DT | CUST_CODE | CONSIN_NAME | CONSIN_ADD1 | CONSIN_ADD2 | CONSIN_CITY | CONSIN_PIN | CONSIN_COUNTRY | CONSIN_STATE | CONSIN_TEL | TRANSPORTER_CODE | TRANSPORT_AMT | VEHICLE_NO | DELEVERY_BY | TARIFF_CODE | TRANSPORT | 57F3_NO | 57F3_DT | D3_NO | D3_DT | OCTROI | DISC_PER | DISC_AMT | TOTAL_AMT | NET_AMT | PLA_NO | PLA_AMT | REMOVAL_DT | REMOVAL_TIME | EMP_NO | REMARK | INTEREST_AMT | PC_CODE | TRANS_MODE | PACK_AMT | ISSUE_DATE | ISSUE_TIME | NATURE_REMOVAL | GC_NO | GC_DATE | PACKING_DETAILS | INSPECTION_NO | LAB_NO | OLD_INV | OLD_INVDT | AUTHORISED | PRINT_FLG | PO_ID | insurance | user_name | profcen_cd | PACKING_WT | PO_NO | PO_NO_DT | PO_AMD_NO | PO_AMD_DATE | trip_no | RATE_UOM | Other_charges | AddExc_amt | AddCess_Amt | AddHCess_Amt | Stax_Amt | ack_flag | phy_print | LoadingSlipNo | LDate | add_duty | cvd | cvd_cess | cvd_hcess | approve_flag | tot_Pallet | tot_Boxes | pallet_tot_wt | less | less_remark | Add_Amt | Add_remark | form_type | material_cost | barcode_inv | phy_print_date | Are1_No | STAX_AMT_gst1 | CONSIN_PROV_GST_ID | CONSIN_GST_NO | GSTR1_TYPE | CUST_STATE_CD | CONSIN_STATE_CD | asn_code | asn_date | Org_Inv_No | Org_Inv_Dt | TCS_Amt |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| EXCISE | REGULAR | 2500001 | 2026-03-05 00.00.00 | 2026-03-03 00.00.00 | W001 | Western Auto Components | Industrial Area |  | Pune |  | INDIA | MAHARASHTRA |  | NULL | 0 | MH12AB1234 | By Road | 84879000 | N | NULL | NULL |  | NULL | N | 0 | 0 | 16800 | 19824 | 0 | 0 | 2026-03-05 00.00.00 | 1899-12-30 21.33.00 | 1001 | Demo dispatch | NULL | NULL | NULL | 0 | 2026-03-05 00.00.00 | 1899-12-30 21.18.00 | Independent Buyer |  | NULL | Demo dispatch |  |  |  | NULL | 0 | Y | 250001 | N | demo.user | 1 | 0 | CPO-PY-001 | 2026-03-03 00.00.00 | 0 | NULL | 0 | NULL | 0 | 0 | 0 | 0 | 1512 | N | N |  | 2026-03-05 00.00.00 | 0 | 0 | 0 | 0 | NULL | 0 | 0 | 0 | 0 |  | 0 |  | NULL | 0 | N | NULL |  | 1512 | 27AAGCW2201A1Z5 | 27AAGCW2201A1Z5 |  | 27 | 27 | NULL | NULL | NULL | NULL | 0 |
| EXCISE | REGULAR | 2500002 | 2026-03-07 00.00.00 | 2026-03-05 00.00.00 | C001 | Chakan Motors | Industrial Area |  | Chakan |  | INDIA | MAHARASHTRA |  | NULL | 0 | MH12AB1234 | By Road | 84879000 | N | NULL | NULL |  | NULL | N | 0 | 0 | 16425 | 19381.5 | 0 | 0 | 2026-03-07 00.00.00 | 1899-12-30 21.33.00 | 1001 | Demo dispatch | NULL | NULL | NULL | 0 | 2026-03-07 00.00.00 | 1899-12-30 21.18.00 | Independent Buyer |  | NULL | Demo dispatch |  |  |  | NULL | 0 | Y | 250002 | N | demo.user | 1 | 0 | CPO-PY-002 | 2026-03-05 00.00.00 | 0 | NULL | 0 | NULL | 0 | 0 | 0 | 0 | 1478.25 | N | N |  | 2026-03-07 00.00.00 | 0 | 0 | 0 | 0 | NULL | 0 | 0 | 0 | 0 |  | 0 |  | NULL | 0 | N | NULL |  | 1478.25 | 27AAGCC2202B1Z5 | 27AAGCC2202B1Z5 |  | 27 | 27 | NULL | NULL | NULL | NULL | 0 |
| EXCISE | REGULAR | 2500003 | 2026-03-09 00.00.00 | 2026-03-07 00.00.00 | R001 | Ranjangaon Tractors | Industrial Area |  | Ranjangaon |  | INDIA | MAHARASHTRA |  | NULL | 0 | MH12AB1234 | By Road | 84879000 | N | NULL | NULL |  | NULL | N | 0 | 0 | 49000 | 57820 | 0 | 0 | 2026-03-09 00.00.00 | 1899-12-30 21.33.00 | 1001 | Demo dispatch | NULL | NULL | NULL | 0 | 2026-03-09 00.00.00 | 1899-12-30 21.18.00 | Independent Buyer |  | NULL | Demo dispatch |  |  |  | NULL | 0 | Y | 250003 | N | demo.user | 1 | 0 | CPO-PY-003 | 2026-03-07 00.00.00 | 0 | NULL | 0 | NULL | 0 | 0 | 0 | 0 | 4410 | N | N |  | 2026-03-09 00.00.00 | 0 | 0 | 0 | 0 | NULL | 0 | 0 | 0 | 0 |  | 0 |  | NULL | 0 | N | NULL |  | 4410 | 27AAGCR2203C1Z5 | 27AAGCR2203C1Z5 |  | 27 | 27 | NULL | NULL | NULL | NULL | 0 |
| EXCISE | REGULAR | 2500004 | 2026-03-11 00.00.00 | 2026-03-09 00.00.00 | N001 | Nashik Pumps | Industrial Area |  | Nashik |  | INDIA | MAHARASHTRA |  | NULL | 0 | MH12AB1234 | By Road | 84879000 | N | NULL | NULL |  | NULL | N | 0 | 0 | 53900 | 63602 | 0 | 0 | 2026-03-11 00.00.00 | 1899-12-30 21.33.00 | 1001 | Demo dispatch | NULL | NULL | NULL | 0 | 2026-03-11 00.00.00 | 1899-12-30 21.18.00 | Independent Buyer |  | NULL | Demo dispatch |  |  |  | NULL | 0 | Y | 250004 | N | demo.user | 1 | 0 | CPO-PY-004 | 2026-03-09 00.00.00 | 0 | NULL | 0 | NULL | 0 | 0 | 0 | 0 | 4851 | N | N |  | 2026-03-11 00.00.00 | 0 | 0 | 0 | 0 | NULL | 0 | 0 | 0 | 0 |  | 0 |  | NULL | 0 | N | NULL |  | 4851 | 27AAGCN2204D1Z5 | 27AAGCN2204D1Z5 |  | 27 | 27 | NULL | NULL | NULL | NULL | 0 |
| EXCISE | REGULAR | 2600001 | 2026-11-05 00.00.00 | 2026-11-03 00.00.00 | W001 | Western Auto Components | Industrial Area |  | Pune |  | INDIA | MAHARASHTRA |  | NULL | 0 | MH12AB1234 | By Road | 84879000 | N | NULL | NULL |  | NULL | N | 0 | 0 | 16800 | 19824 | 0 | 0 | 2026-11-05 00.00.00 | 1899-12-30 21.34.00 | 1001 | Demo dispatch | NULL | NULL | NULL | 0 | 2026-11-05 00.00.00 | 1899-12-30 21.19.00 | Independent Buyer |  | NULL | Demo dispatch |  |  |  | NULL | 0 | Y | 260001 | N | demo.user | 1 | 0 | CPO-001 | 2026-11-03 00.00.00 | 0 | NULL | 0 | NULL | 0 | 0 | 0 | 0 | 1512 | N | N |  | 2026-11-05 00.00.00 | 0 | 0 | 0 | 0 | NULL | 0 | 0 | 0 | 0 |  | 0 |  | NULL | 0 | N | NULL |  | 1512 | 27AAGCW2201A1Z5 | 27AAGCW2201A1Z5 |  | 27 | 27 | NULL | NULL | NULL | NULL | 0 |
