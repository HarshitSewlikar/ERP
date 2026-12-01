import { jwtDecode } from 'jwt-decode'
import { useSyncExternalStore } from 'react'

import { getAccessToken, subscribeAccessToken } from '../api/tokenStore'

/** The claims login/finalize puts in the access token (section 4.4). */
export type AccessClaims = {
  user_id: number
  user_name: string
  role_name: string
  profcen_cd: string
  financial_year: string
  is_superuser: boolean
  is_superuser_role: boolean
  sid: string
  exp: number
  iat: number
}

export function decodeClaims(token: string | null): AccessClaims | null {
  if (!token) return null
  try {
    return jwtDecode<AccessClaims>(token)
  } catch {
    return null
  }
}

export function useAccessToken(): string | null {
  return useSyncExternalStore(subscribeAccessToken, getAccessToken)
}

export function useSession(): AccessClaims | null {
  return decodeClaims(useAccessToken())
}

/** Goes first in every query key, so data of one unit or year is never shown in another (section 4.8). */
export function sessionKey(session: AccessClaims | null): readonly string[] {
  return session ? [session.sid, session.profcen_cd, session.financial_year] : ['signed-out']
}

/** The `next` address only when it is a path inside this app. */
export function safeNext(next: string | null): string {
  if (!next || !next.startsWith('/') || next.startsWith('//') || next.startsWith('/login'))
    return '/'
  return next
}
