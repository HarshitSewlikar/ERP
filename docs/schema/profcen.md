# profcen

Rows: 2. Key: heap / no PK.

## Columns

| # | Column | Type | Null | Identity | Default |
|---|---|---|---|---|---|
| 1 | PROFCEN_CD | nvarchar(3) | no |  |  |
| 2 | DESC | nvarchar(70) | yes |  |  |
| 3 | INUSE_FLAG | nvarchar(1) | yes |  |  |
| 4 | State | nvarchar(30) | yes |  |  |
| 5 | ADD1 | nvarchar(50) | yes |  |  |
| 6 | ADD2 | nvarchar(50) | yes |  |  |
| 7 | CITY | nvarchar(20) | yes |  |  |
| 8 | PIN | nvarchar(10) | yes |  |  |
| 9 | cstno | nvarchar(20) | yes |  |  |
| 10 | cstdt | datetime | yes |  |  |
| 11 | mstno | nvarchar(30) | yes |  |  |
| 12 | mstdt | datetime | yes |  |  |
| 13 | entitle_staxno | nvarchar(30) | yes |  |  |
| 14 | entitle_staxdt | datetime | yes |  |  |
| 15 | CENVAT_COMPULSORY | nvarchar(1) | yes |  |  |
| 16 | COMMISIONRATE | nvarchar(20) | yes |  |  |
| 17 | DIVISION | nvarchar(20) | yes |  |  |
| 18 | RANGE | nvarchar(20) | yes |  |  |
| 19 | ECCNO | nvarchar(20) | yes |  |  |
| 20 | PLANO | nvarchar(50) | yes |  |  |
| 21 | company_name | nvarchar(100) | yes |  |  |
| 22 | woff | nvarchar(20) | yes |  |  |
| 23 | Addcenvat_compulsory | nvarchar(1) | yes |  |  |
| 24 | servicetax_compulsory | nvarchar(1) | yes |  |  |
| 25 | multi_copy | nvarchar(1) | yes |  |  |
| 26 | acc_post_date | datetime | yes |  |  |
| 27 | PHONE | nvarchar(30) | yes |  |  |
| 28 | FAX | nvarchar(10) | yes |  |  |
| 29 | EMAIL | nvarchar(50) | yes |  |  |
| 30 | COUNTRY | nvarchar(20) | yes |  |  |
| 31 | pf_no | nvarchar(20) | yes |  |  |
| 32 | srno | int | yes |  |  |
| 33 | PROFGRP | nvarchar(25) | yes |  |  |
| 34 | common_ser | nvarchar(1) | yes |  |  |
| 35 | GST_Active | nvarchar(1) | yes |  |  |
| 36 | PROV_GST_ID | nvarchar(20) | yes |  |  |
| 37 | GST_NO | nvarchar(20) | yes |  |  |
| 38 | cust_code | nvarchar(4) | yes |  |  |
| 39 | short_desc | nvarchar(10) | yes |  |  |
| 40 | Show_Alert | varchar(1) | yes |  | `('N')` |
| 41 | UseTender | varchar(1) | no |  |  |
| 42 | QRCodePath | varchar(200) | no |  | `('')` |

## Indexes

None.

## Sample rows (up to 5; secret-like columns masked)

| PROFCEN_CD | DESC | INUSE_FLAG | State | ADD1 | ADD2 | CITY | PIN | cstno | cstdt | mstno | mstdt | entitle_staxno | entitle_staxdt | CENVAT_COMPULSORY | COMMISIONRATE | DIVISION | RANGE | ECCNO | PLANO | company_name | woff | Addcenvat_compulsory | servicetax_compulsory | multi_copy | acc_post_date | PHONE | FAX | EMAIL | COUNTRY | pf_no | srno | PROFGRP | common_ser | GST_Active | PROV_GST_ID | GST_NO | cust_code | short_desc | Show_Alert | UseTender | QRCodePath |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Unit 1 - Bhosari | Y | MAHARASHTRA | Plot 12, MIDC Bhosari | Pune | Pune | 411026 | NULL | NULL | NULL | NULL | NULL | NULL | NULL | NULL | NULL | NULL | NULL | NULL | Demo Engineering Pvt Ltd | NULL | NULL | NULL | NULL | NULL | 020-27000000 | NULL | unit1@demo-engineering.example | INDIA | NULL | 1 | NULL | NULL | Y | 27AAGCD0001A1ZO | 27AAGCD0001A1ZO | NULL | BHOSARI | N | N |  |
| 2 | Unit 2 - Chakan | Y | MAHARASHTRA | Plot 45, MIDC Chakan Phase II | Pune | Pune | 410501 | NULL | NULL | NULL | NULL | NULL | NULL | NULL | NULL | NULL | NULL | NULL | NULL | Demo Engineering Pvt Ltd | NULL | NULL | NULL | NULL | NULL | 020-27000000 | NULL | unit2@demo-engineering.example | INDIA | NULL | 2 | NULL | NULL | Y | 27AAGCD0001A2ZN | 27AAGCD0001A2ZN | NULL | CHAKAN | N | N |  |
