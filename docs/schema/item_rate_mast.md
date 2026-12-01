# item_rate_mast

Rows: 20. Key: heap / no PK.

## Columns

| # | Column | Type | Null | Identity | Default |
|---|---|---|---|---|---|
| 1 | item_code | varchar(15) | no |  |  |
| 2 | rate | float | yes |  |  |
| 3 | last_date | datetime | yes |  |  |
| 4 | item_idnt | varchar(10) | yes |  |  |
| 5 | UOM | varchar(3) | yes |  |  |
| 6 | CURRWT_AVG_PRICE | float | yes |  | `((0))` |
| 7 | scrap_rate | float | yes |  | `((0))` |
| 8 | MRP | float | yes |  | `((0))` |
| 9 | sale_rate | float | yes |  | `((0))` |

## Indexes

None.

## Sample rows (up to 5; secret-like columns masked)

| item_code | rate | last_date | item_idnt | UOM | CURRWT_AVG_PRICE | scrap_rate | MRP | sale_rate |
|---|---|---|---|---|---|---|---|---|
| RMGEN0001 | 78 | 2026-11-02 00.00.00 | - | KGS | 0 | 0 | 0 | 0 |
| FPGEN0001 | 420 | 2026-11-03 00.00.00 | NULL | NOS | 0 | 0 | 0 | 0 |
| RMGEN0002 | 96 | 2026-11-04 00.00.00 | - | KGS | 0 | 0 | 0 | 0 |
| FPGEN0002 | 365 | 2026-11-05 00.00.00 | NULL | NOS | 0 | 0 | 0 | 0 |
| RMGEN0003 | 72 | 2026-11-06 00.00.00 | - | KGS | 0 | 0 | 0 | 0 |
