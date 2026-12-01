import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { createMemoryRouter, RouterProvider } from 'react-router'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import { ApiError } from '../../lib/api/errors'
import { getAccessToken } from '../../lib/api/tokenStore'
import type { LoginInitResponse } from '../../lib/api/types'
import { rememberContext, rememberedContext } from '../../lib/auth/remember'
import { fakeAccessToken } from '../../test/tokens'
import { loginFinalize, loginInit } from './api'
import { LoginPage } from './LoginPage'

vi.mock('./api', () => ({ loginInit: vi.fn(), loginFinalize: vi.fn() }))

const init = vi.mocked(loginInit)
const finalize = vi.mocked(loginFinalize)

const SALES_CHOICES: LoginInitResponse = {
  available_roles: ['SALES'],
  eligible_profit_centers: [
    { profcen_cd: '1', profcen_desc: 'Unit 1 - Bhosari' },
    { profcen_cd: '2', profcen_desc: 'Unit 2 - Chakan' },
  ],
  financial_years: [
    { from_date: '04/2026', to_date: '03/2027', display_value: '04/2026-03/2027' },
    { from_date: '04/2025', to_date: '03/2026', display_value: '04/2025-03/2026' },
  ],
  must_change_password: false,
}

function renderLogin(entry = '/login?next=/sales') {
  const router = createMemoryRouter(
    [
      { path: '/login', Component: LoginPage },
      { path: '/sales', element: <p>Sales home</p> },
      { path: '/', element: <p>Hub</p> },
    ],
    { initialEntries: [entry] },
  )
  const client = new QueryClient({ defaultOptions: { mutations: { retry: false } } })
  render(
    <QueryClientProvider client={client}>
      <RouterProvider router={router} />
    </QueryClientProvider>,
  )
  return { router, user: userEvent.setup() }
}

async function passStepOne(user: ReturnType<typeof userEvent.setup>, userName = 'sales') {
  await user.type(screen.getByLabelText('User name'), userName)
  await user.type(screen.getByLabelText('Password'), 'Train@2026')
  await user.click(screen.getByRole('button', { name: 'Continue' }))
}

beforeEach(() => {
  init.mockReset()
  finalize.mockReset()
})

describe('sign-in step 1', () => {
  it('asks for both fields before calling the server', async () => {
    const { user } = renderLogin()
    await user.click(screen.getByRole('button', { name: 'Continue' }))
    expect(await screen.findByText('Enter your user name.')).toBeInTheDocument()
    expect(screen.getByText('Enter your password.')).toBeInTheDocument()
    expect(init).not.toHaveBeenCalled()
  })

  it('shows the server message for a wrong password and stays on step 1', async () => {
    init.mockRejectedValue(new ApiError(401, 'not_authenticated', 'Invalid username or password.'))
    const { user } = renderLogin()
    await passStepOne(user)
    expect(await screen.findByRole('alert')).toHaveTextContent('Invalid username or password.')
    expect(screen.queryByLabelText('Profit centre')).not.toBeInTheDocument()
  })

  it.each([
    [403, 'account_inactive', 'This account is inactive. Contact your administrator.'],
    [
      423,
      'locked',
      'This account is locked after too many failed sign-ins. Try again after 14:05.',
    ],
    [429, 'throttled', 'Too many attempts. Please wait and try again.'],
    [0, 'network_error', 'Cannot reach the server. Check that the backend is running.'],
  ])('shows %s %s as an alert', async (status, code, message) => {
    init.mockRejectedValue(new ApiError(status, code, message))
    const { user } = renderLogin()
    await passStepOne(user)
    expect(await screen.findByRole('alert')).toHaveTextContent(message)
  })
})

