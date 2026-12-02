# MIS

One screen, `frmMISInfo`. `GET /api/mis/summary/` lists tabs. A tab is shown unless `Module_Info.AFlag` for that name exists and is not `Y`. Setting PayRoll to `Y` adds the Payroll tab with no code change.

`GET /api/mis/summary/<tab>/` returns Sales, Material and Accounting from Appendix C. Reports, Budget and Budget(Acc) say they are not built in the trainee version. Numbers are numbers with a format. A missing source is a note. Each tab is cached for five minutes; `refresh=1` recomputes it. Reading MIS writes nothing.
