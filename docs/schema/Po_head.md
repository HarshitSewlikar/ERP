# Po_head

Rows: 22. Key: PK (PO_NO, PO_DATE, PROFCEN_CD).

## Columns

| # | Column | Type | Null | Identity | Default |
|---|---|---|---|---|---|
| 1 | PO_DATE | datetime | no |  |  |
| 2 | PO_NO | varchar(8) | no |  |  |
| 3 | POVALID_DATE | datetime | yes |  |  |
| 4 | VEND_CODE | varchar(4) | yes |  |  |
| 5 | QUOT_NO | varchar(15) | yes |  |  |
| 6 | QUOT_DATE | datetime | yes |  |  |
| 7 | PROJ_CODE | varchar(3) | yes |  |  |
| 8 | BASIC_AMT | float | yes |  |  |
| 9 | DISC_PERCENT | float | yes |  | `((0))` |
| 10 | PACK_FWD_AMT | float | no |  | `((0))` |
| 11 | PACK_FWD_PERCENT | float | no |  | `((0))` |
| 12 | TRANSPORT_AMT | float | yes |  | `((0))` |
| 13 | OCTROI_FLAG | varchar(1) | yes |  |  |
| 14 | CURRENCY | varchar(5) | yes |  |  |
| 15 | PO_CATG | varchar(2) | yes |  |  |
| 16 | PRINT_FLAG | varchar(1) | yes |  |  |
| 17 | ADVANCE_AMT | float | yes |  | `((0))` |
| 18 | MODVAT_FLAG | varchar(1) | yes |  |  |
| 19 | OPENPO_FLAG | varchar(1) | yes |  |  |
| 20 | TOT_DISCAMT | float | yes |  | `((0))` |
| 21 | AMEND_NO | varchar(5) | yes |  |  |
| 22 | TRANSPORT_FLAG | varchar(1) | yes |  |  |
| 23 | TOT_STAX | float | yes |  | `((0))` |
| 24 | TOT_EXCISE | float | yes |  | `((0))` |
| 25 | TOT_OTAX | float | yes |  |  |
| 26 | PROFCEN_CD | varchar(3) | no |  |  |
| 27 | DEPT_CODE | varchar(3) | yes |  |  |
| 28 | bal_amt | float | yes |  | `((0))` |
| 29 | REMARK | ntext | yes |  |  |
| 30 | ADVANCE_AMT_PAID | float | yes |  | `((0))` |
| 31 | trans_unit | varchar(3) | yes |  |  |
| 32 | delv_days | float | yes |  | `((0))` |
| 33 | delv_period | varchar(6) | yes |  |  |
| 34 | po_type | varchar(1) | yes |  |  |
| 35 | delivery_location | varchar(70) | yes |  |  |
| 36 | transportername | varchar(100) | yes |  |  |
| 37 | user_name | varchar(15) | yes |  |  |
| 38 | amend_date | datetime | yes |  |  |
| 39 | pack_fwd_flag | varchar(1) | yes |  |  |
| 40 | schedule_flag | varchar(1) | yes |  |  |
| 41 | approval_flag | varchar(1) | yes |  |  |
| 42 | approved_by | varchar(15) | yes |  |  |
| 43 | approval_date | datetime | yes |  |  |
| 44 | INS_flag | varchar(1) | yes |  |  |
| 45 | INS_per | float | yes |  | `((0))` |
| 46 | INS_amt | float | yes |  | `((0))` |
| 47 | buyer | varchar(30) | yes |  |  |
| 48 | Trans_remark | varchar(50) | yes |  |  |
| 49 | Other_PayCond | varchar(100) | yes |  |  |
| 50 | Trans_type | varchar(50) | yes |  |  |

## Indexes

| Name | Type | Unique | Columns |
|---|---|---|---|
| IDX_PO_HEAD_VEND_CODE | NONCLUSTERED | False | VEND_CODE, POVALID_DATE |
| PK_PO_HEAD | CLUSTERED (PK) | True | PO_NO, PO_DATE, PROFCEN_CD |

