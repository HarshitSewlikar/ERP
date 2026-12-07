import { describe, expect, it } from 'vitest'

import type { MenuNode, RightsFlags } from './api/types'
import { applyUnavailable, isBuiltRoute, isBuiltScreen } from './screens'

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

function node(partial: Partial<MenuNode> & Pick<MenuNode, 'menu_id' | 'menu_name'>): MenuNode {
  return {
    route_path: '',
    is_report: false,
    form_name: '',
    permissions: view,
    children: [],
    ...partial,
  }
}

describe('applyUnavailable', () => {
  const menus = [
    node({
      menu_id: 9,
      menu_name: 'Transactions',
      children: [
        node({
          menu_id: 19,
          menu_name: 'Invoice',
          route_path: '/sales/invoice/view',
          form_name: 'FRMINVOICE',
        }),
        node({ menu_id: 20, menu_name: 'No route' }),
      ],
    }),
  ]

  it('hides a screen with no route when the switch is off', () => {
    const shown = applyUnavailable(menus, false, false)
    const names = shown[0].children.map((child) => child.menu_name)
    expect(names).toEqual(['Invoice'])
  })

  it('keeps every screen for a superuser', () => {
    expect(applyUnavailable(menus, false, true)[0].children).toHaveLength(2)
  })
})

describe('isBuiltRoute', () => {
  it.each([
    ['/admin/usermanagement', true],
    ['/admin/usermanagement/', true],
    ['/admin/unknown-screen', false],
    ['/materials/dashboard', true],
    ['/sales/dashboard', true],
    ['/mis', true],
    ['/', false],
  ])('%s -> %s', (route, expected) => {
    expect(isBuiltRoute(route)).toBe(expected)
  })
})

describe('isBuiltScreen', () => {
  it.each([
    ['USERMANAGEMENT', true],
    ['ROLEMANAGEMENT', true],
    ['MENUMANAGEMENT', true],
    ['FRMINVOICE', false],
    ['FUTUREFORM', false],
  ])('%s -> %s', (formName, expected) => {
    expect(isBuiltScreen(formName)).toBe(expected)
  })
})

describe('applyUnavailable edge cases', () => {
  it('keeps groups that contain reachable children', () => {
    const menus = [
      node({
        menu_id: 9,
        menu_name: 'Transactions',
        children: [
          node({
            menu_id: 19,
            menu_name: 'Invoice',
            route_path: '/sales/invoice/view',
            form_name: 'FRMINVOICE',
          }),
          node({ menu_id: 20, menu_name: 'No route' }),
        ],
      }),
    ]
    const shown = applyUnavailable(menus, false, false)
    expect(shown).toHaveLength(1)
    expect(shown[0].children).toHaveLength(1)
    expect(shown[0].children[0].menu_name).toBe('Invoice')
  })

  it('removes a group entirely when no children remain', () => {
    const menus = [
      node({
        menu_id: 9,
        menu_name: 'Empty Group',
        children: [node({ menu_id: 20, menu_name: 'No route' })],
      }),
    ]
    const shown = applyUnavailable(menus, false, false)
    expect(shown).toHaveLength(0)
  })

  it('shows everything when show_unavailable_menus is on', () => {
    const menus = [
      node({
        menu_id: 9,
        menu_name: 'Transactions',
        children: [node({ menu_id: 20, menu_name: 'No route' })],
      }),
    ]
    const shown = applyUnavailable(menus, true, false)
    expect(shown[0].children).toHaveLength(1)
  })
})

