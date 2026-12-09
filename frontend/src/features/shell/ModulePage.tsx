import { lazy, Suspense, useEffect } from 'react'
import { Link, Navigate, useLocation, useMatches, useParams } from 'react-router'

import { EmptyState } from '../../components/data/EmptyState'
import { AppShell } from '../../components/layout/AppShell'
import { Breadcrumbs } from '../../components/layout/Breadcrumbs'
import { MenuMark } from '../../components/layout/MenuMark'
import { PageHeader } from '../../components/layout/PageHeader'
import { findMenu, menuHref } from '../../components/layout/menu'
import { Alert, Busy } from '../../components/form'
import { landingPath } from '../../lib/auth/landing'
import { useSession } from '../../lib/auth/session'
import { useRightsState } from '../../lib/rights'
import type { RouteHandle } from '../../router/handle'
import { rememberModule } from '../../lib/auth/remember'
import { applyUnavailable, isBuiltRoute, isBuiltScreen } from '../../lib/screens'
import type { MenuNode } from '../../lib/api/types'
import { adminKind } from '../admin/screens'
import { useMe, useMenuTree, useMyModules } from '../hub/api'

const AdminScreen = lazy(() =>
  import('../admin/AdminScreen').then((m) => ({ default: m.AdminScreen })),
)
const MaterialsDashboardPage = lazy(() =>
  import('../materials/DashboardPage').then((m) => ({ default: m.MaterialsDashboardPage })),
)
const MisScreen = lazy(() => import('../mis/MisScreen').then((m) => ({ default: m.MisScreen })))
const SalesDashboardPage = lazy(() =>
  import('../sales/DashboardPage').then((m) => ({ default: m.SalesDashboardPage })),
)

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

  useEffect(() => {
    if (session && tile) rememberModule(session.user_name, tile.module)
  }, [session, tile])

  useEffect(() => {
    const page = screen?.menu_name || tile?.name
    document.title = page ? `${page} · Sanjeevani Mini` : 'Sanjeevani Mini'
  }, [screen, tile])

  if (modules.isSuccess && !tile) {
    const dest = landingPath(
      (modules.data ?? []).map((item) => item.route),
      '/',
    )
    return <Navigate to={dest} replace />
  }

  const onHome =
    (location.pathname === route || location.pathname === `${route}/`) && menuCode === ''
  const treeAllows = Boolean(screen && screen.permissions.can_view)
  const rightsAllow = menuCode === '' || !rights.ready || rights.flags.can_view
  const allowed = treeAllows && rightsAllow

  return (
    <AppShell
      moduleRoute={route}
      moduleName={tile?.name}
      menus={menus}
      pathname={location.pathname}
    >
      <Breadcrumbs
        moduleName={tile?.name ?? module}
        moduleRoute={route}
        menus={menus}
        pathname={location.pathname}
      />
      {tree.isError && <Alert>{tree.error.message}</Alert>}
      {tree.isLoading && <Busy>Loading the menu...</Busy>}
      {tree.isSuccess && !onHome && screen && !allowed && (
        <Alert>You do not have this screen.</Alert>
      )}
      {tree.isSuccess && !onHome && !screen && <MissingPage backTo={route} />}
      {onHome && <ModuleHome name={tile?.name ?? module} menus={menus} route={route} />}
      {!onHome && screen && allowed && (
        <Suspense fallback={<Busy>Loading the screen...</Busy>}>
          <ScreenBody formName={screen.form_name} menuName={screen.menu_name} backTo={route} />
        </Suspense>
      )}
    </AppShell>
  )
}

function ScreenBody({
  formName,
  menuName,
  backTo,
}: {
  formName: string
  menuName: string
  backTo: string
}) {
  if (formName === 'MATERIALSDASHBOARD') return <MaterialsDashboardPage />
  if (formName === 'SALESDASHBOARD') return <SalesDashboardPage />
  if (formName === 'FRMMISINFO') return <MisScreen />
  if (adminKind(formName)) return <AdminScreen formName={formName} />
  return <NotBuiltYet name={menuName} backTo={backTo} />
}

