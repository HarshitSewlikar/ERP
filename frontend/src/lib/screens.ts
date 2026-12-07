import type { MenuNode } from './api/types'

/** Forms that have a real screen. Anything else with a route opens "Not built yet" (E-07). */
const BUILT_FORMS = new Set([
  'ADMINDASHBOARD',
  'USERMANAGEMENT',
  'ROLEMANAGEMENT',
  'MENUMANAGEMENT',
  'PROFITCENTREMASTER',
  'FINANCIALYEARMASTER',
  'COMPANYMASTER',
  'FEATURESWITCHES',
  'DOCUMENTNUMBERING',
  'RIGHTSMANAGEMENT',
  'RPTADMINUSERLIST',
  'RPTADMINLOGINHISTORY',
  'RPTADMINRIGHTS',
  'SYSTEMLOGS',
  'MATERIALSDASHBOARD',
  'SALESDASHBOARD',
  'FRMMISINFO',
])

export function isBuiltScreen(formName: string): boolean {
  return BUILT_FORMS.has(formName.trim().toUpperCase())
}

/** Paths that open a real screen. A dashboard figure with any other path is not a link. */
const BUILT_ROUTES = new Set([
  '/admin/admindashboard',
  '/admin/usermanagement',
  '/admin/rolemanagement',
  '/admin/menumanagement',
  '/admin/masters/profit-centres',
  '/admin/masters/financial-years',
  '/admin/masters/company',
  '/admin/rightsmanagement',
  '/admin/transactions/numbering',
  '/admin/transactions/feature-switches',
  '/admin/reports/users',
  '/admin/reports/rights',
  '/admin/reports/login-history',
  '/admin/systemlogs',
  '/materials/dashboard',
  '/sales/dashboard',
  '/mis',
])

export function isBuiltRoute(route: string): boolean {
  const path = route.split('?')[0].replace(/\/$/, '') || '/'
  return BUILT_ROUTES.has(path)
}

/**
 * show_unavailable_menus off: a non-superuser does not see a screen with no route.
 * Groups stay when a screen they can open sits under them (4.6, plan E-07).
 */
export function applyUnavailable(
  menus: MenuNode[],
  showUnavailable: boolean,
  superuser: boolean,
): MenuNode[] {
  if (showUnavailable || superuser) return menus
  const keep = (node: MenuNode): MenuNode | null => {
    const children = node.children.map(keep).filter((child): child is MenuNode => child !== null)
    if (children.length > 0) return { ...node, children }
    if (node.children.length > 0) return null
    return node.route_path.startsWith('/') || isBuiltScreen(node.form_name) ? node : null
  }
  return menus.map(keep).filter((node): node is MenuNode => node !== null)
}
