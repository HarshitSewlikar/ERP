import { useEffect } from 'react'
import { Link, Navigate, useLocation, useMatches, useParams } from 'react-router'

import { AppShell } from '../../components/layout/AppShell'
import { Breadcrumbs } from '../../components/layout/Breadcrumbs'
import { findMenu, menuHref } from '../../components/layout/menu'
import { Alert } from '../../components/form'
import { landingPath } from '../../lib/auth/landing'
import { useSession } from '../../lib/auth/session'
import { useRightsState } from '../../lib/rights'
import type { RouteHandle } from '../../router/handle'
import { rememberModule } from '../../lib/auth/remember'
import { applyUnavailable } from '../../lib/screens'
import type { MenuNode } from '../../lib/api/types'
import { AdminScreen } from '../admin/AdminScreen'
import { adminKind } from '../admin/screens'
import { MaterialsDashboardPage } from '../materials/DashboardPage'
import { MisScreen } from '../mis/MisScreen'
import { SalesDashboardPage } from '../sales/DashboardPage'
import { useMe, useMenuTree, useMyModules } from '../hub/api'

/** One module: its four groups, or the "Not built yet" page for a screen that has no view yet (6.5). */
export function ModulePage() {
  const { module: param = '' } = useParams()
  const location = useLocation()
  const session = useSession()
  const modules = useMyModules()
  const me = useMe()
  const handleModule =
    useMatches()
      .map((match) => (match.handle as RouteHandle | undefined)?.module)
      .filter((value): value is string => Boolean(value))
      .at(-1) ?? ''
  const tile = modules.data?.find(
    (item) => item.module === handleModule || (param !== '' && item.route === `/${param}`),
  )
  const module = (tile?.route ?? `/${param || handleModule}`).replace(/^\//, '')
  const tree = useMenuTree(tile?.module ?? '')
  const menuCode =
    useMatches()
      .map((match) => (match.handle as RouteHandle | undefined)?.menuCode)
      .filter((code): code is string => Boolean(code))
      .at(-1) ?? ''
  const rights = useRightsState(menuCode)

  useEffect(() => {
    if (session && tile) rememberModule(session.user_name, tile.module)
  }, [session, tile])

  if (modules.isSuccess && !tile) {
    const dest = landingPath(
      (modules.data ?? []).map((item) => item.route),
      '/',
    )
    return <Navigate to={dest} replace />
  }

  const menus = applyUnavailable(
    tree.data?.menus ?? [],
    me.data?.feature_flags?.show_unavailable_menus === true,
    me.data?.flags?.superuser === true,
  )
  const route = tile?.route ?? `/${module}`
  const screen = findMenu(
    menus,
    (node) => menuHref(route, node) === location.pathname && node.children.length === 0,
  )
  const onHome = (location.pathname === route || location.pathname === `${route}/`) && menuCode === ''
  const treeAllows = Boolean(screen && screen.permissions.can_view)
  const rightsAllow = menuCode === '' || !rights.ready || rights.flags.can_view
  const allowed = treeAllows && rightsAllow

  return (
    <AppShell moduleRoute={route} menus={menus} pathname={location.pathname}>
      <Breadcrumbs
        moduleName={tile?.name ?? module}
        moduleRoute={route}
        menus={menus}
        pathname={location.pathname}
      />
      {tree.isError && <Alert>{tree.error.message}</Alert>}
      {tree.isSuccess && !onHome && !allowed && <Alert>You do not have this screen.</Alert>}
      {!onHome && screen && allowed && screen.form_name === 'MATERIALSDASHBOARD' ? (
        <MaterialsDashboardPage />
      ) : !onHome && screen && allowed && screen.form_name === 'SALESDASHBOARD' ? (
        <SalesDashboardPage />
      ) : !onHome && screen && allowed && screen.form_name === 'FRMMISINFO' ? (
        <MisScreen />
      ) : !onHome && screen && allowed && adminKind(screen.form_name) ? (
        <AdminScreen formName={screen.form_name} />
      ) : !onHome && screen && allowed ? (
        <NotBuiltYet name={screen.menu_name} />
      ) : (
        <ModuleHome name={tile?.name ?? module} menus={menus} route={route} />
      )}
    </AppShell>
  )
}

function ModuleHome({ name, menus, route }: { name: string; menus: MenuNode[]; route: string }) {
  return (
    <div className="space-y-4">
      <h1 className="text-xl font-semibold">{name}</h1>
      <div className="grid gap-3 sm:grid-cols-2">
        {menus.map((group) => (
          <section
            key={group.menu_id}
            className="rounded-lg border border-stone-200 bg-white p-4 dark:border-stone-800 dark:bg-stone-900"
          >
            <h2 className="mb-2 font-medium">{group.menu_name}</h2>
            <ul className="space-y-1 text-sm">
              {leaves(group).map((item) => (
                <li key={item.menu_id}>
                  <Link
                    to={menuHref(route, item)}
                    className="text-teal-800 hover:underline dark:text-teal-300"
                  >
                    {item.menu_name}
                    {item.is_report ? ' (report)' : ''}
                  </Link>
                </li>
              ))}
            </ul>
          </section>
        ))}
      </div>
    </div>
  )
}

function leaves(node: MenuNode): MenuNode[] {
  if (node.children.length === 0) return [node]
  return node.children.flatMap(leaves)
}

function NotBuiltYet({ name }: { name: string }) {
  return (
    <section className="rounded-lg border border-dashed border-stone-300 p-8 dark:border-stone-700">
      <h1 className="text-xl font-semibold">{name}</h1>
      <p className="mt-2 text-stone-500">Not built yet.</p>
    </section>
  )
}
