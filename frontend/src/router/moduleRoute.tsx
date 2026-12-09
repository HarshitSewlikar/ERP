import type { RouteObject } from 'react-router'

import { RouteLoading } from '../components/layout/RouteLoading'
import { RequireAccess } from '../app/RequireAccess'
import type { RouteHandle } from './handle'

const page = async () => ({
  Component: (await import('../features/shell/ModulePage')).ModulePage,
})

type ScreenRoute = { path: string; menuCode: string }

/** One module's routes (section 4.8). A screen sets menuCode; any other path still opens from the menu table. */
export function moduleRoute(
  module: string,
  screens: ScreenRoute[],
  indexMenuCode?: string,
): RouteObject {
  const moduleHandle = { auth: true, module } satisfies RouteHandle
  return {
    path: `/${module}`,
    Component: RequireAccess,
    handle: moduleHandle,
    HydrateFallback: RouteLoading,
    children: [
      {
        index: true,
        lazy: page,
        handle: indexMenuCode ? { ...moduleHandle, menuCode: indexMenuCode } : moduleHandle,
      },
      ...screens.map((screen) => ({
        path: screen.path,
        lazy: page,
        handle: { ...moduleHandle, menuCode: screen.menuCode } satisfies RouteHandle,
      })),
      { path: '*', lazy: page, handle: moduleHandle },
    ],
  }
}
