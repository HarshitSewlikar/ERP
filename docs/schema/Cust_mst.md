# Cust_mst

Rows: 12. Key: heap / no PK.

## Columns

| # | Column | Type | Null | Identity | Default |
|---|---|---|---|---|---|
| 1 | Cust_code | nvarchar(4) | no |  |  |
| 2 | Cust_name | nvarchar(70) | yes |  |  |
| 3 | Cust_add1 | varchar(150) | yes |  |  |
| 4 | Cust_add2 | varchar(150) | yes |  |  |
| 5 | Cust_city | nvarchar(20) | yes |  |  |
| 6 | Cust_Pin | nvarchar(10) | yes |  |  |
| 7 | Cust_state | nvarchar(20) | yes |  |  |
| 8 | Cust_country | nvarchar(20) | yes |  |  |
| 9 | Fax | nvarchar(15) | yes |  |  |
| 10 | Phone | nvarchar(40) | yes |  |  |
| 11 | Email | nvarchar(50) | yes |  |  |
| 12 | Ecc_code | nvarchar(20) | yes |  |  |
| 13 | Exci_range | nvarchar(15) | yes |  |  |
| 14 | Division | nvarchar(15) | yes |  |  |
| 15 | Commsrate | nvarchar(20) | yes |  |  |
| 16 | Our_vend_cd | nvarchar(15) | yes |  |  |
| 17 | Cust_Type | nvarchar(1) | yes |  |  |
| 18 | State_no | nvarchar(30) | yes |  |  |
| 19 | Central_no | nvarchar(30) | yes |  |  |
| 20 | CATEGORY | nvarchar(25) | yes |  |  |
| 21 | PANCODE | nvarchar(30) | yes |  |  |
| 22 | contact_person | nvarchar(50) | yes |  |  |
| 23 | person_desig | nvarchar(30) | yes |  |  |
| 24 | interest_per | float | yes |  | `((0))` |
| 25 | outstanding_limit | float | yes |  | `((0))` |
| 26 | trng_flg | nvarchar(2) | yes |  |  |
| 27 | zone | nvarchar(6) | yes |  |  |
| 28 | Service_tax_no | nvarchar(30) | yes |  |  |
| 29 | cash_disper | float | yes |  | `((0))` |
| 30 | transporter | nvarchar(4) | yes |  |  |
| 31 | insurance_flag | nvarchar(1) | yes |  |  |
| 32 | BANK_NAME | nvarchar(50) | yes |  |  |
| 33 | BANK_ADD1 | nvarchar(50) | yes |  |  |
| 34 | BANK_ADD2 | nvarchar(50) | yes |  |  |
| 35 | CtForm | nvarchar(1) | yes |  |  |
| 36 | inuse_flag | nvarchar(1) | yes |  |  |
| 37 | MultiPO_Inv | nvarchar(1) | yes |  |  |
| 38 | transporter_flag | nvarchar(1) | yes |  |  |
| 39 | trans_acoount_flag | nvarchar(6) | yes |  |  |
| 40 | Inspection_Report | nvarchar(1) | yes |  |  |
| 41 | FP_Name | nvarchar(100) | yes |  |  |
| 42 | FP_Des | nvarchar(50) | yes |  |  |
| 43 | FP_eMail | nvarchar(100) | yes |  |  |
| 44 | FP_PhoneNo | nvarchar(25) | yes |  |  |
| 45 | FP_CellNo | nvarchar(25) | yes |  |  |
| 46 | LH_Name | nvarchar(100) | yes |  |  |
| 47 | LH_Des | nvarchar(50) | yes |  |  |
| 48 | LH_eMail | nvarchar(100) | yes |  |  |
| 49 | LH_PhoneNo | nvarchar(25) | yes |  |  |
| 50 | LH_CellNo | nvarchar(25) | yes |  |  |
| 51 | SQ_Name | nvarchar(100) | yes |  |  |
| 52 | SQ_Des | nvarchar(50) | yes |  |  |
| 53 | SQ_eMail | nvarchar(100) | yes |  |  |
| 54 | SQ_PhoneNo | nvarchar(25) | yes |  |  |
| 55 | SQ_CellNo | nvarchar(25) | yes |  |  |
| 56 | DR_Name | nvarchar(100) | yes |  |  |
| 57 | DR_Des | nvarchar(50) | yes |  |  |
| 58 | DR_eMail | nvarchar(100) | yes |  |  |
| 59 | DR_PhoneNo | nvarchar(25) | yes |  |  |
| 60 | DR_CellNo | nvarchar(25) | yes |  |  |
| 61 | BU_Name | nvarchar(100) | yes |  |  |
| 62 | BU_Des | nvarchar(50) | yes |  |  |
| 63 | BU_eMail | nvarchar(100) | yes |  |  |
| 64 | BU_PhoneNo | nvarchar(25) | yes |  |  |
| 65 | BU_CellNo | nvarchar(25) | yes |  |  |
| 66 | forwarder | nvarchar(200) | yes |  |  |
| 67 | short_name | nvarchar(50) | yes |  |  |
| 68 | tariff_Desc | nvarchar(50) | yes |  |  |
| 69 | company_group | nvarchar(1) | yes |  |  |
| 70 | Multi_Copy | nvarchar(1) | yes |  |  |
| 71 | EDI_Flag | nvarchar(1) | yes |  |  |
| 72 | barcode_invoice_flag | nvarchar(1) | yes |  | `('N')` |
| 73 | dp_flag | nvarchar(1) | yes |  | `('Y')` |
| 74 | ASN_FLAG | nvarchar(1) | yes |  |  |
| 75 | ARN_No | nvarchar(20) | yes |  |  |
| 76 | ARN_DATE | datetime | yes |  |  |
| 77 | PROV_GST_ID | nvarchar(20) | yes |  |  |
| 78 | GST_NO | nvarchar(20) | yes |  |  |
| 79 | Plant_Code | nvarchar(10) | yes |  |  |
| 80 | OtherOA_Flag | nvarchar(1) | yes |  |  |
| 81 | Digital_Sign | nvarchar(1) | no |  | `('N')` |
| 82 | Route_Id | int | no |  | `((0))` |
| 83 | SubRoute_Id | int | no |  | `((0))` |
| 84 | MembershipId | varchar(10) | no |  | `('')` |
| 85 | created_at | datetime | yes |  |  |
| 86 | Distance | float | no |  | `((0))` |
| 87 | Delivery_SchFlag | varchar(1) | no |  | `('N')` |
| 88 | ECS_Days | int | no |  | `((0))` |
| 89 | GIN_POCheck | varchar(1) | yes |  |  |
| 90 | Group_Id | tinyint | no |  | `((0))` |
| 91 | sp_Group_Id | smallint | no |  | `((0))` |
| 92 | Plan_SrNo | int | no |  | `((99))` |

