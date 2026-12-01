# FAPARA

Rows: 1. Key: heap / no PK.

## Columns

| # | Column | Type | Null | Identity | Default |
|---|---|---|---|---|---|
| 1 | CASH | nvarchar(6) | yes |  |  |
| 2 | DBTR | nvarchar(6) | yes |  |  |
| 3 | CRED | nvarchar(6) | yes |  |  |
| 4 | ADVN | nvarchar(6) | yes |  |  |
| 5 | DRADV | nvarchar(6) | yes |  |  |
| 6 | cradv | nvarchar(6) | yes |  |  |
| 7 | cesspla | nvarchar(6) | yes |  |  |
| 8 | spayable | nvarchar(6) | yes |  |  |
| 9 | wpayable | nvarchar(6) | yes |  |  |
| 10 | labour_charges | nvarchar(6) | yes |  |  |
| 11 | rg23 | nvarchar(6) | yes |  |  |
| 12 | spayable_indirect | nvarchar(6) | yes |  |  |
| 13 | labour_charges_income | nvarchar(6) | yes |  |  |
| 14 | rg23aii | nvarchar(6) | yes |  |  |
| 15 | RG23Recievable | nvarchar(6) | yes |  |  |
| 16 | Depreciation | nvarchar(6) | yes |  |  |
| 17 | PLA | nvarchar(6) | yes |  |  |
| 18 | ExcisePayable | nvarchar(6) | yes |  |  |
| 19 | DepreciationReserve | nvarchar(6) | yes |  |  |
| 20 | netsale | nvarchar(6) | yes |  |  |
| 21 | paydiscount | nvarchar(6) | yes |  |  |
| 22 | profit_loss | nvarchar(6) | yes |  |  |
| 23 | cessrg | nvarchar(6) | yes |  |  |
| 24 | cessrgrecievable | nvarchar(6) | yes |  |  |
| 25 | servicetax_rec | nvarchar(6) | yes |  |  |
| 26 | servicetax_cess | nvarchar(6) | yes |  |  |
| 27 | vatrecievable | nvarchar(6) | yes |  |  |
| 28 | accwidth | real | yes |  | `((0))` |
| 29 | Rounding_acc_code | nvarchar(6) | yes |  |  |
| 30 | Carriage_outword | nvarchar(6) | yes |  |  |
| 31 | cesspayable | nvarchar(6) | yes |  |  |
| 32 | cessrgc | nvarchar(6) | yes |  |  |
| 33 | servicetax_pay | nvarchar(6) | yes |  |  |
| 34 | servicetax_cesspay | nvarchar(6) | yes |  |  |
| 35 | InternalPurchase | nvarchar(6) | yes |  |  |
| 36 | HcessPayable | nvarchar(6) | yes |  |  |
| 37 | HCESSRGA | nvarchar(6) | yes |  |  |
| 38 | HCESSRGC | nvarchar(6) | yes |  |  |
| 39 | HCESSRGCRec | nvarchar(6) | yes |  |  |
| 40 | HCESSPLA | nvarchar(6) | yes |  |  |
| 41 | FixedAsset | nvarchar(20) | yes |  |  |
| 42 | gross_days | float | yes |  | `((0))` |
| 43 | CurrentAsset | nvarchar(6) | yes |  |  |
| 44 | CurrentLiability | nvarchar(6) | yes |  |  |
| 45 | servicetax_hcess | nvarchar(6) | yes |  |  |
| 46 | servicetax_hcesspay | nvarchar(6) | yes |  |  |
| 47 | addexcisecpayable | nvarchar(6) | yes |  |  |
| 48 | addcesspayable | nvarchar(6) | yes |  |  |
| 49 | addhcesspayable | nvarchar(6) | yes |  |  |
| 50 | addexca | nvarchar(6) | yes |  |  |
| 51 | addcessa | nvarchar(6) | yes |  |  |
| 52 | addhcessa | nvarchar(6) | yes |  |  |
| 53 | trans_chrgs | nvarchar(6) | yes |  |  |
| 54 | AddDutyRGA | nvarchar(6) | yes |  |  |
| 55 | AddDutyRGC | nvarchar(6) | yes |  |  |
| 56 | AddDutyRGCRec | nvarchar(6) | yes |  |  |
| 57 | transport | nvarchar(6) | yes |  |  |
| 58 | packfwd | nvarchar(6) | yes |  |  |
| 59 | octroi | nvarchar(6) | yes |  |  |
| 60 | insurance | nvarchar(6) | yes |  |  |
| 61 | pay_approve | nvarchar(1) | yes |  |  |
| 62 | eou | nvarchar(1) | yes |  |  |

## Indexes

None.

## Sample rows (up to 5; secret-like columns masked)

| CASH | DBTR | CRED | ADVN | DRADV | cradv | cesspla | spayable | wpayable | labour_charges | rg23 | spayable_indirect | labour_charges_income | rg23aii | RG23Recievable | Depreciation | PLA | ExcisePayable | DepreciationReserve | netsale | paydiscount | profit_loss | cessrg | cessrgrecievable | servicetax_rec | servicetax_cess | vatrecievable | accwidth | Rounding_acc_code | Carriage_outword | cesspayable | cessrgc | servicetax_pay | servicetax_cesspay | InternalPurchase | HcessPayable | HCESSRGA | HCESSRGC | HCESSRGCRec | HCESSPLA | FixedAsset | gross_days | CurrentAsset | CurrentLiability | servicetax_hcess | servicetax_hcesspay | addexcisecpayable | addcesspayable | addhcesspayable | addexca | addcessa | addhcessa | trans_chrgs | AddDutyRGA | AddDutyRGC | AddDutyRGCRec | transport | packfwd | octroi | insurance | pay_approve | eou |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| CA0001 | DB0001 | CR0001 | CR0002 | DB0002 | CR0003 | NULL | NULL | NULL | EX0001 | NULL | NULL | NULL | NULL | NULL | NULL | NULL | NULL | NULL | NULL | NULL | NULL | NULL | NULL | NULL | NULL | NULL | 6 | EX0002 | EX0007 | NULL | NULL | NULL | NULL | NULL | NULL | NULL | NULL | NULL | NULL | NULL | 0 | NULL | NULL | NULL | NULL | NULL | NULL | NULL | NULL | NULL | NULL | NULL | NULL | NULL | NULL | EX0003 | EX0004 | EX0006 | EX0005 | N | NULL |