describe('sign-in step 2', () => {
  it('shows the role read-only and the offered units and years, newest year first', async () => {
    init.mockResolvedValue(SALES_CHOICES)
    const { user } = renderLogin()
    await passStepOne(user)

    const role = await screen.findByLabelText('Role')
    expect(role).toHaveValue('SALES')
    expect(role).toHaveAttribute('readonly')
    const units = screen.getByLabelText('Profit centre')
    expect([...units.querySelectorAll('option')].map((o) => o.textContent)).toEqual([
      'Unit 1 - Bhosari',
      'Unit 2 - Chakan',
    ])
    const years = screen.getByLabelText('Financial year')
    expect([...years.querySelectorAll('option')].map((o) => o.textContent)).toEqual([
      '2026-27 (04/2026-03/2027)',
      '2025-26 (04/2025-03/2026)',
    ])
    expect(init).toHaveBeenCalledWith(
      { user_name: 'sales', password: 'Train@2026' },
      expect.anything(),
    )
  })

  it('preselects the unit and year last used by this user name', async () => {
    rememberContext('sales', { profcen_cd: '2', financial_year: '04/2025' })
    init.mockResolvedValue(SALES_CHOICES)
    const { user } = renderLogin()
    await passStepOne(user, 'SALES')
    expect(await screen.findByLabelText('Profit centre')).toHaveValue('2')
    expect(screen.getByLabelText('Financial year')).toHaveValue('04/2025')
  })

  it('ignores a remembered unit that is no longer offered', async () => {
    rememberContext('sales', { profcen_cd: '9', financial_year: '04/2020' })
    init.mockResolvedValue(SALES_CHOICES)
    const { user } = renderLogin()
    await passStepOne(user)
    expect(await screen.findByLabelText('Profit centre')).toHaveValue('1')
    expect(screen.getByLabelText('Financial year')).toHaveValue('04/2026')
  })

  it('signs in: token in memory only, choice remembered, lands on the next address', async () => {
    init.mockResolvedValue(SALES_CHOICES)
    const token = fakeAccessToken()
    finalize.mockResolvedValue({ access: token, refresh_in_cookie: true, session_timeout: 28800 })
    const { user, router } = renderLogin()
    await passStepOne(user)
    await user.selectOptions(await screen.findByLabelText('Profit centre'), '2')
    await user.click(screen.getByRole('button', { name: 'Sign in' }))

    expect(await screen.findByText('Sales home')).toBeInTheDocument()
    expect(router.state.location.pathname).toBe('/sales')
    expect(finalize).toHaveBeenCalledWith({
      user_name: 'sales',
      password: 'Train@2026',
      profcen_cd: '2',
      financial_year: '04/2026',
    })
    expect(getAccessToken()).toBe(token)
    const stored = JSON.stringify({ ...localStorage }) + JSON.stringify({ ...sessionStorage })
    expect(stored).not.toContain(token)
    expect(rememberedContext('sales')).toEqual({ profcen_cd: '2', financial_year: '04/2026' })
  })

  it('never lands on an address outside the app', async () => {
    init.mockResolvedValue(SALES_CHOICES)
    finalize.mockResolvedValue({
      access: fakeAccessToken(),
      refresh_in_cookie: true,
      session_timeout: 28800,
    })
    const { user, router } = renderLogin('/login?next=//evil.example')
    await passStepOne(user)
    await user.click(await screen.findByRole('button', { name: 'Sign in' }))
    await screen.findByText('Hub')
    expect(router.state.location.pathname).toBe('/')
  })

  it('shows a denied unit next to the unit field', async () => {
    init.mockResolvedValue(SALES_CHOICES)
    finalize.mockRejectedValue(
      new ApiError(403, 'profit_centre_denied', 'You are not authorized for this profit center.'),
    )
    const { user } = renderLogin()
    await passStepOne(user)
    await user.click(await screen.findByRole('button', { name: 'Sign in' }))
    expect(
      await screen.findByText('You are not authorized for this profit center.'),
    ).toBeInTheDocument()
    expect(screen.getByLabelText('Profit centre')).toHaveAttribute('aria-invalid', 'true')
    expect(getAccessToken()).toBeNull()
  })

  it('shows a closed year from the server next to the year field', async () => {
    init.mockResolvedValue(SALES_CHOICES)
    finalize.mockRejectedValue(
      new ApiError(400, 'validation_error', 'Invalid input.', {
        financial_year: ['This financial year is not open for sign-in.'],
      }),
    )
    const { user } = renderLogin()
    await passStepOne(user)
    await user.click(await screen.findByRole('button', { name: 'Sign in' }))
    expect(
      await screen.findByText('This financial year is not open for sign-in.'),
    ).toBeInTheDocument()
    expect(screen.getByLabelText('Financial year')).toHaveAttribute('aria-invalid', 'true')
    expect(screen.queryByRole('alert')).not.toBeInTheDocument()
  })

  it('sends the user back to step 1 when the account locks meanwhile', async () => {
    init.mockResolvedValue(SALES_CHOICES)
    finalize.mockRejectedValue(
      new ApiError(423, 'locked', 'This account is locked. Try again after 14:05.'),
    )
    const { user } = renderLogin()
    await passStepOne(user)
    await user.click(await screen.findByRole('button', { name: 'Sign in' }))
    expect(await screen.findByRole('alert')).toHaveTextContent(
      'This account is locked. Try again after 14:05.',
    )
    expect(screen.getByLabelText('User name')).toHaveValue('sales')
    expect(screen.getByLabelText('Password')).toHaveValue('')
  })

  it('goes back to step 1 with Back', async () => {
    init.mockResolvedValue(SALES_CHOICES)
    const { user } = renderLogin()
    await passStepOne(user)
    await user.click(await screen.findByRole('button', { name: 'Back' }))
    expect(screen.getByRole('button', { name: 'Continue' })).toBeInTheDocument()
    expect(screen.queryByRole('alert')).not.toBeInTheDocument()
  })

  it('explains when no unit is open and does not let the user continue', async () => {
    init.mockResolvedValue({ ...SALES_CHOICES, eligible_profit_centers: [] })
    const { user } = renderLogin()
    await passStepOne(user)
    expect(
      await screen.findByText('No profit centre is open for you. Contact your administrator.'),
    ).toBeInTheDocument()
    expect(screen.getByRole('button', { name: 'Sign in' })).toBeDisabled()
  })
})

