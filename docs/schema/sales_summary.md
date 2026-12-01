# sales_summary

Rows: 3. Key: heap / no PK.

## Columns

| # | Column | Type | Null | Identity | Default |
|---|---|---|---|---|---|
| 1 | period | nvarchar(7) | yes |  |  |
| 2 | month | nvarchar(2) | yes |  |  |
| 3 | invtype | nvarchar(15) | yes |  |  |
| 4 | salestype | nvarchar(15) | yes |  |  |
| 5 | before_tax | float | yes |  | `((0))` |
| 6 | after_tax | float | yes |  | `((0))` |
| 7 | profcen_cd | nvarchar(3) | yes |  |  |
| 8 | rejection | float | yes |  | `((0))` |

## Indexes

None.

## Sample rows (up to 5; secret-like columns masked)

| period | month | invtype | salestype | before_tax | after_tax | profcen_cd | rejection |
|---|---|---|---|---|---|---|---|
| 04/2025 | 03 | EXCISE | REGULAR | 136125 | 160627.5 | 1 | 0 |
| 04/2026 | 11 | EXCISE | REGULAR | 507500 | 598850 | 1 | 0 |
| 04/2026 | 11 | EXCISE | REGULAR | 247325 | 291843.5 | 2 | 0 |
