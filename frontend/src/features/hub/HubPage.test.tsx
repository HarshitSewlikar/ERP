import { QueryClientProvider } from '@tanstack/react-query'
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { createMemoryRouter, RouterProvider } from 'react-router'
import { afterEach, beforeEach, describe, expect, it } from 'vitest'

import { api } from '../../lib/api/client'
import { setAccessToken } from '../../lib/api/tokenStore'
import { queryClient } from '../../lib/queryClient'
import { envelope, routeAdapter } from '../../test/adapter'
import { fakeAccessToken } from '../../test/tokens'
import { HubPage } from './HubPage'
import { ModulePage } from '../shell/ModulePage'

const original = api.defaults.adapter

const COMPANY = { name: 'Demo Engineering Pvt Ltd' }
const CATALOGUE = [
  { module: 'materials', name: 'Materials', route: '/materials', menu_id: 1 },
  { module: 'sales', name: 'Sales', route: '/sales', menu_id: 2 },
]
const SALES_TREE = {
  module: 'sales',
  module_root_menu_id: 2,
  menus: [
    {
      menu_id: 10,
      menu_name: 'Reports',
      route_path: '',
      is_report: false,
      form_name: '',
      permissions: {
        can_view: true,
        can_add: false,
        can_edit: false,
        can_delete: false,
        can_print: false,
        can_pdf: false,
        can_excel: false,
        can_approve: false,
      },
      children: [
        {
          menu_id: 99,
          menu_name: 'Acceptance Report',
          route_path: '/sales/acceptance-report',
          is_report: true,
          form_name: 'FRMACCEPTANCEREPORT',
          permissions: {
            can_view: true,
            can_add: false,
            can_edit: false,
            can_delete: false,
            can_print: false,
            can_pdf: false,
            can_excel: false,
            can_approve: false,
          },
          children: [],
        },
      ],
    },
  ],
}

function renderAt(path: string) {
  const router = createMemoryRouter(
    [
      { path: '/', Component: HubPage },
      { path: '/login', element: <p>Sign-in page</p> },
      { path: '/:module/*', Component: ModulePage },
    ],
    { initialEntries: [path] },
  )
  render(
    <QueryClientProvider client={queryClient}>
      <RouterProvider router={router} />
    </QueryClientProvider>,
  )
  return router
}

beforeEach(() => {
  queryClient.clear()
  localStorage.clear()
  setAccessToken(null)
})

afterEach(() => {
  api.defaults.adapter = original
})

describe('the hub', () => {
  it('shows the company and a tile that leads to sign-in', async () => {
    api.defaults.adapter = routeAdapter({
      'GET /api/core/company/': { status: 200, data: envelope(COMPANY) },
      'GET /api/users/modules/catalogue/': { status: 200, data: envelope(CATALOGUE) },
    }).adapter
    renderAt('/')
    expect(
      await screen.findByRole('heading', { name: 'Demo Engineering Pvt Ltd' }),
    ).toBeInTheDocument()
    expect(screen.getByRole('link', { name: 'Sign in' })).toHaveAttribute('href', '/login')
    expect(screen.getByRole('link', { name: /Sales/ })).toHaveAttribute(
      'href',
      '/login?next=%2Fsales',
    )
  })

  it('opens a menu the user holds View on, on the not-built-yet page', async () => {
    setAccessToken(fakeAccessToken({ user_name: 'sales' }))
    api.defaults.adapter = routeAdapter({
      'GET /api/users/me/': {
        status: 200,
        data: envelope({
          company: {
            name: 'Demo Engineering Pvt Ltd',
            profit_centre: { profcen_desc: 'Unit 1 - Bhosari' },
          },
          session: { fy_label: '2026-27' },
        }),
      },
      'GET /api/users/modules/': { status: 200, data: envelope([CATALOGUE[1], CATALOGUE[0]]) },
      'GET /api/users/epochs/': { status: 200, data: envelope({ menus: '1' }) },
      'GET /api/users/menus/by-module/': { status: 200, data: envelope(SALES_TREE) },
    }).adapter
    const router = renderAt('/sales')
    expect(await screen.findByRole('heading', { name: 'Sales' })).toBeInTheDocument()
    await userEvent.click(await screen.findByRole('link', { name: /Acceptance Report/ }))
    expect(await screen.findByRole('heading', { name: 'Acceptance Report' })).toBeInTheDocument()
    expect(screen.getByText('Not built yet.')).toBeInTheDocument()
    expect(router.state.location.pathname).toBe('/sales/acceptance-report')
  })
})
