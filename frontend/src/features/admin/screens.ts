const FORMS: Record<string, string> = {
  ADMINDASHBOARD: 'dashboard',
  USERMANAGEMENT: 'users',
  ROLEMANAGEMENT: 'roles',
  MENUMANAGEMENT: 'menus',
  PROFITCENTREMASTER: 'centres',
  FINANCIALYEARMASTER: 'years',
  COMPANYMASTER: 'company',
  FEATURESWITCHES: 'switches',
  DOCUMENTNUMBERING: 'numbering',
  RPTADMINUSERLIST: 'user-report',
  RPTADMINLOGINHISTORY: 'logins',
  RPTADMINRIGHTS: 'rights',
  RIGHTSMANAGEMENT: 'rights-grid',
  SYSTEMLOGS: 'logs',
}

export function adminKind(formName: string): string | null {
  return FORMS[formName.trim().toUpperCase()] ?? null
}
