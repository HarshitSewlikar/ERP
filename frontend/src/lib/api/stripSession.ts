/** Unit and year come from the token. A screen that tries to send them has them removed (section 4.8). */

const SESSION_FIELDS = ['profcen_cd', 'financial_year'] as const

export function isSignInRequest(url: string | undefined): boolean {
  return url?.includes('/api/auth/login/') ?? false
}

/** Sign-in and switch-context are where the user chooses a unit and a year; nothing else may name them. */
export function choosesSession(url: string | undefined): boolean {
  return isSignInRequest(url) || (url?.includes('/api/auth/switch-context/') ?? false)
}

export function stripSessionFields<T>(value: T, url: string | undefined): T {
  if (choosesSession(url) || value === null || typeof value !== 'object' || Array.isArray(value)) {
    return value
  }
  if (value instanceof FormData || value instanceof URLSearchParams) {
    for (const field of SESSION_FIELDS) value.delete(field)
    return value
  }
  const copy: Record<string, unknown> = { ...(value as Record<string, unknown>) }
  for (const field of SESSION_FIELDS) delete copy[field]
  return copy as T
}
