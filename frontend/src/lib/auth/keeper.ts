import { readCsrfToken, refreshAccessToken } from '../api/client'
import { getAccessToken, setAccessToken, subscribeAccessToken } from '../api/tokenStore'
import { decodeClaims } from './session'

/** Refresh this long before the access token expires (section 4.4: "shortly before"). */
export const REFRESH_LEAD_SECONDS = 60
/** A token younger than this is not refreshed again when the tab regains focus. */
export const FOCUS_MIN_AGE_SECONDS = 30

async function refreshQuietly(): Promise<void> {
  try {
    const token = await refreshAccessToken()
    if (token === null) setAccessToken(null) // the session ended elsewhere; the route guard asks for sign-in
  } catch {
    // Server unreachable: keep the token; the next request or focus tries again.
  }
}

/** Keeps the in-memory access token fresh. Returns a function that stops it. */
export function startSessionKeeper(): () => void {
  let timer: ReturnType<typeof setTimeout> | undefined

  const schedule = () => {
    clearTimeout(timer)
    const claims = decodeClaims(getAccessToken())
    if (!claims) return
    const delay = Math.max(0, (claims.exp - REFRESH_LEAD_SECONDS) * 1000 - Date.now())
    timer = setTimeout(() => void refreshQuietly(), delay)
  }

  const onFocus = () => {
    if (document.visibilityState !== 'visible') return
    const claims = decodeClaims(getAccessToken())
    if (!claims || Date.now() - claims.iat * 1000 < FOCUS_MIN_AGE_SECONDS * 1000) return
    void refreshQuietly()
  }

  const unsubscribe = subscribeAccessToken(schedule)
  window.addEventListener('focus', onFocus)
  document.addEventListener('visibilitychange', onFocus)
  schedule()
  return () => {
    clearTimeout(timer)
    unsubscribe()
    window.removeEventListener('focus', onFocus)
    document.removeEventListener('visibilitychange', onFocus)
  }
}

/** After a reload the memory token is gone; the refresh cookie brings the session back. */
export async function restoreSession(): Promise<void> {
  if (getAccessToken() || !readCsrfToken()) return
  try {
    await refreshAccessToken()
  } catch {
    // Server unreachable: the sign-in page reports it.
  }
}
