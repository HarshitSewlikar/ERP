# Inv_type

Rows: 2. Key: heap / no PK.

## Columns

| # | Column | Type | Null | Identity | Default |
|---|---|---|---|---|---|
| 1 | INV_TYPE | nvarchar(15) | yes |  |  |
| 2 | SALES_TYPE | nvarchar(15) | yes |  |  |
| 3 | REF_EXC | nvarchar(10) | yes |  |  |
| 4 | PAY_TYPE | nvarchar(2) | yes |  |  |
| 5 | multiitem_inpacking | nvarchar(1) | yes |  |  |
| 6 | ACC_CODE | nvarchar(6) | yes |  |  |
| 7 | Series | nvarchar(1) | yes |  |  |
| 8 | tag_flag | nvarchar(1) | yes |  |  |
| 9 | trf_to_fa | nvarchar(1) | yes |  |  |
| 10 | profcen_cd | nvarchar(3) | yes |  |  |
| 11 | Inv_Item_Nos | smallint | yes |  | `((0))` |
| 12 | category | nvarchar(1) | yes |  |  |
| 13 | GSTR1Type_Code | nvarchar(10) | yes |  |  |
| 14 | Stock_Flag | varchar(1) | no |  | `('N')` |

## Indexes

None.

## Sample rows (up to 5; secret-like columns masked)

| INV_TYPE | SALES_TYPE | REF_EXC | PAY_TYPE | multiitem_inpacking | ACC_CODE | Series | tag_flag | trf_to_fa | profcen_cd | Inv_Item_Nos | category | GSTR1Type_Code | Stock_Flag |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| EXCISE | REGULAR | N | ER | Y | SA0001 | C | NULL | Y | 1 | 0 | NULL | NULL | Y |
| EXCISE | REGULAR | N | ER | Y | SA0001 | C | NULL | Y | 2 | 0 | NULL | NULL | Y |
