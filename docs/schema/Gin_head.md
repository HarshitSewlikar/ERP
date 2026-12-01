# Gin_head

Rows: 21. Key: PK (GIN_NO, GIN_DATE, PROFCEN_CD).

## Columns

| # | Column | Type | Null | Identity | Default |
|---|---|---|---|---|---|
| 1 | GIN_NO | varchar(8) | no |  |  |
| 2 | GIN_DATE | datetime | no |  |  |
| 3 | GIN_TYPE | varchar(50) | no |  |  |
| 4 | PO_NO | varchar(8) | yes |  |  |
| 5 | PO_DATE | datetime | yes |  |  |
| 6 | VEND_CODE | varchar(4) | yes |  |  |
| 7 | BILLABLE | varchar(1) | yes |  |  |
| 8 | SECURITY_NO | varchar(8) | yes |  |  |
| 9 | SECURITY_DATE | datetime | yes |  |  |
| 10 | ENTRY_DATE | datetime | yes |  |  |
| 11 | INSPECT_DATE | datetime | yes |  |  |
| 12 | INSPECT_REM | varchar(200) | yes |  |  |
| 13 | OUR_CHAL_NO | varchar(8) | yes |  |  |
| 14 | ACC_VOUCHER_NO | varchar(8) | yes |  |  |
| 15 | PRINT_FLAG | varchar(1) | yes |  |  |
| 16 | AMEND_NO | varchar(5) | yes |  |  |
| 17 | CENVAT_AMT | float | yes |  |  |
| 18 | EXCISE_DOC_NO | varchar(20) | yes |  |  |
| 19 | PARTY_CHAL_NO | varchar(30) | yes |  |  |
| 20 | PARTY_CHAL_DATE | datetime | yes |  |  |
| 21 | PARTY_INVOICE_NO | varchar(30) | yes |  |  |
| 22 | PARTY_INVOICE_DATE | datetime | yes |  |  |
| 23 | OUR_CHAL_DATE | datetime | yes |  |  |
| 24 | PROFCEN_CD | varchar(3) | no |  |  |
| 25 | PROJ_CODE | varchar(3) | yes |  |  |
| 26 | DEPT_CODE | varchar(3) | yes |  |  |
| 27 | EMP_NO | varchar(5) | yes |  |  |
| 28 | inv_amt | float | yes |  | `((0))` |
| 29 | octra_no | varchar(10) | yes |  |  |
| 30 | octra_date | datetime | yes |  |  |
| 31 | octra_amt | float | yes |  | `((0))` |
| 32 | lrno | varchar(10) | yes |  |  |
| 33 | lrdate | datetime | yes |  |  |
| 34 | gin_remark | varchar(250) | yes |  |  |
| 35 | user_name | varchar(15) | yes |  |  |
| 36 | user_name_inspected | varchar(15) | yes |  |  |
| 37 | gin_subtype | varchar(1) | yes |  |  |
| 38 | transporter_code | varchar(4) | yes |  |  |
| 39 | vehicle_code | varchar(15) | yes |  |  |
| 40 | conv_rate | float | yes |  | `((0))` |
| 41 | c_f_amt | float | yes |  | `((0))` |
| 42 | imp_excise | float | yes |  |  |
| 43 | custom_cess | float | yes |  |  |
| 44 | cvd_cess | float | yes |  |  |
| 45 | transport_amt | float | yes |  | `((0))` |
| 46 | cst_flg | varchar(1) | yes |  |  |
| 47 | lrwt | float | yes |  | `((0))` |
| 48 | lr_uom | varchar(3) | yes |  |  |
| 49 | tax_Appl | varchar(1) | yes |  |  |
| 50 | PACK_FWD_AMT | float | yes |  | `((0))` |
| 51 | PACK_FWD_PERCENT | float | yes |  | `((0))` |
| 52 | OCTROI_FLAG | varchar(1) | yes |  |  |
| 53 | pack_fwd_flag | varchar(1) | yes |  |  |
| 54 | TRANSPORT_FLAG | varchar(1) | yes |  |  |
| 55 | INS_flag | varchar(1) | yes |  |  |
| 56 | INS_amt | float | yes |  | `((0))` |
| 57 | gross_amt | float | yes |  |  |
| 58 | wt_slip_no | varchar(20) | yes |  |  |
| 59 | wt_slip_net | float | yes |  |  |
| 60 | wt_slip_date | datetime | yes |  |  |
| 61 | trip_no | smallint | yes |  | `((0))` |
| 62 | trans_bill_flag | varchar(1) | yes |  | `('N')` |
| 63 | EXCISE_DOC_NO1 | varchar(15) | yes |  |  |
| 64 | lab_flag | varchar(1) | yes |  |  |
| 65 | EDUCESS_AMT | float | yes |  | `((0))` |
| 66 | HCESS_AMT | float | yes |  | `((0))` |
| 67 | add_duty | float | yes |  | `((0))` |
| 68 | mfgr_code | varchar(4) | yes |  |  |
| 69 | WithMaterial_Flag | varchar(1) | no |  | `('N')` |
| 70 | StkReturn | varchar(1) | no |  | `('N')` |

