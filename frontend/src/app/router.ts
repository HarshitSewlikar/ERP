import { createBrowserRouter } from 'react-router'

import { setUnauthorizedHandler } from '../lib/api/client'
import { adminRoute } from '../router/admin.routes'
import type { RouteHandle } from '../router/handle'
import { materialsRoute } from '../router/materials.routes'
import { misRoute } from '../router/mis.routes'
import { salesRoute } from '../router/sales.routes'
import { NotFound } from './NotFound'
import { RequireAccess } from './RequireAccess'

export const router = createBrowserRouter([
  {
    path: '/login',
    handle: { auth: false } satisfies RouteHandle,
    lazy: async () => ({ Component: (await import('../features/auth/LoginPage')).LoginPage }),
  },
  {
    path: '/',
    handle: { auth: false } satisfies RouteHandle,
    lazy: async () => ({ Component: (await import('../features/hub/HubPage')).HubPage }),
  },
  adminRoute,
  materialsRoute,
  salesRoute,
  misRoute,
  {
    path: '/:module',
    Component: RequireAccess,
    handle: { auth: true } satisfies RouteHandle,
    children: [
      {
        index: true,
        lazy: async () => ({
          Component: (await import('../features/shell/ModulePage')).ModulePage,
        }),
      },
      {
        path: '*',
        lazy: async () => ({
          Component: (await import('../features/shell/ModulePage')).ModulePage,
        }),
      },
    ],
  },
  { path: '*', Component: NotFound },
])

setUnauthorizedHandler(() => {
  const { pathname, search } = router.state.location
  void router.navigate(`/login?next=${encodeURIComponent(pathname + search)}`, { replace: true })
})
