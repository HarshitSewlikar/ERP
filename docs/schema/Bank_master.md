# Bank_master

Rows: 1. Key: heap / no PK.

## Columns

| # | Column | Type | Null | Identity | Default |
|---|---|---|---|---|---|
| 1 | Bank_code | nvarchar(6) | yes |  |  |
| 2 | Bank_name | nvarchar(50) | yes |  |  |
| 3 | Bank_add1 | nvarchar(30) | yes |  |  |
| 4 | Bank_add2 | nvarchar(30) | yes |  |  |
| 5 | Bank_add3 | nvarchar(30) | yes |  |  |
| 6 | Phone | nvarchar(15) | yes |  |  |
| 7 | fax | nvarchar(10) | yes |  |  |
| 8 | email | nvarchar(50) | yes |  |  |
| 9 | pin | nvarchar(6) | yes |  |  |
| 10 | Cheque_flag | nvarchar(1) | yes |  |  |
| 11 | OD_flag | nvarchar(1) | yes |  |  |
| 12 | OD_amt | float | yes |  |  |
| 13 | Acc_code | nvarchar(6) | yes |  |  |
| 14 | Use_flag | nvarchar(1) | yes |  |  |
| 15 | LC_Flag | nvarchar(1) | yes |  |  |
| 16 | CC_Flag | nvarchar(1) | yes |  |  |
| 17 | LC_Limit_Amt | nvarchar(255) | yes |  |  |
| 18 | CC_Limit_Amt | nvarchar(255) | yes |  |  |
| 19 | Bank_Acc_Code | nvarchar(25) | yes |  |  |
| 20 | Account_Type | nvarchar(15) | yes |  |  |
| 21 | Bank_Abbrv | nvarchar(10) | yes |  |  |
| 22 | RTGS_Limit | nvarchar(50) | yes |  |  |
| 23 | branch | nvarchar(50) | yes |  |  |
| 24 | Emp_Bank | varchar(1) | no |  | `('N')` |

## Indexes

None.

## Sample rows (up to 5; secret-like columns masked)

| Bank_code | Bank_name | Bank_add1 | Bank_add2 | Bank_add3 | Phone | fax | email | pin | Cheque_flag | OD_flag | OD_amt | Acc_code | Use_flag | LC_Flag | CC_Flag | LC_Limit_Amt | CC_Limit_Amt | Bank_Acc_Code | Account_Type | Bank_Abbrv | RTGS_Limit | branch | Emp_Bank |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| BK0001 | Demo Bank | NULL | NULL | NULL | NULL | NULL | NULL | NULL | Y | NULL | NULL | BK0001 | Y | NULL | NULL | NULL | NULL | NULL | NULL | NULL | NULL | NULL | N |
