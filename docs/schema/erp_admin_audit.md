# erp_admin_audit

Rows: 0. Key: PK (id).

## Columns

| # | Column | Type | Null | Identity | Default |
|---|---|---|---|---|---|
| 1 | id | bigint | no | yes |  |
| 2 | at | datetimeoffset | no |  |  |
| 3 | actor_id | int | yes |  |  |
| 4 | actor_name | nvarchar(150) | no |  |  |
| 5 | capability | nvarchar(64) | no |  |  |
| 6 | action | nvarchar(40) | no |  |  |
| 7 | target_type | nvarchar(40) | no |  |  |
| 8 | target_id | nvarchar(150) | no |  |  |
| 9 | target_label | nvarchar(200) | no |  |  |
| 10 | before | nvarchar(max) | yes |  |  |
| 11 | after | nvarchar(max) | yes |  |  |
| 12 | changes | nvarchar(max) | yes |  |  |
| 13 | reason | nvarchar(500) | no |  |  |
| 14 | request_id | nvarchar(64) | no |  |  |
| 15 | ip | nvarchar(45) | no |  |  |
| 16 | method | nvarchar(10) | no |  |  |
| 17 | path | nvarchar(300) | no |  |  |
| 18 | profcen_cd | nvarchar(10) | no |  |  |
| 19 | prev_hash | nvarchar(64) | no |  |  |
| 20 | row_hash | nvarchar(64) | no |  |  |

## Indexes

| Name | Type | Unique | Columns |
|---|---|---|---|
| erp_admin_audit_actor | NONCLUSTERED | False | actor_name |
| erp_admin_audit_at_38a9f384 | NONCLUSTERED | False | at |
| erp_admin_audit_capability | NONCLUSTERED | False | capability |
| erp_admin_audit_target | NONCLUSTERED | False | target_type, target_id |
| PK__erp_admi__3213E83FE93641E4 | CLUSTERED (PK) | True | id |

## Check constraints

- `(isjson([after])=(1))`
- `(isjson([before])=(1))`
- `(isjson([changes])=(1))`

## Sample rows (up to 5; secret-like columns masked)

Empty table.
