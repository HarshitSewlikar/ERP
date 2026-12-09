import { useQuery } from '@tanstack/react-query'

import { DataTable } from '../../components/data/DataTable'
import { PageHeader } from '../../components/layout/PageHeader'
import { Alert, Busy } from '../../components/form'
import { isBuiltRoute } from '../../lib/screens'
import { api } from '../../lib/api/client'
import type { ApiError } from '../../lib/api/errors'
import type { Envelope } from '../../lib/api/types'
import { sessionKey, useSession } from '../../lib/auth/session'
import { Bars } from './Bars'
import { showNumber } from './format'
import { MetricCard } from './MetricCard'

const chartCard = 'rounded-md border border-border bg-surface p-4'

type Figure = {
  key: string
  label: string
  format: string
  value?: number
  current?: number
  previous?: number
  route?: string
}
type Chart = {
  key: string
  label: string
  series: { label: string; value: number }[]
  route?: string
}
type Table = { key: string; label: string; columns: string[]; rows: unknown[][]; route?: string }
type Body = { figures: Figure[]; charts: Chart[]; tables: Table[] }

export function ModuleDashboard({ title, path }: { title: string; path: string }) {
  const session = useSession()
  const query = useQuery({
    queryKey: [...sessionKey(session), 'dashboard', path],
    queryFn: async () => (await api.get<Envelope<Body>>(path)).data.data,
  })
  if (query.isError) return <Alert>{(query.error as ApiError).message}</Alert>
  if (!query.data) return <Busy>Loading the dashboard...</Busy>
  return (
    <div className="space-y-6">
      <PageHeader kicker="Dashboard" title={title} />
      <div className="grid gap-3 sm:grid-cols-2 xl:grid-cols-4">
        {query.data.figures.map((figure) => (
          <MetricCard
            key={figure.key}
            label={figure.label}
            value={
              figure.format === 'compare'
                ? showNumber(figure.current ?? 0, 'money')
                : showNumber(figure.value ?? 0, figure.format)
            }
            detail={
              figure.format === 'compare'
                ? `Last month ${showNumber(figure.previous ?? 0, 'money')}`
                : undefined
            }
            href={figure.route && isBuiltRoute(figure.route) ? figure.route : undefined}
          />
        ))}
      </div>
      {query.data.charts.map((chart) => (
        <section key={chart.key} className={chartCard}>
          <h2 className="mb-3 text-h3 text-foreground">{chart.label}</h2>
          <Bars label={chart.label} series={chart.series} />
        </section>
      ))}
      {query.data.tables.map((table) => {
        const records = table.rows.map((row) =>
          Object.fromEntries(table.columns.map((column, index) => [column, cellText(row[index])])),
        )
        return (
          <DataTable
            key={table.key}
            caption={table.label}
            rows={records}
            rowKey={(row) => table.columns.map((column) => row[column]).join('|')}
            columns={table.columns.map((column) => ({
              header: column,
              cell: (row: Record<string, string>) => row[column],
            }))}
          />
        )
      })}
    </div>
  )
}

function cellText(cell: unknown): string {
  if (typeof cell === 'object' && cell && 'value' in cell) {
    const packed = cell as { value: number; format?: string }
    return showNumber(packed.value, packed.format)
  }
  return String(cell ?? '')
}