function ModuleHome({ name, menus, route }: { name: string; menus: MenuNode[]; route: string }) {
  return (
    <div className="space-y-5">
      <PageHeader
        kicker="Module"
        title={name}
        description="Choose a screen from this module. Unavailable screens are marked and stay read-only."
      />
      {menus.length === 0 ? (
        <EmptyState>
          <p>No screens are open for you in this module.</p>
        </EmptyState>
      ) : (
        <div className="grid gap-3 sm:grid-cols-2 xl:grid-cols-3">
          {menus.map((group) => (
            <section
              key={group.menu_id}
              id={`group-${group.menu_id}`}
              className="rounded-md border border-t-2 border-border border-t-primary/40 bg-surface"
            >
              <div className="flex items-center justify-between gap-2 border-b border-border px-4 py-3">
                <h2 className="text-h3 text-foreground">{group.menu_name}</h2>
                <span className="font-mono text-[10px] uppercase tracking-[0.08em] text-muted-foreground">
                  {countLeaves(group)} screens
                </span>
              </div>
              <ul className="space-y-0.5 p-2 text-sm">
                {(group.children.length > 0 ? group.children : [group]).map((node) =>
                  node.children.length > 0 ? (
                    <li key={node.menu_id} id={`group-${node.menu_id}`} className="space-y-1 py-1">
                      <p className="px-2 text-overline text-muted-foreground">{node.menu_name}</p>
                      <ul className="space-y-0.5">
                        {node.children.map((child) =>
                          child.children.length > 0 ? (
                            <li
                              key={child.menu_id}
                              className="px-2 py-1.5 text-sm font-medium text-muted-foreground"
                            >
                              {child.menu_name}
                            </li>
                          ) : (
                            <LeafLink key={child.menu_id} node={child} route={route} />
                          ),
                        )}
                      </ul>
                    </li>
                  ) : (
                    <LeafLink key={node.menu_id} node={node} route={route} />
                  ),
                )}
              </ul>
            </section>
          ))}
        </div>
      )}
    </div>
  )
}

function countLeaves(node: MenuNode): number {
  if (node.children.length === 0) return 1
  return node.children.reduce((total, child) => total + countLeaves(child), 0)
}

function LeafLink({ node, route }: { node: MenuNode; route: string }) {
  const href = menuHref(route, node)
  const built = isBuiltRoute(href) || isBuiltScreen(node.form_name)
  return (
    <li>
      <Link
        to={href}
        className={`flex items-center justify-between gap-2 rounded-sm px-2 py-1.5 transition-colors ${
          built
            ? 'text-foreground hover:bg-background hover:text-primary'
            : 'text-muted-foreground hover:bg-background hover:text-foreground'
        }`}
        aria-disabled={built ? undefined : true}
      >
        <span className="flex min-w-0 items-center gap-2">
          <span className="truncate">{node.menu_name}</span>
          <MenuMark report={node.is_report} built={built} />
        </span>
        <span aria-hidden="true" className="text-muted-foreground">
          {built ? '→' : '·'}
        </span>
      </Link>
    </li>
  )
}

function MissingPage({ backTo }: { backTo: string }) {
  return (
    <EmptyState>
      <p className="text-base font-medium text-foreground">This page does not exist</p>
      <Link
        to={backTo}
        className="inline-flex min-h-6 items-center text-primary underline hover:underline"
      >
        Back to the module
      </Link>
    </EmptyState>
  )
}

function NotBuiltYet({ name, backTo }: { name: string; backTo: string }) {
  return (
    <div className="space-y-4">
      <PageHeader title={name} />
      <EmptyState>
        <p>Not built yet.</p>
        <Link
          to={backTo}
          className="inline-flex min-h-6 items-center text-primary underline hover:underline"
        >
          Back to the module
        </Link>
      </EmptyState>
    </div>
  )
}