## Indexes

| Name | Type | Unique | Columns |
|---|---|---|---|
| IX_Gin_head_gin_date | NONCLUSTERED | False | GIN_DATE |
| IX_Gin_head_po | NONCLUSTERED | False | PO_NO, PO_DATE |
| PK_GIN_HEAD | CLUSTERED (PK) | True | GIN_NO, GIN_DATE, PROFCEN_CD |

## Sample rows (up to 5; secret-like columns masked)

| GIN_NO | GIN_DATE | GIN_TYPE | PO_NO | PO_DATE | VEND_CODE | BILLABLE | SECURITY_NO | SECURITY_DATE | ENTRY_DATE | INSPECT_DATE | INSPECT_REM | OUR_CHAL_NO | ACC_VOUCHER_NO | PRINT_FLAG | AMEND_NO | CENVAT_AMT | EXCISE_DOC_NO | PARTY_CHAL_NO | PARTY_CHAL_DATE | PARTY_INVOICE_NO | PARTY_INVOICE_DATE | OUR_CHAL_DATE | PROFCEN_CD | PROJ_CODE | DEPT_CODE | EMP_NO | inv_amt | octra_no | octra_date | octra_amt | lrno | lrdate | gin_remark | user_name | user_name_inspected | gin_subtype | transporter_code | vehicle_code | conv_rate | c_f_amt | imp_excise | custom_cess | cvd_cess | transport_amt | cst_flg | lrwt | lr_uom | tax_Appl | PACK_FWD_AMT | PACK_FWD_PERCENT | OCTROI_FLAG | pack_fwd_flag | TRANSPORT_FLAG | INS_flag | INS_amt | gross_amt | wt_slip_no | wt_slip_net | wt_slip_date | trip_no | trans_bill_flag | EXCISE_DOC_NO1 | lab_flag | EDUCESS_AMT | HCESS_AMT | add_duty | mfgr_code | WithMaterial_Flag | StkReturn |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| RM250001 | 2026-03-04 00.00.00 | RAW MATERIAL | S2500001 | 2026-03-02 00.00.00 | S001 | Y | 7001 | 2026-03-04 00.00.00 | 2026-11-30 00.00.00 | 2026-03-04 00.00.00 | Checked and accepted | NULL | 2603001 | NULL | 0 | 0 | S | DC-001 | 2026-03-04 00.00.00 | SI-001 | 2026-03-04 00.00.00 | NULL | 1 | NULL | NULL |  | 9204 | NULL | NULL | 0 | NULL | NULL | NULL | demo.user | demo.user | NULL | NULL | NULL | 1 | 0 | NULL | NULL | NULL | 0 | S | 0 | NULL | N | 0 | 0 | NULL | N | N | N | 0 | NULL | NULL | NULL | NULL | 0 | N | NULL | N | 0 | 0 | 0 | NULL | N | N |
| RM250002 | 2026-03-06 00.00.00 | RAW MATERIAL | S2500002 | 2026-03-04 00.00.00 | D001 | Y | 7002 | 2026-03-06 00.00.00 | 2026-11-30 00.00.00 | 2026-03-06 00.00.00 | Checked and accepted | NULL | 2603002 | NULL | 0 | 0 | S | DC-002 | 2026-03-06 00.00.00 | SI-002 | 2026-03-06 00.00.00 | NULL | 1 | NULL | NULL |  | 14160 | NULL | NULL | 0 | NULL | NULL | NULL | demo.user | demo.user | NULL | NULL | NULL | 1 | 0 | NULL | NULL | NULL | 0 | S | 0 | NULL | N | 0 | 0 | NULL | N | N | N | 0 | NULL | NULL | NULL | NULL | 0 | N | NULL | N | 0 | 0 | 0 | NULL | N | N |
| RM250003 | 2026-03-08 00.00.00 | RAW MATERIAL | S2500003 | 2026-03-06 00.00.00 | K001 | Y | 7003 | 2026-03-08 00.00.00 | 2026-11-30 00.00.00 | 2026-03-08 00.00.00 | Checked and accepted | NULL | 2603003 | NULL | 0 | 0 | S | DC-003 | 2026-03-08 00.00.00 | SI-003 | 2026-03-08 00.00.00 | NULL | 1 | NULL | NULL |  | 12744 | NULL | NULL | 0 | NULL | NULL | NULL | demo.user | demo.user | NULL | NULL | NULL | 1 | 0 | NULL | NULL | NULL | 0 | S | 0 | NULL | N | 0 | 0 | NULL | N | N | N | 0 | NULL | NULL | NULL | NULL | 0 | N | NULL | N | 0 | 0 | 0 | NULL | N | N |
| RM250004 | 2026-03-10 00.00.00 | RAW MATERIAL | S2500004 | 2026-03-08 00.00.00 | G001 | Y | 7004 | 2026-03-10 00.00.00 | 2026-11-30 00.00.00 | 2026-03-10 00.00.00 | Checked and accepted | NULL | 2603004 | NULL | 0 | 0 | S | DC-004 | 2026-03-10 00.00.00 | SI-004 | 2026-03-10 00.00.00 | NULL | 1 | NULL | NULL |  | 13216 | NULL | NULL | 0 | NULL | NULL | NULL | demo.user | demo.user | NULL | NULL | NULL | 1 | 0 | NULL | NULL | NULL | 0 | S | 0 | NULL | N | 0 | 0 | NULL | N | N | N | 0 | NULL | NULL | NULL | NULL | 0 | N | NULL | N | 0 | 0 | 0 | NULL | N | N |
| RM260001 | 2026-11-04 00.00.00 | RAW MATERIAL | S2600001 | 2026-11-02 00.00.00 | S001 | Y | 7001 | 2026-11-04 00.00.00 | 2026-11-30 00.00.00 | 2026-11-04 00.00.00 | Checked and accepted | NULL | 2611001 | NULL | 0 | 0 | S | DC-001 | 2026-11-04 00.00.00 | SI-001 | 2026-11-04 00.00.00 | NULL | 1 | NULL | NULL |  | 9204 | NULL | NULL | 0 | NULL | NULL | NULL | demo.user | demo.user | NULL | NULL | NULL | 1 | 0 | NULL | NULL | NULL | 0 | S | 0 | NULL | N | 0 | 0 | NULL | N | N | N | 0 | NULL | NULL | NULL | NULL | 0 | N | NULL | N | 0 | 0 | 0 | NULL | N | N |
