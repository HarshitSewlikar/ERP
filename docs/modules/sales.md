# Sales

`GET /api/sales/dashboard/` needs View on `SalesDashboard`. Invoice value is `NET_AMT` for the session unit, excluding cancelled invoices and `RCMINV`. The order book is open order-acceptance quantity times rate. Top customers and weekly billing use the same invoices. "My unprinted invoices" is the signed-in user's own rows. Order acceptances awaiting approval need View on `frmOAApproval`.