## Sample rows (up to 5; secret-like columns masked)

| PO_DATE | PO_NO | POVALID_DATE | VEND_CODE | QUOT_NO | QUOT_DATE | PROJ_CODE | BASIC_AMT | DISC_PERCENT | PACK_FWD_AMT | PACK_FWD_PERCENT | TRANSPORT_AMT | OCTROI_FLAG | CURRENCY | PO_CATG | PRINT_FLAG | ADVANCE_AMT | MODVAT_FLAG | OPENPO_FLAG | TOT_DISCAMT | AMEND_NO | TRANSPORT_FLAG | TOT_STAX | TOT_EXCISE | TOT_OTAX | PROFCEN_CD | DEPT_CODE | bal_amt | REMARK | ADVANCE_AMT_PAID | trans_unit | delv_days | delv_period | po_type | delivery_location | transportername | user_name | amend_date | pack_fwd_flag | schedule_flag | approval_flag | approved_by | approval_date | INS_flag | INS_per | INS_amt | buyer | Trans_remark | Other_PayCond | Trans_type |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2026-11-28 00.00.00 | D0011 | 2027-03-31 00.00.00 | D001 | PENDING-01 | 2026-11-28 00.00.00 | 01 | 58500 | 0 | 0 | 0 | 0 | N | INR | RM | NULL | 0 |  | N | 0 | NULL | N | 10530 | 0 | 0 | 1 | 12 | 69030 |  | 0 |  | 10 | Days | S |  |  | demo.user | 2026-11-28 00.00.00 | N | N | T | NULL | NULL | N | 0 | 0 |  |  |  | NULL |
| 2026-03-02 00.00.00 | S2500001 | 2026-03-31 00.00.00 | S001 | DEMOPY-01 | 2026-03-02 00.00.00 | 01 | 7800 | 0 | 0 | 0 | 0 | N | INR | RM | Y | 0 |  | N | 0 | NULL | N | 1404 | 0 | 0 | 1 | 12 | 9204 |  | 0 |  | 15 | Days | S |  |  | demo.user | 2026-03-02 00.00.00 | N | N | A | demo.md | 2026-03-02 00.00.00 | N | 0 | 0 |  |  |  | NULL |
| 2026-03-04 00.00.00 | S2500002 | 2026-03-31 00.00.00 | D001 | DEMOPY-02 | 2026-03-04 00.00.00 | 01 | 12000 | 0 | 0 | 0 | 0 | N | INR | RM | Y | 0 |  | N | 0 | NULL | N | 2160 | 0 | 0 | 1 | 12 | 14160 |  | 0 |  | 15 | Days | S |  |  | demo.user | 2026-03-04 00.00.00 | N | N | A | demo.md | 2026-03-04 00.00.00 | N | 0 | 0 |  |  |  | NULL |
| 2026-03-06 00.00.00 | S2500003 | 2026-03-31 00.00.00 | K001 | DEMOPY-03 | 2026-03-06 00.00.00 | 01 | 10800 | 0 | 0 | 0 | 0 | N | INR | RM | Y | 0 |  | N | 0 | NULL | N | 1944 | 0 | 0 | 1 | 12 | 12744 |  | 0 |  | 15 | Days | S |  |  | demo.user | 2026-03-06 00.00.00 | N | N | A | demo.md | 2026-03-06 00.00.00 | N | 0 | 0 |  |  |  | NULL |
| 2026-03-08 00.00.00 | S2500004 | 2026-03-31 00.00.00 | G001 | DEMOPY-04 | 2026-03-08 00.00.00 | 01 | 11200 | 0 | 0 | 0 | 0 | N | INR | RM | Y | 0 |  | N | 0 | NULL | N | 2016 | 0 | 0 | 1 | 12 | 13216 |  | 0 |  | 15 | Days | S |  |  | demo.user | 2026-03-08 00.00.00 | N | N | A | demo.md | 2026-03-08 00.00.00 | N | 0 | 0 |  |  |  | NULL |
