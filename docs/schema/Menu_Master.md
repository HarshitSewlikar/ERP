# Menu_Master

Rows: 1014. Key: heap / no PK.

## Columns

| # | Column | Type | Null | Identity | Default |
|---|---|---|---|---|---|
| 1 | Menu_id | int | no |  |  |
| 2 | Menu_Name | nvarchar(100) | no |  |  |
| 3 | Module | nvarchar(20) | no |  |  |
| 4 | Menu_Level | int | no |  |  |
| 5 | Parent_Id | nvarchar(50) | no |  |  |
| 6 | IsHide | nvarchar(1) | no |  |  |
| 7 | Form_Name | nvarchar(255) | yes |  |  |
| 8 | CheckRight | nvarchar(1) | no |  |  |
| 9 | Sr_no | int | no |  |  |
| 10 | AddSeperator | nvarchar(1) | no |  |  |
| 11 | Menu_Type | nvarchar(1) | no |  |  |
| 12 | Is_Report | nvarchar(1) | no |  |  |
| 13 | form_desc | varchar(200) | yes |  |  |
| 14 | route_path | nvarchar(200) | yes |  |  |

## Indexes

None.

## Sample rows (up to 5; secret-like columns masked)

| Menu_id | Menu_Name | Module | Menu_Level | Parent_Id | IsHide | Form_Name | CheckRight | Sr_no | AddSeperator | Menu_Type | Is_Report | form_desc | route_path |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Materials | materials | 0 |  | N |  | 1 | 1 | N | 0 | 0 | Materials Management | NULL |
| 2 | Sales | sales | 0 |  | N |  | 1 | 2 | N | 0 | 0 | Sales Management | NULL |
| 3 | Dashboard | dashboard | 0 |  | N |  | 1 | 3 | N | 0 | 0 | Dashboard | NULL |
| 4 | Admin | admin | 0 |  | N |  | 1 | 4 | N | 0 | 0 | Administration | NULL |
| 5 | Master | materials | 1 | 1 | N |  | 1 | 1 | N | 0 | 0 | Materials Master Data | NULL |
