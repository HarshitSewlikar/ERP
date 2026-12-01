# user_master_web

Rows: 7. Key: PK (id).

## Columns

| # | Column | Type | Null | Identity | Default |
|---|---|---|---|---|---|
| 1 | user_name | nvarchar(100) | no |  |  |
| 2 | role_name | nvarchar(50) | no |  |  |
| 3 | password | nvarchar(128) | no |  |  |
| 4 | last_login | datetimeoffset | yes |  |  |
| 5 | is_superuser | bit | no |  |  |
| 6 | email | nvarchar(254) | no |  |  |
| 7 | profcen_cd | nvarchar(500) | no |  |  |
| 8 | emp_no | nvarchar(20) | yes |  |  |
| 9 | is_active | bit | no |  |  |
| 10 | is_staff | bit | no |  |  |
| 11 | id | int | no | yes |  |
| 12 | role_id | bigint | yes |  |  |

## Indexes

| Name | Type | Unique | Columns |
|---|---|---|---|
| PK_user_master_web | CLUSTERED (PK) | True | id |

## Sample rows (up to 5; secret-like columns masked)

| user_name | role_name | password | last_login | is_superuser | email | profcen_cd | emp_no | is_active | is_staff | id | role_id |
|---|---|---|---|---|---|---|---|---|---|---|---|
| demo.user | administrator | *** | NULL | True |  | 1,2 | NULL | True | True | 1 | 1 |
| demo.md | MD | *** | NULL | False |  | 1 | NULL | True | False | 2 | 2 |
| admin | administrator | *** | NULL | True | admin@demo-engineering.example | 1,2 | NULL | True | True | 3 | 1 |
| md | MD | *** | NULL | False | md@demo-engineering.example | 1,2 | NULL | True | False | 4 | 2 |
| stores | MATERIALS | *** | NULL | False | stores@demo-engineering.example | 1 | NULL | True | False | 5 | 3 |
