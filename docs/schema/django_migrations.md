# django_migrations

Rows: 131. Key: heap / no PK.

## Columns

| # | Column | Type | Null | Identity | Default |
|---|---|---|---|---|---|
| 1 | id | bigint | no | yes |  |
| 2 | app | nvarchar(255) | no |  |  |
| 3 | name | nvarchar(255) | no |  |  |
| 4 | applied | datetimeoffset | no |  |  |

## Indexes

None.

## Sample rows (up to 5; secret-like columns masked)

| id | app | name | applied |
|---|---|---|---|
| 1 | contenttypes | 0001_initial | 04/28/2026 13:16:57 +00:00 |
| 2 | contenttypes | 0002_remove_content_type_name | 04/28/2026 13:18:17 +00:00 |
| 3 | auth | 0001_initial | 04/28/2026 13:18:25 +00:00 |
| 4 | auth | 0002_alter_permission_name_max_length | 04/28/2026 13:18:25 +00:00 |
| 5 | auth | 0003_alter_user_email_max_length | 04/28/2026 13:18:25 +00:00 |
