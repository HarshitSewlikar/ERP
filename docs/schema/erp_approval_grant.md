# erp_approval_grant

Rows: 0. Key: PK (id).

## Columns

| # | Column | Type | Null | Identity | Default |
|---|---|---|---|---|---|
| 1 | id | bigint | no | yes |  |
| 2 | user_id | int | no |  |  |
| 3 | user_name | nvarchar(150) | no |  |  |
| 4 | doc_type | nvarchar(30) | no |  |  |
| 5 | sub_type | nvarchar(30) | yes |  |  |
| 6 | profcen_cd | nvarchar(10) | yes |  |  |
| 7 | max_amount | numeric(18,2) | yes |  |  |
| 8 | valid_from | date | no |  |  |
| 9 | valid_to | date | yes |  |  |
| 10 | enabled | bit | no |  |  |
| 11 | granted_by | nvarchar(150) | no |  |  |
| 12 | granted_at | datetimeoffset | no |  |  |
| 13 | reason | nvarchar(500) | no |  |  |
| 14 | revoked_by | nvarchar(150) | no |  |  |
| 15 | revoked_at | datetimeoffset | yes |  |  |
| 16 | revoke_reason | nvarchar(500) | no |  |  |

## Indexes

| Name | Type | Unique | Columns |
|---|---|---|---|
| erp_approval_grant_user_doc | NONCLUSTERED | False | user_id, doc_type |
| PK__erp_appr__3213E83F0C9CE6F7 | CLUSTERED (PK) | True | id |

## Sample rows (up to 5; secret-like columns masked)

Empty table.
