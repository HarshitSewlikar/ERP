# django_session

Rows: 0. Key: PK (session_key).

## Columns

| # | Column | Type | Null | Identity | Default |
|---|---|---|---|---|---|
| 1 | session_key | nvarchar(40) | no |  |  |
| 2 | session_data | nvarchar(max) | no |  |  |
| 3 | expire_date | datetimeoffset | no |  |  |

## Indexes

| Name | Type | Unique | Columns |
|---|---|---|---|
| django_session_expire_date_a5c62663 | NONCLUSTERED | False | expire_date |
| PK__django_s__B3BA0F1FF9FABC2F | CLUSTERED (PK) | True | session_key |

## Sample rows (up to 5; secret-like columns masked)

Empty table.
