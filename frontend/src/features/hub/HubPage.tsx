import { Link, Navigate } from 'react-router'

import { AppShell } from '../../components/layout/AppShell'
import { ThemeToggle } from '../../app/theme'
import { Alert } from '../../components/form'
import { landingPath } from '../../lib/auth/landing'
import { useSession } from '../../lib/auth/session'
import { useCatalogue, useCompany, useMyModules } from './api'

const ICONS: Record<string, string> = {
  materials: 'M',
  sales: 'S',
  admin: 'A',
  mis: 'I',
  dashboard: 'D',
  payroll: 'P',
}

function Tile({ name, module, to }: { name: string; module: string; to: string }) {
  const mark = ICONS[module] ?? name.slice(0, 1).toUpperCase()
  return (
    <Link
      to={to}
      className="flex items-center gap-3 rounded-lg border border-stone-200 bg-white p-4 shadow-sm hover:border-teal-700 dark:border-stone-800 dark:bg-stone-900"
    >
      <span className="flex h-10 w-10 items-center justify-center rounded-md bg-teal-700 text-white">
        {mark}
      </span>
      <span className="font-medium">{name}</span>
    </Link>
  )
}

/** Public tiles, or the signed-in user's modules (6.5). */
export function HubPage() {
  const session = useSession()
  const company = useCompany()
  const catalogue = useCatalogue(session === null)
  const mine = useMyModules()
  const name = company.data?.name || 'Sanjeevani Mini'

  if (!session) {
    return (
      <main className="mx-auto max-w-4xl space-y-8 px-4 py-10">
        <header className="flex items-center justify-between">
          <h1 className="text-2xl font-semibold">{name}</h1>
          <ThemeToggle />
        </header>
        {catalogue.isError && <Alert>{catalogue.error.message}</Alert>}
        <div className="grid gap-3 sm:grid-cols-2">
          {(catalogue.data ?? []).map((tile) => (
            <Tile
              key={tile.module}
              name={tile.name}
              module={tile.module}
              to={`/login?next=${encodeURIComponent(tile.route)}`}
            />
          ))}
        </div>
      </main>
    )
  }

  const tiles = mine.data ?? []
  const dest = landingPath(
    tiles.map((tile) => tile.route),
    '/',
  )
  if (mine.isSuccess && dest !== '/') return <Navigate to={dest} replace />
  return (
    <AppShell>
      <h1 className="mb-6 text-xl font-semibold">Your modules</h1>
      {mine.isError && <Alert>{mine.error.message}</Alert>}
      {mine.isSuccess && tiles.length === 0 && <p>No module is open for you.</p>}
      <div className="grid gap-3 sm:grid-cols-2">
        {tiles.map((tile) => (
          <Tile key={tile.module} name={tile.name} module={tile.module} to={tile.route} />
        ))}
      </div>
    </AppShell>
  )
}