describe('forced password change', () => {
  const MUST_CHANGE = { ...SALES_CHOICES, must_change_password: true }

  it('requires a new password typed twice before calling the server', async () => {
    init.mockResolvedValue(MUST_CHANGE)
    const { user } = renderLogin()
    await passStepOne(user)
    await user.click(await screen.findByRole('button', { name: 'Sign in' }))
    expect(await screen.findByText('Choose a new password.')).toBeInTheDocument()
    expect(screen.getByText('Type the new password again.')).toBeInTheDocument()

    await user.type(screen.getByLabelText('New password'), 'Brand-new-1')
    await user.type(screen.getByLabelText('Confirm new password'), 'Brand-new-2')
    await user.click(screen.getByRole('button', { name: 'Sign in' }))
    expect(await screen.findByText('The two passwords do not match.')).toBeInTheDocument()
    expect(finalize).not.toHaveBeenCalled()
  })

  it('sends the new password and shows the server validators', async () => {
    init.mockResolvedValue(MUST_CHANGE)
    finalize.mockRejectedValue(
      new ApiError(400, 'validation_error', 'Invalid input.', {
        new_password: ['This password is too common.'],
      }),
    )
    const { user } = renderLogin()
    await passStepOne(user)
    await user.type(await screen.findByLabelText('New password'), 'password123')
    await user.type(screen.getByLabelText('Confirm new password'), 'password123')
    await user.click(screen.getByRole('button', { name: 'Sign in' }))

    expect(await screen.findByText('This password is too common.')).toBeInTheDocument()
    await waitFor(() =>
      expect(finalize).toHaveBeenCalledWith(
        expect.objectContaining({ new_password: 'password123', confirm_password: 'password123' }),
      ),
    )
  })
})
