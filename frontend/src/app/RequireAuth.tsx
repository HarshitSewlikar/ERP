import { Navigate, Outlet, useLocation } from 'react-router'

import { useAccessToken } from '../lib/auth/session'

/** Guards every signed-in route. Module and View checks join it with the menu tree (Milestone 3). */
export function RequireAuth() {
  const location = useLocation()
  if (useAccessToken() === null) {
    const next = encodeURIComponent(location.pathname + location.search)
    return <Navigate to={`/login?next=${next}`} replace />
  }
  return <Outlet />
}
