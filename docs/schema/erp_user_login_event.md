# erp_user_login_event

Rows: 0. Key: PK (id).

## Columns

| # | Column | Type | Null | Identity | Default |
|---|---|---|---|---|---|
| 1 | id | bigint | no | yes |  |
| 2 | at | datetimeoffset | no |  |  |
| 3 | user_id | int | yes |  |  |
| 4 | user_name | nvarchar(150) | no |  |  |
| 5 | event | nvarchar(20) | no |  |  |
| 6 | detail | nvarchar(40) | no |  |  |
| 7 | ip | nvarchar(45) | no |  |  |
| 8 | user_agent | nvarchar(300) | no |  |  |
| 9 | session_id | nvarchar(32) | no |  |  |
| 10 | profcen_cd | nvarchar(10) | no |  |  |
| 11 | financial_year | nvarchar(30) | no |  |  |
| 12 | request_id | nvarchar(64) | no |  |  |

## Indexes

| Name | Type | Unique | Columns |
|---|---|---|---|
| erp_login_event_name | NONCLUSTERED | False | user_name |
| erp_login_event_user_at | NONCLUSTERED | False | user_id, at |
| erp_user_login_event_at_f8991ea2 | NONCLUSTERED | False | at |
| erp_user_login_event_session_id_594ef7e6 | NONCLUSTERED | False | session_id |
| PK__erp_user__3213E83F12495D12 | CLUSTERED (PK) | True | id |

## Sample rows (up to 5; secret-like columns masked)

Empty table.
