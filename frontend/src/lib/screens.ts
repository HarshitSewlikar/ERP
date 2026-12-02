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
