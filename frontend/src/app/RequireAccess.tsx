import { Navigate, Outlet, useLocation, useMatches } from 'react-router'

import { landingPath } from '../lib/auth/landing'
import { useAccessToken } from '../lib/auth/session'
import type { RouteHandle } from '../router/handle'
import { useMyModules } from '../features/hub/api'

/**
 * The one guard (section 4.8): signed in, then the route's module is one this user holds.
 * View on the form is checked with the route's menuCode in the module page, which keeps the shell.
 */
export function RequireAccess() {
  const location = useLocation()
  const token = useAccessToken()
  const modules = useMyModules()
  const handle = useMatches()
    .map((match) => match.handle as RouteHandle | undefined)
    .filter((item): item is RouteHandle => Boolean(item))
    .at(-1)

  if (token === null) {
    const next = encodeURIComponent(location.pathname + location.search)
    return <Navigate to={`/login?next=${next}`} replace />
  }
  if (handle?.module && modules.isSuccess) {
    const held = (modules.data ?? []).some((tile) => tile.module === handle.module)
    if (!held) {
      const dest = landingPath(
        (modules.data ?? []).map((tile) => tile.route),
        '/',
      )
      return <Navigate to={dest} replace />
    }
  }
  return <Outlet />
}
