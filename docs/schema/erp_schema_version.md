# erp_schema_version

Rows: 6. Key: PK (id).

## Columns

| # | Column | Type | Null | Identity | Default |
|---|---|---|---|---|---|
| 1 | id | bigint | no | yes |  |
| 2 | script_name | nvarchar(120) | no |  |  |
| 3 | checksum | nvarchar(64) | no |  |  |
| 4 | applied_at | datetimeoffset | no |  |  |
| 5 | applied_by | nvarchar(150) | no |  |  |
| 6 | direction | nvarchar(4) | no |  |  |

## Indexes

| Name | Type | Unique | Columns |
|---|---|---|---|
| PK__erp_sche__3213E83FE8A00B88 | CLUSTERED (PK) | True | id |
| UQ__erp_sche__EE9E2F3439CFCB56 | NONCLUSTERED | True | script_name |

## Sample rows (up to 5; secret-like columns masked)

| id | script_name | checksum | applied_at | applied_by | direction |
|---|---|---|---|---|---|
| 1 | 0009_chat_fulltext.sql | a85bb770ebca7052e0b46e04ea15be746fc313f6a006f8d865e0f8f00... | 10/28/2026 11:58:19 +00:00 | Athar | up |
| 2 | 0012_tds_challan_widen.sql | 984e447b6c0aae3ecff6c0743cbf59fab71f069585fd1001959cd824e... | 10/28/2026 11:58:24 +00:00 | Athar | up |
| 3 | 0013_full_final_widen.sql | 36c48630f6c6a4041ed157eea115de75999fecf09e2be188de1842a4d... | 10/28/2026 11:58:29 +00:00 | Athar | up |
| 4 | 0014_cal_mst_dummy_earn_nps.sql | 9e3abc5dc6e700dd6021e6a17bd9b1db0e6fe0b8b1994a2d0e6b8d7b0... | 10/28/2026 11:58:36 +00:00 | Athar | up |
| 5 | 0015_item_supp_detail.sql | c57e43aa31feaa1455c4b65c65e4fcb86b7fc2bc22d32702bfeb15633... | 10/28/2026 11:58:41 +00:00 | Athar | up |
