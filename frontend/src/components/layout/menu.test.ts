import { describe, expect, it } from 'vitest'

import type { MenuNode, RightsFlags } from '../../lib/api/types'
import { menuHref } from './menu'

const view: RightsFlags = {
  can_view: true,
  can_add: false,
  can_edit: false,
  can_delete: false,
  can_print: false,
  can_pdf: false,
  can_excel: false,
  can_approve: false,
}

function node(routePath: string, formName = 'FRMFINANCE'): MenuNode {
  return {
    menu_id: 315,
    menu_name: 'Finance Management',
    route_path: routePath,
    is_report: false,
    form_name: formName,
    permissions: view,
    children: [],
  }
}

describe('menuHref', () => {
  it.each([
    ['', '/finance-management/menu/315'],
    ['   ', '/finance-management/menu/315'],
    ['/', '/finance-management/menu/315'],
    ['/finance-management', '/finance-management/menu/315'],
    ['/finance-management/', '/finance-management/menu/315'],
    ['screen', '/finance-management/screen'],
  ])('%s -> %s', (routePath, expected) => {
    expect(menuHref('/finance-management', node(routePath))).toBe(expected)
  })

  it('keeps a built module root', () => {
    expect(menuHref('/mis', node('/mis', 'FRMMISINFO'))).toBe('/mis')
  })

  it('keeps an unbuilt absolute path under the module', () => {
    expect(menuHref('/admin', node('/admin/future', 'FUTUREFORM'))).toBe('/admin/future')
  })

  it('keeps a built absolute path from another module', () => {
    expect(menuHref('/finance-management', node('/admin/usermanagement', 'USERMANAGEMENT'))).toBe(
      '/admin/usermanagement',
    )
  })

  it('keeps an unbuilt absolute path inside the finance module', () => {
    expect(menuHref('/finance-management', node('/finance-management/ledger'))).toBe(
      '/finance-management/ledger',
    )
  })

  it('maps an unbuilt absolute path outside the finance module to its menu screen', () => {
    expect(menuHref('/finance-management', node('/finance/ledger'))).toBe(
      '/finance-management/menu/315',
    )
  })
})
