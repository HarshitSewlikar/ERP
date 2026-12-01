# erp_user_right

Rows: 0. Key: PK (id).

## Columns

| # | Column | Type | Null | Identity | Default |
|---|---|---|---|---|---|
| 1 | id | bigint | no | yes |  |
| 2 | user_id | int | no |  |  |
| 3 | menu_id | int | no |  |  |
| 4 | profcen_cd | nvarchar(3) | no |  |  |
| 5 | view_right | nvarchar(1) | yes |  |  |
| 6 | add_right | nvarchar(1) | yes |  |  |
| 7 | edit_right | nvarchar(1) | yes |  |  |
| 8 | delete_right | nvarchar(1) | yes |  |  |
| 9 | print_right | nvarchar(1) | yes |  |  |
| 10 | approve_right | nvarchar(1) | yes |  |  |
| 11 | updated_by | nvarchar(150) | no |  |  |
| 12 | updated_at | datetimeoffset | no |  |  |
| 13 | pdf_right | nvarchar(1) | yes |  |  |
| 14 | excel_right | nvarchar(1) | yes |  |  |

## Indexes

| Name | Type | Unique | Columns |
|---|---|---|---|
| erp_user_right_user_id_ae2f4469 | NONCLUSTERED | False | user_id |
| PK__erp_user__3213E83F9E3A9C2F | CLUSTERED (PK) | True | id |
| uniq_erp_user_right | NONCLUSTERED | True | user_id, menu_id, profcen_cd |

## Sample rows (up to 5; secret-like columns masked)

Empty table.
