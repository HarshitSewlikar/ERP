# Item

Rows: 20. Key: PK (ITEM_CODE).

## Columns

| # | Column | Type | Null | Identity | Default |
|---|---|---|---|---|---|
| 1 | ITEM_CODE | varchar(15) | no |  |  |
| 2 | DESC | varchar(220) | yes |  |  |
| 3 | UOM | varchar(3) | yes |  |  |
| 4 | CATG_CODE | varchar(2) | yes |  |  |
| 5 | MINQTY | numeric(18,3) | yes |  | `((0))` |
| 6 | MAXQTY | numeric(18,3) | yes |  | `((0))` |
| 7 | ROLQTY | numeric(18,3) | yes |  | `((0))` |
| 8 | MAKE | varchar(50) | yes |  |  |
| 9 | LEADTIME | int | yes |  |  |
| 10 | SUBCATG_CODE | varchar(3) | yes |  |  |
| 11 | ABCFG | varchar(3) | yes |  |  |
| 12 | EXCISE | varchar(1) | yes |  |  |
| 13 | MODVAT | varchar(1) | yes |  |  |
| 14 | ACC_CODE | varchar(6) | yes |  |  |
| 15 | CENVAT_PERCENT | numeric(18,3) | yes |  |  |
| 16 | LOCATION | varchar(20) | yes |  |  |
| 17 | RG23FLG | varchar(1) | yes |  |  |
| 18 | insp_flag | varchar(1) | yes |  |  |
| 19 | item_desc1 | varchar(70) | yes |  |  |
| 20 | item_desc2 | varchar(70) | yes |  |  |
| 21 | weight | numeric(18,3) | yes |  |  |
| 22 | category_type | varchar(2) | yes |  |  |
| 23 | stock_flag | varchar(1) | yes |  |  |
| 24 | wt_uom | varchar(3) | yes |  |  |
| 25 | REELSIZE | varchar(20) | yes |  |  |
| 26 | GSM | varchar(10) | yes |  |  |
| 27 | MIIL | varchar(10) | yes |  |  |
| 28 | BF | varchar(10) | yes |  |  |
| 29 | SHADE | varchar(10) | yes |  |  |
| 30 | Length | varchar(10) | yes |  |  |
| 31 | Width | varchar(10) | yes |  |  |
| 32 | Height | varchar(10) | yes |  |  |
| 33 | Plys | smallint | yes |  |  |
| 34 | Flute | varchar(2) | yes |  |  |
| 35 | BLength | varchar(10) | yes |  |  |
| 36 | CLength | varchar(10) | yes |  |  |
| 37 | PrintYN | varchar(1) | yes |  |  |
| 38 | stock_uom | varchar(3) | yes |  |  |
| 39 | PRESSURE | varchar(10) | yes |  |  |
| 40 | dsa_flag | varchar(1) | yes |  |  |
| 41 | part_desc | varchar(200) | yes |  |  |
| 42 | model | varchar(20) | yes |  |  |
| 43 | life | int | yes |  |  |
| 44 | to_dept | varchar(3) | yes |  |  |
| 45 | pl_flag | varchar(1) | yes |  |  |
| 46 | mould_size | varchar(50) | yes |  |  |
| 47 | finish_size | varchar(50) | yes |  |  |
| 48 | mould_time | varchar(50) | yes |  |  |
| 49 | mould_qty | varchar(50) | yes |  |  |
| 50 | import_flag | varchar(1) | yes |  |  |
| 51 | PerOverSch | numeric(18,3) | yes |  |  |
| 52 | std_packing | varchar(50) | yes |  |  |
| 53 | transfer | varchar(1) | yes |  |  |
| 54 | scrap_flag | varchar(1) | yes |  |  |
| 55 | dp_flag | varchar(1) | yes |  |  |
| 56 | Cons_WIP_Flag | varchar(1) | yes |  |  |
| 57 | sp_Gravity | numeric(18,3) | yes |  |  |
| 58 | heatcode_flag | varchar(1) | yes |  |  |
| 59 | PU_Code | varchar(50) | yes |  |  |
| 60 | TaxPlanId | varchar(7) | no |  |  |
| 61 | SaleRate | numeric(18,3) | no |  |  |
| 62 | RateWEF | datetime | yes |  |  |
| 63 | IsWtRate | varchar(1) | no |  |  |
| 64 | WtRate | numeric(18,3) | no |  |  |
| 65 | Stk_factor | float | no |  |  |
| 66 | vChal_HeatCode | varchar(1) | yes |  |  |
| 67 | IsBarCode | varchar(1) | yes |  |  |
| 68 | Division | int | no |  | `((0))` |

