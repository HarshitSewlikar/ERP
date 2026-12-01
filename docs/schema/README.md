# Schema dictionary

Generated from `erp_training_demo` on 2026-12-01 12.54. Do not edit by hand; rerun `scripts/schema-dictionary.ps1`.

| Table | Rows | Key | Columns |
|---|---|---|---|
| [user_master_web](user_master_web.md) | 7 | PK (id) | 12 |
| [user_profcen](user_profcen.md) | 12 | heap / no PK | 4 |
| [role_master_web](role_master_web.md) | 5 | heap / no PK | 9 |
| [right_master_web](right_master_web.md) | 197 | heap / no PK | 10 |
| [erp_right_flags](erp_right_flags.md) | 195 | PK (id) | 8 |
| [erp_user_right](erp_user_right.md) | 0 | PK (id) | 14 |
| [erp_admin_capability_grant](erp_admin_capability_grant.md) | 31 | PK (id) | 7 |
| [Menu_Master](Menu_Master.md) | 1014 | heap / no PK | 14 |
| [profcen](profcen.md) | 2 | heap / no PK | 42 |
| [Finance_year](Finance_year.md) | 2 | heap / no PK | 4 |
| [PARAMETER](PARAMETER.md) | 1 | heap / no PK | 76 |
| [erp_feature_flag](erp_feature_flag.md) | 23 | PK (id) | 7 |
| [erp_admin_policy](erp_admin_policy.md) | 1 | PK (id) | 6 |
| [erp_user_login_event](erp_user_login_event.md) | 0 | PK (id) | 12 |
| [erp_login_lockout](erp_login_lockout.md) | 0 | PK (user_name) | 5 |
| [erp_user_account](erp_user_account.md) | 0 | PK (user_id) | 14 |
| [erp_user_status_history](erp_user_status_history.md) | 0 | PK (id) | 10 |
| [token_blacklist_outstandingtoken](token_blacklist_outstandingtoken.md) | 0 | heap / no PK | 6 |
| [token_blacklist_blacklistedtoken](token_blacklist_blacklistedtoken.md) | 0 | heap / no PK | 3 |
| [erp_admin_audit](erp_admin_audit.md) | 0 | PK (id) | 20 |
| [erp_audit_diff](erp_audit_diff.md) | 397 | PK (id) | 14 |
| [audit](audit.md) | 294 | heap / no PK | 7 |
| [docsr_material](docsr_material.md) | 12 | heap / no PK | 9 |
| [docsr_sales](docsr_sales.md) | 9 | heap / no PK | 9 |
| [Docsr](Docsr.md) | 9 | heap / no PK | 9 |
| [Module_Info](Module_Info.md) | 11 | heap / no PK | 4 |
| [erp_approval_grant](erp_approval_grant.md) | 0 | PK (id) | 16 |
| [erp_rights_snapshot](erp_rights_snapshot.md) | 0 | PK (id) | 8 |
| [erp_rights_change_event](erp_rights_change_event.md) | 0 | PK (id) | 8 |
| [erp_rights_change_item](erp_rights_change_item.md) | 0 | PK (id) | 7 |
| [erp_idempotency_key](erp_idempotency_key.md) | 0 | PK (id) | 7 |
| [erp_schema_version](erp_schema_version.md) | 6 | PK (id) | 6 |
| [erp_password_reset](erp_password_reset.md) | 0 | PK (id) | 10 |
| [erp_role_template](erp_role_template.md) | 0 | PK (id) | 9 |
| [admin_panel_adminsetting](admin_panel_adminsetting.md) | 1 | heap / no PK | 7 |
| [admin_panel_systemlog](admin_panel_systemlog.md) | 0 | heap / no PK | 7 |
| [django_migrations](django_migrations.md) | 131 | heap / no PK | 4 |
| [django_content_type](django_content_type.md) | 89 | heap / no PK | 3 |
| [django_session](django_session.md) | 0 | PK (session_key) | 3 |
| [material_para](material_para.md) | 2 | heap / no PK | 24 |
| [close_financialyear](close_financialyear.md) | 0 | heap / no PK | 7 |
| [close_material](close_material.md) | 5 | heap / no PK | 6 |
| [Po_head](Po_head.md) | 22 | PK (PO_NO, PO_DATE, PROFCEN_CD) | 50 |
| [Gin_head](Gin_head.md) | 21 | PK (GIN_NO, GIN_DATE, PROFCEN_CD) | 70 |
| [GIN_TYPE](GIN_TYPE.md) | 1 | heap / no PK | 19 |
| [INVOICE_HED](INVOICE_HED.md) | 23 | PK (INV_DT, INV_NO, INV_TYPE, SALES_TYPE, profcen_cd) | 99 |
| [Inv_type](Inv_type.md) | 2 | heap / no PK | 14 |
| [Custpo_hed](Custpo_hed.md) | 23 | heap / no PK | 34 |
| [Custpo_det](Custpo_det.md) | 23 | heap / no PK | 43 |
| [Cust_mst](Cust_mst.md) | 12 | heap / no PK | 92 |
| [sales_summary](sales_summary.md) | 3 | heap / no PK | 8 |
| [Stock](Stock.md) | 30 | heap / no PK | 24 |
| [Item](Item.md) | 20 | PK (ITEM_CODE) | 68 |
| [Category](Category.md) | 2 | heap / no PK | 6 |
| [WorkInProcessMaster](WorkInProcessMaster.md) | 40 | PK (Item_code, Dept_Code, Item_Idnt, Period, profcen_cd, BATCH_NO, kanbanno) | 22 |
| [DEPT](DEPT.md) | 9 | PK (DEPT_CODE) | 9 |
| [item_rate_mast](item_rate_mast.md) | 20 | heap / no PK | 9 |
| [Wip_rate_master](Wip_rate_master.md) | 0 | heap / no PK | 3 |
| [FAPARA](FAPARA.md) | 1 | heap / no PK | 62 |
| [gl_master](gl_master.md) | 26 | PK (yyyy_mm, acc_code, profcen_cd) | 7 |
| [Bank_master](Bank_master.md) | 1 | heap / no PK | 24 |
