# right_master_web

Rows: 197. Key: heap / no PK.

## Columns

| # | Column | Type | Null | Identity | Default |
|---|---|---|---|---|---|
| 1 | role_name | nvarchar(30) | no |  |  |
| 2 | menu_id | int | no |  |  |
| 3 | profcen_cd | nvarchar(3) | no |  |  |
| 4 | module | nvarchar(20) | no |  |  |
| 5 | add_right | nvarchar(1) | yes |  |  |
| 6 | edit_right | nvarchar(1) | yes |  |  |
| 7 | delete_right | nvarchar(1) | yes |  |  |
| 8 | view_right | nvarchar(1) | yes |  |  |
| 9 | role_id | bigint | yes |  |  |
| 10 | id | int | no | yes |  |

## Indexes

None.

## Sample rows (up to 5; secret-like columns masked)

| role_name | menu_id | profcen_cd | module | add_right | edit_right | delete_right | view_right | role_id | id |
|---|---|---|---|---|---|---|---|---|---|
| MD | 208 | 1 | materials | N | N | N | Y | 2 | 1 |
| MD | 115 | 1 | materials | N | N | N | Y | 2 | 2 |
| MD | 315 | 1 | Finance Management | N | N | N | Y | 2 | 3 |
| MD | 222 | 1 | materials | N | N | N | Y | 2 | 4 |
| MD | 208 | 2 | materials | N | N | N | Y | 2 | 5 |
