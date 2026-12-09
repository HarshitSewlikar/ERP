import type { ReactNode } from 'react'
import { Link, Navigate, useSearchParams } from 'react-router'

import { EmptyState } from '../../components/data/EmptyState'
import { ModuleIcon } from '../../components/icons'
import { AppShell } from '../../components/layout/AppShell'
import { PageHeader } from '../../components/layout/PageHeader'
import { PublicFrame } from '../../components/layout/PublicFrame'
import { Alert } from '../../components/form'
import { landingPath } from '../../lib/auth/landing'
import { useSession } from '../../lib/auth/session'
import { useCatalogue, useCompany, useMyModules } from './api'

const moduleEdge: Record<string, string> = {
  materials: 'border-t-primary',
  sales: 'border-t-accent',
  finance: 'border-t-warning',
  'finance management': 'border-t-warning',
  admin: 'border-t-info',
  security: 'border-t-info',
  mis: 'border-t-success',
  payroll: 'border-t-primary',
  ppc: 'border-t-accent',
  tpm: 'border-t-success',
  calibration: 'border-t-warning',
}

function Tile({ name, module, to }: { name: string; module: string; to: string }) {
  const edge = moduleEdge[module.toLowerCase()] ?? 'border-t-border'
  return (
    <Link
      to={to}
      className={`group flex min-h-24 flex-col justify-between gap-4 rounded-md border border-t-2 border-border bg-surface p-4 transition-colors hover:border-primary/40 hover:bg-background/40 ${edge}`}
    >
      <div className="flex items-start justify-between gap-3">
        <span className="flex h-10 w-10 shrink-0 items-center justify-center rounded-sm bg-primary/10 text-primary">
          <ModuleIcon module={module} className="h-5 w-5" />
        </span>
        <span className="font-mono text-[10px] uppercase tracking-[0.12em] text-muted-foreground">
          {module}
        </span>
      </div>
      <div className="min-w-0">
        <p className="truncate text-sm font-semibold text-foreground">{name}</p>
        <span className="mt-1 inline-flex items-center gap-1 text-xs font-medium text-muted-foreground transition-colors group-hover:text-primary">
          Open <span aria-hidden="true">→</span>
        </span>
      </div>
    </Link>
  )
}

function TileGrid({ children }: { children: ReactNode }) {
  return <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4">{children}</div>
}

/** Public tiles, or the signed-in user's modules (6.5). */
export function HubPage() {
  const session = useSession()
  const [params] = useSearchParams()
  const company = useCompany()
  const catalogue = useCatalogue(session === null)
  const mine = useMyModules()
  const name = company.data?.name || 'Sanjeevani Mini'

  if (!session) {
    return (
      <PublicFrame title={name}>
        {catalogue.isError && <Alert>{catalogue.error.message}</Alert>}
        <div className="mb-6">
          <p className="text-overline text-muted-foreground">Workspace</p>
          <h2 className="mt-1 text-h1 text-foreground">Choose a module</h2>
          <p className="mt-1 max-w-xl text-sm text-muted-foreground">
            Sign in to open the module you work in. Your session context is kept per user.
          </p>
        </div>
        <TileGrid>
          {(catalogue.data ?? []).map((tile) => (
            <Tile
              key={tile.module}
              name={tile.name}
              module={tile.module}
              to={`/login?next=${encodeURIComponent(tile.route)}`}
            />
          ))}
        </TileGrid>
      </PublicFrame>
    )
  }

  const tiles = mine.data ?? []
  const dest = landingPath(
    tiles.map((tile) => tile.route),
    '/',
  )
  if (mine.isSuccess && dest !== '/' && params.get('stay') !== '1')
    return <Navigate to={dest} replace />
  return (
    <AppShell>
      <div className="mb-5">
        <PageHeader
          kicker="Workspace"
          title="Operations"
          description="Open a module, or use the module switcher to move between areas of the business."
        />
      </div>
      {mine.isError && <Alert>{mine.error.message}</Alert>}
      {mine.isSuccess && tiles.length === 0 && (
        <EmptyState>
          <p className="text-sm text-muted-foreground">No module is open for you.</p>
        </EmptyState>
      )}
      <TileGrid>
        {tiles.map((tile) => (
          <Tile key={tile.module} name={tile.name} module={tile.module} to={tile.route} />
        ))}
      </TileGrid>
    </AppShell>
  )
}
