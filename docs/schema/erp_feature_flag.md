# erp_feature_flag

Rows: 23. Key: PK (id).

## Columns

| # | Column | Type | Null | Identity | Default |
|---|---|---|---|---|---|
| 1 | id | bigint | no | yes |  |
| 2 | key | nvarchar(64) | no |  |  |
| 3 | profcen_cd | nvarchar(10) | yes |  |  |
| 4 | enabled | bit | no |  |  |
| 5 | note | nvarchar(200) | no |  |  |
| 6 | updated_by | nvarchar(150) | no |  |  |
| 7 | updated_at | datetimeoffset | no |  |  |

## Indexes

| Name | Type | Unique | Columns |
|---|---|---|---|
| PK__erp_feat__3213E83FE4FF65DB | CLUSTERED (PK) | True | id |
| uniq_erp_feature_flag_key_profcen | NONCLUSTERED | True | key, profcen_cd |

## Sample rows (up to 5; secret-like columns masked)

| id | key | profcen_cd | enabled | note | updated_by | updated_at |
|---|---|---|---|---|---|---|
| 1 | menu_route_from_server | NULL | False | seeded by core/0005 | migration | 09/13/2026 11:48:38 +00:00 |
| 2 | po_v2_api | NULL | False | seeded by core/0005 | migration | 09/13/2026 11:48:38 +00:00 |
| 3 | invoice_service_v2 | NULL | False | seeded by core/0005 | migration | 09/13/2026 11:48:38 +00:00 |
| 4 | envelope_v2 | NULL | False | seeded by core/0005 | migration | 09/13/2026 11:48:38 +00:00 |
| 5 | password_reset | NULL | True | on by core/0017 (audit-2 prompt 06) | migration | 09/26/2026 08:23:50 +00:00 |
