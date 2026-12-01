import type { AccessClaims } from '../lib/auth/session'

function base64Url(value: object): string {
  return btoa(JSON.stringify(value)).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '')
}

/** An unsigned token with the claim shape login/finalize issues; the browser never verifies signatures. */
export function fakeAccessToken(overrides: Partial<AccessClaims> = {}): string {
  const claims: AccessClaims = {
    user_id: 3,
    user_name: 'sales',
    role_name: 'SALES',
    profcen_cd: '2',
    financial_year: '04/2026-03/2027',
    is_superuser: false,
    is_superuser_role: false,
    sid: 'abc123',
    iat: Math.floor(Date.now() / 1000),
    exp: Math.floor(Date.now() / 1000) + 3600,
    ...overrides,
  }
  return `${base64Url({ alg: 'HS256', typ: 'JWT' })}.${base64Url(claims)}.signature`
}
