# Materials

`GET /api/materials/dashboard/` needs View on `MaterialsDashboard`. Each figure also needs View on its own screen: purchase-order approval, GIN inspection, the purchase order, or the GIN. A figure without that View is left out.

Counts and money are for the session unit and financial year. Purchase-order value is the sum of `BASIC_AMT` on printed, non-draft orders. Receipts are the last eight weeks of billable GINs.
