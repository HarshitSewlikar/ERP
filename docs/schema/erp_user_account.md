# erp_user_account

Rows: 0. Key: PK (user_id).

## Columns

| # | Column | Type | Null | Identity | Default |
|---|---|---|---|---|---|
| 1 | user_id | int | no |  |  |
| 2 | must_change_password | bit | no |  |  |
| 3 | must_change_set_at | datetimeoffset | yes |  |  |
| 4 | must_change_set_by | nvarchar(150) | no |  |  |
| 5 | password_changed_at | datetimeoffset | yes |  |  |
| 6 | updated_at | datetimeoffset | no |  |  |
| 7 | mfa_device_epoch | int | no |  |  |
| 8 | mfa_enabled_at | datetimeoffset | yes |  |  |
| 9 | mfa_last_step | bigint | yes |  |  |
| 10 | mfa_recovery | nvarchar(max) | no |  |  |
| 11 | mfa_required_since | datetimeoffset | yes |  |  |
| 12 | mfa_secret | nvarchar(max) | no |  |  |
| 13 | passkey_user_handle | nvarchar(64) | no |  |  |
| 14 | passkeys | nvarchar(max) | no |  |  |

## Indexes

| Name | Type | Unique | Columns |
|---|---|---|---|
| erp_user_account_passkey_user_handle_891cc6fe | NONCLUSTERED | False | passkey_user_handle |
| PK__erp_user__B9BE370FAC9B9E80 | CLUSTERED (PK) | True | user_id |

## Check constraints

- `(isjson([mfa_recovery])=(1))`
- `(isjson([passkeys])=(1))`

## Sample rows (up to 5; secret-like columns masked)

Empty table.
