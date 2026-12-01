import { describe, expect, it } from 'vitest'

import { stripSessionFields } from './stripSession'

describe('stripSessionFields', () => {
  it('removes unit and year from a screen request body', () => {
    const body = { search: '2600', profcen_cd: '1', financial_year: '04/2025' }
    expect(stripSessionFields(body, '/api/sales/transaction/invoices/')).toEqual({ search: '2600' })
  })

  it('does not change the object the screen passed in', () => {
    const body = { profcen_cd: '1' }
    stripSessionFields(body, '/api/anything/')
    expect(body).toEqual({ profcen_cd: '1' })
  })

  it('removes them from URLSearchParams and FormData too', () => {
    const params = new URLSearchParams({ q: 'x', profcen_cd: '1' })
    expect(stripSessionFields(params, '/api/x/').toString()).toBe('q=x')
    const form = new FormData()
    form.append('financial_year', '04/2025')
    form.append('name', 'a')
    expect([...stripSessionFields(form, '/api/x/').keys()]).toEqual(['name'])
  })

  it('keeps them on the sign-in endpoints, which need the chosen unit and year', () => {
    const body = { user_name: 'sales', profcen_cd: '2', financial_year: '04/2026' }
    expect(stripSessionFields(body, '/api/auth/login/finalize/')).toEqual(body)
  })

  it('keeps them on switch-context, where the user chooses another unit and year', () => {
    const body = { profcen_cd: '2', financial_year: '04/2025' }
    expect(stripSessionFields(body, '/api/auth/switch-context/')).toEqual(body)
  })

  it('leaves non-objects alone', () => {
    expect(stripSessionFields(undefined, '/api/x/')).toBeUndefined()
    expect(stripSessionFields('raw', '/api/x/')).toBe('raw')
    expect(stripSessionFields([1, 2], '/api/x/')).toEqual([1, 2])
  })
})
