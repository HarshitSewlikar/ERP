import { QueryClientProvider } from '@tanstack/react-query'
import { render, screen, waitFor, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { createMemoryRouter, RouterProvider } from 'react-router'
import { afterEach, beforeEach, describe, expect, it } from 'vitest'

import { api } from '../../lib/api/client'
import { getAccessToken, setAccessToken } from '../../lib/api/tokenStore'
import { rememberedContext } from '../../lib/auth/remember'
import { queryClient } from '../../lib/queryClient'
import { envelope, envelopeError, routeAdapter } from '../../test/adapter'
import { fakeAccessToken } from '../../test/tokens'
import { SignedInPage } from './SignedInPage'

const originalAdapter = api.defaults.adapter

const ME = {
  user: { id: 6, user_name: 'sales', email: '', emp_no: '', role_id: 4, role_name: 'SALES' },
  flags: {
    is_superuser: false,
    is_superuser_role: false,
    superuser: false,
    must_change_password: false,
  },
  session: {
    profcen_cd: '1',
    financial_year: '04/2026-03/2027',
    fy_label: '2026-27',
    fy_start: '2026-04-01',
    fy_end: '2027-03-31',
  },
  company: {
    name: 'Demo Engineering Pvt Ltd',
    address: '',
    state: '',
    pin: '',
    phone: '',
    email: '',
    pan: '',
    profit_centre: { profcen_cd: '1', profcen_desc: 'Unit 1 - Bhosari', gst_no: '', state: '' },
  },
  capabilities: [],
  feature_flags: {},
}

const CHOICES = {
  current: { profcen_cd: '1', financial_year: '04/2026-03/2027' },
  eligible_profit_centers: [
    { profcen_cd: '1', profcen_desc: 'Unit 1 - Bhosari' },
    { profcen_cd: '2', profcen_desc: 'Unit 2 - Chakan' },
  ],
  financial_years: [
    { from_date: '04/2026', to_date: '03/2027', display_value: '04/2026-03/2027' },
    { from_date: '04/2025', to_date: '03/2026', display_value: '04/2025-03/2026' },
  ],
}

function renderPage() {
  const router = createMemoryRouter(
    [
      { path: '/', Component: SignedInPage },
      { path: '/login', element: <p>Sign-in page</p> },
    ],
    { initialEntries: ['/'] },
  )
  render(
    <QueryClientProvider client={queryClient}>
      <RouterProvider router={router} />
    </QueryClientProvider>,
  )
  return { router, user: userEvent.setup() }
}

beforeEach(() => {
  queryClient.clear()
  localStorage.clear()
  setAccessToken(fakeAccessToken({ user_name: 'sales', profcen_cd: '1' }))
})

afterEach(() => {
  api.defaults.adapter = originalAdapter
})

describe('SignedInPage', () => {
  it('shows the company and the unit from /api/users/me/', async () => {
    api.defaults.adapter = routeAdapter({
      'GET /api/users/me/': { status: 200, data: envelope(ME) },
    }).adapter
    renderPage()
    expect(
      await screen.findByRole('heading', { name: 'Demo Engineering Pvt Ltd' }),
    ).toBeInTheDocument()
    expect(screen.getByLabelText('Session')).toHaveTextContent('Unit 1 - Bhosari')
    expect(screen.getByLabelText('Session')).toHaveTextContent('FY 2026-27')
  })

  it('switches unit and year, drops the cache and keeps the new token', async () => {
    const switched = fakeAccessToken({
      user_name: 'sales',
      profcen_cd: '2',
      financial_year: '04/2025-03/2026',
    })
    const { adapter, seen } = routeAdapter({
      'GET /api/users/me/': { status: 200, data: envelope(ME) },
      'GET /api/auth/switch-context/': { status: 200, data: envelope(CHOICES) },
      'POST /api/auth/switch-context/': { status: 200, data: envelope({ access: switched }) },
    })
    api.defaults.adapter = adapter
    const { user } = renderPage()

    await user.click(await screen.findByRole('button', { name: 'Switch' }))
    await user.selectOptions(await screen.findByLabelText('Profit centre'), '2')
    await user.selectOptions(screen.getByLabelText('Financial year'), '04/2025')
    await user.click(switchPanel().getByRole('button', { name: 'Switch' }))

    await waitFor(() => expect(getAccessToken()).toBe(switched))
    const post = seen.find((c) => c.method === 'post')!
    expect(JSON.parse(post.data as string)).toEqual({ profcen_cd: '2', financial_year: '04/2025' })
    expect(rememberedContext('sales')).toEqual({ profcen_cd: '2', financial_year: '04/2025' })
    await waitFor(() => expect(seen.filter((c) => c.url === '/api/users/me/').length).toBe(2))
  })

  it('shows the reason when a switch is refused', async () => {
    api.defaults.adapter = routeAdapter({
      'GET /api/users/me/': { status: 200, data: envelope(ME) },
      'GET /api/auth/switch-context/': { status: 200, data: envelope(CHOICES) },
      'POST /api/auth/switch-context/': {
        status: 400,
        data: envelopeError('validation_error', 'Please correct the highlighted fields.', {
          financial_year: ['This financial year is not open.'],
        }),
      },
    }).adapter
    const { user } = renderPage()

    await user.click(await screen.findByRole('button', { name: 'Switch' }))
    await screen.findByLabelText('Profit centre')
    await user.click(switchPanel().getByRole('button', { name: 'Switch' }))

    expect(await screen.findByText('This financial year is not open.')).toBeInTheDocument()
  })

  it('signs out through the API and lands on the sign-in page', async () => {
    const { adapter, seen } = routeAdapter({
      'GET /api/users/me/': { status: 200, data: envelope(ME) },
      'POST /api/auth/logout/': { status: 204 },
    })
    api.defaults.adapter = adapter
    const { user, router } = renderPage()

    await user.click(await screen.findByRole('button', { name: 'Sign out' }))

    await waitFor(() => expect(router.state.location.pathname).toBe('/login'))
    expect(getAccessToken()).toBeNull()
    expect(seen.some((c) => c.url === '/api/auth/logout/')).toBe(true)
  })

  it('still signs out here when the server cannot be reached', async () => {
    api.defaults.adapter = routeAdapter({
      'GET /api/users/me/': { status: 200, data: envelope(ME) },
      'POST /api/auth/logout/': {
        status: 503,
        data: envelopeError('service_unavailable', 'Down.'),
      },
    }).adapter
    const { user, router } = renderPage()

    await user.click(await screen.findByRole('button', { name: 'Sign out' }))
    await waitFor(() => expect(router.state.location.pathname).toBe('/login'))
    expect(getAccessToken()).toBeNull()
  })
})

function switchPanel() {
  return within(screen.getByRole('region', { name: 'Switch unit or year' }))
}
