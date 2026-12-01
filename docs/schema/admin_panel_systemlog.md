# admin_panel_systemlog

Rows: 0. Key: heap / no PK.

## Columns

| # | Column | Type | Null | Identity | Default |
|---|---|---|---|---|---|
| 1 | id | bigint | no | yes |  |
| 2 | timestamp | datetimeoffset | no |  |  |
| 3 | level | nvarchar(10) | no |  |  |
| 4 | source | nvarchar(100) | no |  |  |
| 5 | message | nvarchar(max) | no |  |  |
| 6 | user | nvarchar(100) | yes |  |  |
| 7 | ip_address | nvarchar(39) | yes |  |  |

## Indexes

None.

## Sample rows (up to 5; secret-like columns masked)

Empty table.