## Indexes

| Name | Type | Unique | Columns |
|---|---|---|---|
| PK_ITEM | CLUSTERED (PK) | True | ITEM_CODE |

## Sample rows (up to 5; secret-like columns masked)

| ITEM_CODE | DESC | UOM | CATG_CODE | MINQTY | MAXQTY | ROLQTY | MAKE | LEADTIME | SUBCATG_CODE | ABCFG | EXCISE | MODVAT | ACC_CODE | CENVAT_PERCENT | LOCATION | RG23FLG | insp_flag | item_desc1 | item_desc2 | weight | category_type | stock_flag | wt_uom | REELSIZE | GSM | MIIL | BF | SHADE | Length | Width | Height | Plys | Flute | BLength | CLength | PrintYN | stock_uom | PRESSURE | dsa_flag | part_desc | model | life | to_dept | pl_flag | mould_size | finish_size | mould_time | mould_qty | import_flag | PerOverSch | std_packing | transfer | scrap_flag | dp_flag | Cons_WIP_Flag | sp_Gravity | heatcode_flag | PU_Code | TaxPlanId | SaleRate | RateWEF | IsWtRate | WtRate | Stk_factor | vChal_HeatCode | IsBarCode | Division |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| FPGEN0001 | CRANKSHAFT FLANGE | NOS | FP | 0.000 | 0.000 | 0.000 |  | 0 | GEN | A | N | N | SA0001 | 0.000 |  |  | NULL |  |  | 0.000 | FP | NULL |  |  | NULL | NULL | NULL |  |  |  |  | NULL | NULL | NULL | NULL | NULL | NOS |  | N |  |  | 0 |  | N |  |  |  |  | N | 0.000 |  | NULL | N | N | NULL | 0.000 | N | NULL |  | 0.000 | 2026-11-30 00.00.00 | N | 0.000 | 1 | N | NULL | 0 |
| FPGEN0002 | GEAR BLANK 48T | NOS | FP | 0.000 | 0.000 | 0.000 |  | 0 | GEN | A | N | N | SA0001 | 0.000 |  |  | NULL |  |  | 0.000 | FP | NULL |  |  | NULL | NULL | NULL |  |  |  |  | NULL | NULL | NULL | NULL | NULL | NOS |  | N |  |  | 0 |  | N |  |  |  |  | N | 0.000 |  | NULL | N | N | NULL | 0.000 | N | NULL |  | 0.000 | 2026-11-30 00.00.00 | N | 0.000 | 1 | N | NULL | 0 |
| FPGEN0003 | AXLE SHAFT LH | NOS | FP | 0.000 | 0.000 | 0.000 |  | 0 | GEN | A | N | N | SA0001 | 0.000 |  |  | NULL |  |  | 0.000 | FP | NULL |  |  | NULL | NULL | NULL |  |  |  |  | NULL | NULL | NULL | NULL | NULL | NOS |  | N |  |  | 0 |  | N |  |  |  |  | N | 0.000 |  | NULL | N | N | NULL | 0.000 | N | NULL |  | 0.000 | 2026-11-30 00.00.00 | N | 0.000 | 1 | N | NULL | 0 |
| FPGEN0004 | AXLE SHAFT RH | NOS | FP | 0.000 | 0.000 | 0.000 |  | 0 | GEN | A | N | N | SA0001 | 0.000 |  |  | NULL |  |  | 0.000 | FP | NULL |  |  | NULL | NULL | NULL |  |  |  |  | NULL | NULL | NULL | NULL | NULL | NOS |  | N |  |  | 0 |  | N |  |  |  |  | N | 0.000 |  | NULL | N | N | NULL | 0.000 | N | NULL |  | 0.000 | 2026-11-30 00.00.00 | N | 0.000 | 1 | N | NULL | 0 |
| FPGEN0005 | BRAKE CALIPER BRACKET | NOS | FP | 0.000 | 0.000 | 0.000 |  | 0 | GEN | A | N | N | SA0001 | 0.000 |  |  | NULL |  |  | 0.000 | FP | NULL |  |  | NULL | NULL | NULL |  |  |  |  | NULL | NULL | NULL | NULL | NULL | NOS |  | N |  |  | 0 |  | N |  |  |  |  | N | 0.000 |  | NULL | N | N | NULL | 0.000 | N | NULL |  | 0.000 | 2026-11-30 00.00.00 | N | 0.000 | 1 | N | NULL | 0 |
