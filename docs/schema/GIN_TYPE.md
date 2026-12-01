# GIN_TYPE

Rows: 1. Key: heap / no PK.

## Columns

| # | Column | Type | Null | Identity | Default |
|---|---|---|---|---|---|
| 1 | gin_type | varchar(35) | no |  |  |
| 2 | gin_sr | varchar(2) | yes |  |  |
| 3 | gin_cat | varchar(2) | yes |  |  |
| 4 | gin_para | varchar(1) | yes |  |  |
| 5 | billable | varchar(1) | yes |  |  |
| 6 | update_stock | varchar(1) | yes |  |  |
| 7 | po_type | varchar(2) | yes |  |  |
| 8 | Flag | varchar(1) | yes |  |  |
| 9 | Auto | smallint | yes |  | `((0))` |
| 10 | Sch_flag | varchar(1) | yes |  |  |
| 11 | extra_per | float | yes |  |  |
| 12 | lab_flag | varchar(1) | yes |  |  |
| 13 | Mould_Update | varchar(1) | yes |  |  |
| 14 | parameter_flag | varchar(1) | yes |  |  |
| 15 | INSP_ATTACH | varchar(1) | yes |  |  |
| 16 | trading_flag | varchar(1) | yes |  | `('N')` |
| 17 | heatcode_flag | varchar(1) | yes |  |  |
| 18 | TDS_Flag | varchar(1) | yes |  | `('N')` |
| 19 | DailySch_Flag | varchar(1) | no |  | `('')` |

## Indexes

None.

## Sample rows (up to 5; secret-like columns masked)

| gin_type | gin_sr | gin_cat | gin_para | billable | update_stock | po_type | Flag | Auto | Sch_flag | extra_per | lab_flag | Mould_Update | parameter_flag | INSP_ATTACH | trading_flag | heatcode_flag | TDS_Flag | DailySch_Flag |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| RAW MATERIAL | RM | SP | NULL | Y | Y | RM | V | 0 | NULL | NULL | N | NULL | NULL | NULL | N | NULL | N | N |
