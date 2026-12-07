import { QueryClientProvider } from '@tanstack/react-query'
import { render, screen, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { createMemoryRouter, RouterProvider } from 'react-router'
import { afterEach, beforeEach, describe, expect, it } from 'vitest'

import { api } from '../../lib/api/client'
import { setAccessToken } from '../../lib/api/tokenStore'
import { queryClient } from '../../lib/queryClient'
import { envelope, routeAdapter } from '../../test/adapter'
import { fakeAccessToken } from '../../test/tokens'
import { ModulePage } from './ModulePage'

const original = api.defaults.adapter

const MODULES = [
  { module: 'admin', name: 'Admin', route: '/admin', menu_id: 4 },
  { module: 'materials', name: 'Materials', route: '/materials', menu_id: 1 },
  { module: 'sales', name: 'Sales', route: '/sales', menu_id: 2 },
  { module: 'mis', name: 'MIS', route: '/mis', menu_id: 3 },
]

const RIGHTS = {
  can_view: true,
  can_add: true,
  can_edit: true,
  can_delete: false,
  can_print: false,
  can_pdf: false,
  can_excel: false,
  can_approve: false,
}

const DENIED_RIGHTS = { ...RIGHTS, can_view: false }

const ADMIN_TREE = {
  module: 'admin',
  module_root_menu_id: 4,
  menus: [
    {
      menu_id: 13001,
      menu_name: 'Master',
      route_path: '',
      is_report: false,
      form_name: '',
      permissions: RIGHTS,
      children: [
        {
          menu_id: 102,
          menu_name: 'User Management',
          route_path: '/admin/usermanagement',
          is_report: false,
          form_name: 'USERMANAGEMENT',
          permissions: RIGHTS,
          children: [],
        },
        {
          menu_id: 105,
          menu_name: 'Rights Management',
          route_path: '/admin/rightsmanagement',
          is_report: false,
          form_name: 'RightsManagement',
          permissions: DENIED_RIGHTS,
          children: [],
        },
      ],
    },
  ],
}

const FINANCE_TILE = {
  module: 'finance management',
  name: 'Finance Management',
  route: '/finance-management',
  menu_id: 275,
}

const FINANCE_TREE = {
  module: 'finance management',
  module_root_menu_id: 275,
  menus: [
    {
      menu_id: 315,
      menu_name: 'Finance Management',
      route_path: '/finance/ledger',
      is_report: false,
      form_name: 'FRMFINANCE',
      permissions: RIGHTS,
      children: [],
    },
  ],
}

const EPOCHS = { menus: '1' }

function renderModule(path: string) {
  const router = createMemoryRouter(
    [
      { path: '/', Component: ModulePage },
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

function mockModuleApis(tree: typeof ADMIN_TREE, modules = MODULES) {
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
    'GET /api/users/modules/': { status: 200, data: envelope(modules) },
    'GET /api/users/epochs/': { status: 200, data: envelope(EPOCHS) },
    'GET /api/users/menus/by-module/': {
      status: 200,
      data: envelope(tree),
    },
  }).adapter
}

beforeEach(() => {
  queryClient.clear()
  localStorage.clear()
  setAccessToken(null)
})

afterEach(() => {
  api.defaults.adapter = original
})

describe('ModulePage', () => {
  it('renders module home with groups and screen links', async () => {
    setAccessToken(fakeAccessToken({ user_name: 'admin' }))
    mockModuleApis(ADMIN_TREE)
    const router = renderModule('/admin')

    expect(await screen.findByRole('heading', { name: 'Admin' })).toBeInTheDocument()
    expect(await screen.findByRole('link', { name: /User Management/ })).toBeInTheDocument()
    expect(await screen.findByRole('link', { name: /Rights Management/ })).toBeInTheDocument()
    expect(router.state.location.pathname).toBe('/admin')
  })

  it('navigates to a built screen and loads its component', async () => {
    setAccessToken(fakeAccessToken({ user_name: 'admin' }))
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
      'GET /api/users/modules/': { status: 200, data: envelope(MODULES) },
      'GET /api/users/epochs/': { status: 200, data: envelope(EPOCHS) },
      'GET /api/users/menus/by-module/': {
        status: 200,
        data: envelope(ADMIN_TREE),
      },
      'GET /api/users/me/rights/': {
        status: 200,
        data: envelope({
          profcen_cd: '1',
          superuser: true,
          menus: {},
          forms: { USERMANAGEMENT: RIGHTS },
        }),
      },
      'GET /api/admin/roles/': { status: 200, data: envelope([]) },
      'GET /api/admin/users/': { status: 200, data: envelope([]) },
    }).adapter
    const router = renderModule('/admin')

    await userEvent.click(await screen.findByRole('link', { name: /User Management/ }))
    expect(router.state.location.pathname).toBe('/admin/usermanagement')
    expect(await screen.findByRole('heading', { name: 'User management' })).toBeInTheDocument()
  })

  it('shows not built yet for a screen with no built form', async () => {
    const unbuiltTree = {
      ...ADMIN_TREE,
      menus: [
        {
          ...ADMIN_TREE.menus[0],
          children: [
            {
              menu_id: 9001,
              menu_name: 'MIS Screen',
              route_path: '/mis',
              is_report: false,
              form_name: 'FRMMISINFO',
              permissions: RIGHTS,
              children: [],
            },
            {
              menu_id: 9999,
              menu_name: 'Future Screen',
              route_path: '/admin/future',
              is_report: false,
              form_name: 'FUTUREFORM',
              permissions: RIGHTS,
              children: [],
            },
          ],
        },
      ],
    }
    setAccessToken(fakeAccessToken({ user_name: 'admin' }))
    mockModuleApis(unbuiltTree)
    const router = renderModule('/admin')

    await userEvent.click(await screen.findByRole('link', { name: /Future Screen/ }))
    expect(router.state.location.pathname).toBe('/admin/future')
    expect(await screen.findByText('Not built yet.')).toBeInTheDocument()
  })

  it('keeps a finance screen under its own path instead of the module dashboard', async () => {
    setAccessToken(fakeAccessToken({ user_name: 'admin' }))
    mockModuleApis(FINANCE_TREE, [FINANCE_TILE])
    const router = renderModule('/finance-management')

    const links = await screen.findAllByRole('link', { name: /Finance Management/ })
    await userEvent.click(links[links.length - 1])
    expect(router.state.location.pathname).toBe('/finance-management/menu/315')
    expect(await screen.findByText('Not built yet.')).toBeInTheDocument()
  })

  it('shows access denied when tree permissions lack View', async () => {
    setAccessToken(fakeAccessToken({ user_name: 'admin' }))
    mockModuleApis(ADMIN_TREE)
    renderModule('/admin')

    await userEvent.click(await screen.findByRole('link', { name: /Rights Management/ }))
    expect(await screen.findByText(/You do not have this screen./)).toBeInTheDocument()
  })

  it('updates document title when navigating', async () => {
    setAccessToken(fakeAccessToken({ user_name: 'admin' }))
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
      'GET /api/users/modules/': { status: 200, data: envelope(MODULES) },
      'GET /api/users/epochs/': { status: 200, data: envelope(EPOCHS) },
      'GET /api/users/menus/by-module/': {
        status: 200,
        data: envelope(ADMIN_TREE),
      },
      'GET /api/users/me/rights/': {
        status: 200,
        data: envelope({
          profcen_cd: '1',
          superuser: true,
          menus: {},
          forms: { USERMANAGEMENT: RIGHTS },
        }),
      },
      'GET /api/admin/roles/': { status: 200, data: envelope([]) },
      'GET /api/admin/users/': { status: 200, data: envelope([]) },
    }).adapter
    renderModule('/admin')

    await userEvent.click(await screen.findByRole('link', { name: /User Management/ }))
    await screen.findByRole('heading', { name: 'User management' })
    expect(document.title).toContain('User Management')
  })

  it('renders breadcrumbs hub → module → screen', async () => {
    setAccessToken(fakeAccessToken({ user_name: 'admin' }))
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
      'GET /api/users/modules/': { status: 200, data: envelope(MODULES) },
      'GET /api/users/epochs/': { status: 200, data: envelope(EPOCHS) },
      'GET /api/users/menus/by-module/': {
        status: 200,
        data: envelope(ADMIN_TREE),
      },
      'GET /api/users/me/rights/': {
        status: 200,
        data: envelope({
          profcen_cd: '1',
          superuser: true,
          menus: {},
          forms: { USERMANAGEMENT: RIGHTS },
        }),
      },
      'GET /api/admin/roles/': { status: 200, data: envelope([]) },
      'GET /api/admin/users/': { status: 200, data: envelope([]) },
    }).adapter
    renderModule('/admin')

    await userEvent.click(await screen.findByRole('link', { name: /User Management/ }))
    await screen.findByRole('heading', { name: 'User management' })
    const crumbs = within(screen.getByRole('navigation', { name: 'Breadcrumb' }))
    expect(crumbs.getByText('Hub')).toBeInTheDocument()
    expect(crumbs.getByText('Admin')).toBeInTheDocument()
    expect(crumbs.getByText('User Management')).toBeInTheDocument()
  })
})