## Indexes

None.

## Sample rows (up to 5; secret-like columns masked)

| Cust_code | Cust_name | Cust_add1 | Cust_add2 | Cust_city | Cust_Pin | Cust_state | Cust_country | Fax | Phone | Email | Ecc_code | Exci_range | Division | Commsrate | Our_vend_cd | Cust_Type | State_no | Central_no | CATEGORY | PANCODE | contact_person | person_desig | interest_per | outstanding_limit | trng_flg | zone | Service_tax_no | cash_disper | transporter | insurance_flag | BANK_NAME | BANK_ADD1 | BANK_ADD2 | CtForm | inuse_flag | MultiPO_Inv | transporter_flag | trans_acoount_flag | Inspection_Report | FP_Name | FP_Des | FP_eMail | FP_PhoneNo | FP_CellNo | LH_Name | LH_Des | LH_eMail | LH_PhoneNo | LH_CellNo | SQ_Name | SQ_Des | SQ_eMail | SQ_PhoneNo | SQ_CellNo | DR_Name | DR_Des | DR_eMail | DR_PhoneNo | DR_CellNo | BU_Name | BU_Des | BU_eMail | BU_PhoneNo | BU_CellNo | forwarder | short_name | tariff_Desc | company_group | Multi_Copy | EDI_Flag | barcode_invoice_flag | dp_flag | ASN_FLAG | ARN_No | ARN_DATE | PROV_GST_ID | GST_NO | Plant_Code | OtherOA_Flag | Digital_Sign | Route_Id | SubRoute_Id | MembershipId | created_at | Distance | Delivery_SchFlag | ECS_Days | GIN_POCheck | Group_Id | sp_Group_Id | Plan_SrNo |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| W001 | Western Auto Components | Industrial Area |  | Pune |  | MAHARASHTRA | INDIA |  |  |  |  |  |  |  |  | D |  |  |  |  |  |  | 0 | 0 | M |  |  | 0 |  |  |  |  |  | N | Y | N |  |  | N |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | NULL | N | N | N | N | Y | N |  | 2026-11-30 00.00.00 | 27AAGCW2201A1Z5 | 27AAGCW2201A1Z5 | NULL | NULL | N | 0 | 0 |  | 2026-11-30 21.18.50 | 0 | N | 0 | NULL | 0 | 0 | 99 |
| C001 | Chakan Motors | Industrial Area |  | Chakan |  | MAHARASHTRA | INDIA |  |  |  |  |  |  |  |  | D |  |  |  |  |  |  | 0 | 0 | M |  |  | 0 |  |  |  |  |  | N | Y | N |  |  | N |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | NULL | N | N | N | N | Y | N |  | 2026-11-30 00.00.00 | 27AAGCC2202B1Z5 | 27AAGCC2202B1Z5 | NULL | NULL | N | 0 | 0 |  | 2026-11-30 21.18.50 | 0 | N | 0 | NULL | 0 | 0 | 99 |
| R001 | Ranjangaon Tractors | Industrial Area |  | Ranjangaon |  | MAHARASHTRA | INDIA |  |  |  |  |  |  |  |  | D |  |  |  |  |  |  | 0 | 0 | M |  |  | 0 |  |  |  |  |  | N | Y | N |  |  | N |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | NULL | N | N | N | N | Y | N |  | 2026-11-30 00.00.00 | 27AAGCR2203C1Z5 | 27AAGCR2203C1Z5 | NULL | NULL | N | 0 | 0 |  | 2026-11-30 21.18.50 | 0 | N | 0 | NULL | 0 | 0 | 99 |
| N001 | Nashik Pumps | Industrial Area |  | Nashik |  | MAHARASHTRA | INDIA |  |  |  |  |  |  |  |  | D |  |  |  |  |  |  | 0 | 0 | M |  |  | 0 |  |  |  |  |  | N | Y | N |  |  | N |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | NULL | N | N | N | N | Y | N |  | 2026-11-30 00.00.00 | 27AAGCN2204D1Z5 | 27AAGCN2204D1Z5 | NULL | NULL | N | 0 | 0 |  | 2026-11-30 21.18.50 | 0 | N | 0 | NULL | 0 | 0 | 99 |
| S001 | Satara Engineering | Industrial Area |  | Satara |  | MAHARASHTRA | INDIA |  |  |  |  |  |  |  |  | D |  |  |  |  |  |  | 0 | 0 | M |  |  | 0 |  |  |  |  |  | N | Y | N |  |  | N |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  |  | NULL | N | N | N | N | Y | N |  | 2026-11-30 00.00.00 | 27AAGCS2205E1Z5 | 27AAGCS2205E1Z5 | NULL | NULL | N | 0 | 0 |  | 2026-11-30 21.18.51 | 0 | N | 0 | NULL | 0 | 0 | 99 |
