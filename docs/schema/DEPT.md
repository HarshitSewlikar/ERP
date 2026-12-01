# DEPT

Rows: 9. Key: PK (DEPT_CODE).

## Columns

| # | Column | Type | Null | Identity | Default |
|---|---|---|---|---|---|
| 1 | DEPT_CODE | varchar(3) | no |  |  |
| 2 | DESC | varchar(30) | yes |  |  |
| 3 | WIPFLAG | varchar(1) | yes |  |  |
| 4 | flag | varchar(1) | yes |  |  |
| 5 | rm_issue | varchar(1) | yes |  |  |
| 6 | prod_flag | varchar(1) | yes |  |  |
| 7 | wip_block_code | varchar(2) | yes |  |  |
| 8 | WO_Flag | varchar(1) | yes |  |  |
| 9 | Plan_Flag | varchar(1) | no |  |  |

## Indexes

| Name | Type | Unique | Columns |
|---|---|---|---|
| PK_DEPT | CLUSTERED (PK) | True | DEPT_CODE |

## Sample rows (up to 5; secret-like columns masked)

| DEPT_CODE | DESC | WIPFLAG | flag | rm_issue | prod_flag | wip_block_code | WO_Flag | Plan_Flag |
|---|---|---|---|---|---|---|---|---|
| 12 | PURCHASE STORES | N | N | N | N | NULL | NULL | N |
| 13 | FINISHED GOODS STORE | F | N | N | N | NULL | NULL | N |
| 14 | WIP STORE | W | N | N | N | NULL | NULL | N |
| 21 | CNC TURNING SHOP | Y | Y | Y | Y | NULL | NULL | N |
| 22 | VMC MILLING SHOP | Y | Y | Y | Y | NULL | NULL | N |
