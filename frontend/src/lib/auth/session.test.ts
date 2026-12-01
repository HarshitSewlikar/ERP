import { describe, expect, it } from 'vitest'

import { fakeAccessToken } from '../../test/tokens'
import { rememberContext, rememberedContext } from './remember'
import { decodeClaims, safeNext } from './session'

describe('safeNext', () => {
  it.each([
    ['/sales', '/sales'],
    ['/admin/users?search=a', '/admin/users?search=a'],
    [null, '/'],
    ['', '/'],
    ['https://evil.example', '/'],
    ['//evil.example', '/'],
    ['/login?next=/x', '/'],
  ])('%s -> %s', (next, expected) => {
    expect(safeNext(next)).toBe(expected)
  })
})

describe('decodeClaims', () => {
  it('reads the session claims from the access token', () => {
    expect(decodeClaims(fakeAccessToken({ profcen_cd: '1' }))).toMatchObject({
      user_name: 'sales',
      profcen_cd: '1',
      financial_year: '04/2026-03/2027',
    })
  })

  it('answers null for no token or a malformed one', () => {
    expect(decodeClaims(null)).toBeNull()
    expect(decodeClaims('not-a-token')).toBeNull()
  })
})

describe('remembered unit and year', () => {
  it('is kept per user name, ignoring case and spaces', () => {
    rememberContext(' Sales ', { profcen_cd: '2', financial_year: '04/2025' })
    rememberContext('stores', { profcen_cd: '1', financial_year: '04/2026' })
    expect(rememberedContext('sales')).toEqual({ profcen_cd: '2', financial_year: '04/2025' })
    expect(rememberedContext('STORES')).toEqual({ profcen_cd: '1', financial_year: '04/2026' })
    expect(rememberedContext('viewer')).toBeNull()
  })

  it('survives a corrupted entry', () => {
    localStorage.setItem('erp.lastContext', '{not json')
    expect(rememberedContext('sales')).toBeNull()
  })
})
