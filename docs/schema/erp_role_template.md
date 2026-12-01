# erp_role_template

Rows: 0. Key: PK (id).

## Columns

| # | Column | Type | Null | Identity | Default |
|---|---|---|---|---|---|
| 1 | id | bigint | no | yes |  |
| 2 | name | nvarchar(80) | no |  |  |
| 3 | description | nvarchar(300) | no |  |  |
| 4 | source | nvarchar(10) | no |  |  |
| 5 | source_role | nvarchar(50) | no |  |  |
| 6 | rights | nvarchar(max) | no |  |  |
| 7 | created_by | nvarchar(150) | no |  |  |
| 8 | created_at | datetimeoffset | no |  |  |
| 9 | updated_at | datetimeoffset | no |  |  |

## Indexes

| Name | Type | Unique | Columns |
|---|---|---|---|
| PK__erp_role__3213E83FAF941C92 | CLUSTERED (PK) | True | id |
| UQ__erp_role__72E12F1BE4CEE8A8 | NONCLUSTERED | True | name |

## Check constraints

- `(isjson([rights])=(1))`

## Sample rows (up to 5; secret-like columns masked)

Empty table.
