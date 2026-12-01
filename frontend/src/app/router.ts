import { createBrowserRouter } from 'react-router'

import { setUnauthorizedHandler } from '../lib/api/client'
import { NotFound } from './NotFound'
import { RequireAuth } from './RequireAuth'

export const router = createBrowserRouter([
  {
    path: '/login',
    handle: { auth: false },
    lazy: async () => ({ Component: (await import('../features/auth/LoginPage')).LoginPage }),
  },
  {
    Component: RequireAuth,
    children: [
      {
        index: true,
        handle: { auth: true },
        lazy: async () => ({
          Component: (await import('../features/hub/SignedInPage')).SignedInPage,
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
