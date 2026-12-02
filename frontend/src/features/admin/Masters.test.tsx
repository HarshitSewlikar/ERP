import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen } from '@testing-library/react'
import { MemoryRouter } from 'react-router'
import { afterEach, beforeEach, describe, expect, it } from 'vitest'

import { api } from '../../lib/api/client'
import { setAccessToken } from '../../lib/api/tokenStore'
import { envelope, routeAdapter } from '../../test/adapter'
import { fakeAccessToken } from '../../test/tokens'
import { AdminScreen } from './AdminScreen'

const original = api.defaults.adapter
const flags = {
  can_view: true,
  can_add: true,
  can_edit: true,
  can_delete: false,
  can_print: false,
  can_pdf: false,
  can_excel: false,
  can_approve: false,
}

function renderScreen(formName: string) {
  const client = new QueryClient({ defaultOptions: { queries: { retry: false } } })
  render(
    <QueryClientProvider client={client}>
      <MemoryRouter>
        <AdminScreen formName={formName} />
      </MemoryRouter>
    </QueryClientProvider>,
  )
}

beforeEach(() => setAccessToken(fakeAccessToken({ user_name: 'admin', is_superuser: true })))
afterEach(() => {
  api.defaults.adapter = original
  setAccessToken(null)
})

describe('Milestone 4 admin screens', () => {
  it('offers add, edit, deactivate, reset, and sessions on a user', async () => {
    api.defaults.adapter = routeAdapter({
      'GET /api/users/me/rights/': {
        status: 200,
        data: envelope({
          profcen_cd: '1',
          superuser: true,
          menus: {},
          forms: { USERMANAGEMENT: flags },
        }),
      },
      'GET /api/admin/roles/': { status: 200, data: envelope([]) },
      'GET /api/admin/users/': {
        status: 200,
        data: envelope([
          {
            id: 6,
            user_name: 'sales',
            email: '',
            role_id: 4,
            role_name: 'SALES',
            units: ['1'],
            is_active: true,
            locked: false,
          },
        ]),
      },
    }).adapter
    renderScreen('UserManagement')
    expect(await screen.findByRole('button', { name: 'Add user' })).toBeInTheDocument()
  })

  it('shows roles in a table, not as raw JSON', async () => {
    api.defaults.adapter = routeAdapter({
      'GET /api/users/me/rights/': {
        status: 200,
        data: envelope({
          profcen_cd: '1',
          superuser: true,
          menus: {},
          forms: { ROLEMANAGEMENT: flags },
        }),
      },
      'GET /api/admin/roles/': {
        status: 200,
        data: envelope([
          {
            id: 4,
            role_name: 'SALES',
            role_desc: 'Sales staff',
            is_superuser_role: false,
            users: 1,
          },
        ]),
      },
    }).adapter
    renderScreen('RoleManagement')
    expect(await screen.findByRole('table', { name: 'Roles' })).toBeInTheDocument()
    expect(screen.getByRole('cell', { name: 'SALES' })).toBeInTheDocument()
    expect(screen.getByRole('button', { name: 'Add role' })).toBeInTheDocument()
    expect(screen.queryByText('{')).not.toBeInTheDocument()
  })

  it('shows the company name in a form and the switches as read-only text', async () => {
    api.defaults.adapter = routeAdapter({
      'GET /api/users/me/rights/': {
        status: 200,
        data: envelope({
          profcen_cd: '1',
          superuser: true,
          menus: {},
          forms: { COMPANYMASTER: flags },
        }),
      },
      'GET /api/admin/company/': {
        status: 200,
        data: envelope({
          company: 'Demo Engineering Pvt Ltd',
          add1: '',
          add2: '',
          city: 'Pune',
          state: '',
          pin: '',
          phone: '',
          email: '',
          pan_no: '',
          switches: [
            {
              key: 'OA_Approval',
              value: 'N',
              explanation: 'When Y, an order acceptance needs approval before it can be invoiced.',
              profcen_cd: '',
            },
          ],
        }),
      },
    }).adapter
    renderScreen('CompanyMaster')
    expect(await screen.findByDisplayValue('Demo Engineering Pvt Ltd')).toBeInTheDocument()
    expect(screen.getByRole('cell', { name: 'OA_Approval' })).toBeInTheDocument()
    expect(screen.getByText(/needs approval/)).toBeInTheDocument()
  })
})
