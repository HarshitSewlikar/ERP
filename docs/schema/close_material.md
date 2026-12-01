# close_material

Rows: 5. Key: heap / no PK.

## Columns

| # | Column | Type | Null | Identity | Default |
|---|---|---|---|---|---|
| 1 | FROM_DATE | nvarchar(7) | yes |  |  |
| 2 | TO_DATE | nvarchar(7) | yes |  |  |
| 3 | ModuleName | nvarchar(20) | yes |  |  |
| 4 | close_date | datetime | yes |  |  |
| 5 | user_name | nvarchar(15) | yes |  |  |
| 6 | profcen_cd | nvarchar(3) | yes |  |  |

## Indexes

None.

## Sample rows (up to 5; secret-like columns masked)

| FROM_DATE | TO_DATE | ModuleName | close_date | user_name | profcen_cd |
|---|---|---|---|---|---|
| 04/2025 | 03/2026 | Consumable Stoc | 2026-11-30 00.00.00 | demo.user | 1 |
| 04/2025 | 03/2026 | Vendor Stock | 2026-11-30 00.00.00 | demo.user | 1 |
| 04/2025 | 03/2026 | Customer Stock | 2026-11-30 00.00.00 | demo.user | 1 |
| 04/2025 | 03/2026 | WIP Stock | 2026-11-30 00.00.00 | demo.user | 1 |
| 04/2025 | 03/2026 | Customer WIP | 2026-11-30 00.00.00 | demo.user | 1 |
