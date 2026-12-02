import { moduleRoute } from './moduleRoute'

/** Admin screens. Paths are the route_path values stored on Menu_Master; menuCode is Form_Name. */
export const adminRoute = moduleRoute('admin', [
  { path: 'admindashboard', menuCode: 'AdminDashboard' },
  { path: 'usermanagement', menuCode: 'UserManagement' },
  { path: 'rolemanagement', menuCode: 'RoleManagement' },
  { path: 'menumanagement', menuCode: 'MenuManagement' },
  { path: 'masters/profit-centres', menuCode: 'ProfitCentreMaster' },
  { path: 'masters/financial-years', menuCode: 'FinancialYearMaster' },
  { path: 'masters/company', menuCode: 'CompanyMaster' },
  { path: 'rightsmanagement', menuCode: 'RightsManagement' },
  { path: 'transactions/numbering', menuCode: 'DocumentNumbering' },
  { path: 'transactions/feature-switches', menuCode: 'FeatureSwitches' },
  { path: 'reports/users', menuCode: 'rptAdminUserList' },
  { path: 'reports/rights', menuCode: 'rptAdminRights' },
  { path: 'reports/login-history', menuCode: 'rptAdminLoginHistory' },
  { path: 'systemlogs', menuCode: 'SystemLogs' },
])
