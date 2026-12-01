# erp_audit_diff

Rows: 397. Key: PK (id).

## Columns

| # | Column | Type | Null | Identity | Default |
|---|---|---|---|---|---|
| 1 | id | bigint | no | yes |  |
| 2 | module | nvarchar(50) | no |  |  |
| 3 | doc_no | nvarchar(50) | no |  |  |
| 4 | event | nvarchar(20) | no |  |  |
| 5 | user_id | nvarchar(150) | no |  |  |
| 6 | profcen_cd | nvarchar(3) | no |  |  |
| 7 | before | nvarchar(max) | yes |  |  |
| 8 | after | nvarchar(max) | yes |  |  |
| 9 | created_at | datetimeoffset | no |  |  |
| 10 | chain_seq | bigint | yes |  |  |
| 11 | ip | nvarchar(45) | no |  |  |
| 12 | prev_hash | nvarchar(64) | no |  |  |
| 13 | request_id | nvarchar(64) | no |  |  |
| 14 | row_hash | nvarchar(64) | no |  |  |

## Indexes

| Name | Type | Unique | Columns |
|---|---|---|---|
| erp_audit_d_created_667b19_idx | NONCLUSTERED | False | created_at |
| erp_audit_d_module_799c4b_idx | NONCLUSTERED | False | module, doc_no |
| erp_audit_diff_chain_seq_9c82e608 | NONCLUSTERED | False | chain_seq |
| PK__erp_audi__3213E83F04EF360E | CLUSTERED (PK) | True | id |

## Check constraints

- `(isjson([after])=(1))`
- `(isjson([before])=(1))`

## Sample rows (up to 5; secret-like columns masked)

| id | module | doc_no | event | user_id | profcen_cd | before | after | created_at | chain_seq | ip | prev_hash | request_id | row_hash |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Item Master | RMGEN0001 | ADD | demo.user | 1 | NULL | {"item_code": "RMGEN0001", "catg_code": "RM", "subcatg_co... | 11/30/2026 15:48:48 +00:00 | NULL | 127.0.0.1 | *** | 65282102981c401cb6fe906491bf1358 | *** |
| 2 | Item Master | RMGEN0002 | ADD | demo.user | 1 | NULL | {"item_code": "RMGEN0002", "catg_code": "RM", "subcatg_co... | 11/30/2026 15:48:48 +00:00 | NULL | 127.0.0.1 | *** | e49cf3af9dc649cdb1cf1495fb5c05a8 | *** |
| 3 | Item Master | RMGEN0003 | ADD | demo.user | 1 | NULL | {"item_code": "RMGEN0003", "catg_code": "RM", "subcatg_co... | 11/30/2026 15:48:48 +00:00 | NULL | 127.0.0.1 | *** | ae0ce1c6ebee42bc9b0ae572abb142d8 | *** |
| 4 | Item Master | RMGEN0004 | ADD | demo.user | 1 | NULL | {"item_code": "RMGEN0004", "catg_code": "RM", "subcatg_co... | 11/30/2026 15:48:48 +00:00 | NULL | 127.0.0.1 | *** | 40ecfc0c287f407fbb876c9755adb3c1 | *** |
| 5 | Item Master | RMGEN0005 | ADD | demo.user | 1 | NULL | {"item_code": "RMGEN0005", "catg_code": "RM", "subcatg_co... | 11/30/2026 15:48:48 +00:00 | NULL | 127.0.0.1 | *** | b307c9c28b9b4384aaf4c16d98b56bf3 | *** |
