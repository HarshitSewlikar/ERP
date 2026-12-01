# gl_master

Rows: 26. Key: PK (yyyy_mm, acc_code, profcen_cd).

## Columns

| # | Column | Type | Null | Identity | Default |
|---|---|---|---|---|---|
| 1 | acc_code | nvarchar(6) | no |  |  |
| 2 | yyyy_mm | nvarchar(6) | no |  |  |
| 3 | op_bal | float | yes |  | `((0))` |
| 4 | amount | float | yes |  |  |
| 5 | profcen_cd | nvarchar(3) | no |  |  |
| 6 | d_amount | float | yes |  | `((0))` |
| 7 | c_amount | float | yes |  |  |

## Indexes

| Name | Type | Unique | Columns |
|---|---|---|---|
| PK_gl_master | CLUSTERED (PK) | True | yyyy_mm, acc_code, profcen_cd |

## Sample rows (up to 5; secret-like columns masked)

| acc_code | yyyy_mm | op_bal | amount | profcen_cd | d_amount | c_amount |
|---|---|---|---|---|---|---|
| CR0001 | 202603 | 0 | -49324 | 1 | 0 | 49324 |
| DB0001 | 202603 | 0 | 160627.5 | 1 | 160627.5 | 0 |
| PU0001 | 202603 | 0 | 41800 | 1 | 41800 | 0 |
| SA0001 | 202603 | 0 | -136125 | 1 | 0 | 136125 |
| TR0067 | 202603 | 0 | 3762 | 1 | 3762 | 0 |
