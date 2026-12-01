# erp_admin_capability_grant

Rows: 31. Key: PK (id).

## Columns

| # | Column | Type | Null | Identity | Default |
|---|---|---|---|---|---|
| 1 | id | bigint | no | yes |  |
| 2 | role_id | int | no |  |  |
| 3 | role_name | nvarchar(50) | no |  |  |
| 4 | capability | nvarchar(64) | no |  |  |
| 5 | granted_by | nvarchar(150) | no |  |  |
| 6 | granted_at | datetimeoffset | no |  |  |
| 7 | note | nvarchar(200) | no |  |  |

## Indexes

| Name | Type | Unique | Columns |
|---|---|---|---|
| erp_admin_cap_grant_role_cap | NONCLUSTERED | True | role_id, capability |
| erp_admin_capability_grant_role_id_fa896745 | NONCLUSTERED | False | role_id |
| PK__erp_admi__3213E83F1CACB52F | CLUSTERED (PK) | True | id |

## Sample rows (up to 5; secret-like columns masked)

| id | role_id | role_name | capability | granted_by | granted_at | note |
|---|---|---|---|---|---|---|
| 1 | 1 | administrator | chat.use | chat default | 11/30/2026 15:26:59 +00:00 | chat.use is held by every role unless an admin removes it... |
| 2 | 1 | administrator | admin.home | manage.py setup_installation | 11/30/2026 15:26:59 +00:00 |  |
| 3 | 1 | administrator | admin.menus.manage | manage.py setup_installation | 11/30/2026 15:26:59 +00:00 |  |
| 4 | 1 | administrator | admin.numbering.manage | manage.py setup_installation | 11/30/2026 15:26:59 +00:00 |  |
| 5 | 1 | administrator | admin.numbering.reset_approve | manage.py setup_installation | 11/30/2026 15:26:59 +00:00 |  |
