import { Link } from 'react-router'
import { useQuery } from '@tanstack/react-query'

import { Alert } from '../../components/form'
import { api } from '../../lib/api/client'
import type { ApiError } from '../../lib/api/errors'
import type { Envelope } from '../../lib/api/types'
import { sessionKey, useSession } from '../../lib/auth/session'
import { Bars } from './Bars'
import { showNumber } from './format'

type Figure = {
  key: string
  label: string
  format: string
  value?: number
  current?: number
  previous?: number
  route?: string
}
type Chart = { key: string; label: string; series: { label: string; value: number }[]; route?: string }
type Table = { key: string; label: string; columns: string[]; rows: unknown[][]; route?: string }
type Body = { figures: Figure[]; charts: Chart[]; tables: Table[] }

export function ModuleDashboard({ title, path }: { title: string; path: string }) {
  const session = useSession()
  const query = useQuery({
    queryKey: [...sessionKey(session), 'dashboard', path],
    queryFn: async () => (await api.get<Envelope<Body>>(path)).data.data,
  })
  if (query.isError) return <Alert>{(query.error as ApiError).message}</Alert>
  if (!query.data) return <p className="text-sm text-stone-500">Loading the dashboard...</p>
  return (
    <div className="space-y-6">
      <h1 className="text-xl font-semibold">{title}</h1>
      <div className="grid gap-3 sm:grid-cols-2">
        {query.data.figures.map((figure) => (
          <Link
            key={figure.key}
            to={figure.route || '.'}
            className="rounded-lg border border-stone-200 bg-white p-4 hover:border-teal-700 dark:border-stone-800 dark:bg-stone-900"
          >
            <p className="text-sm text-stone-500">{figure.label}</p>
            {figure.format === 'compare' ? (
              <p className="text-2xl font-semibold">
                {showNumber(figure.current ?? 0, 'money')}
                <span className="ml-2 text-base font-normal text-stone-500">
                  last month {showNumber(figure.previous ?? 0, 'money')}
                </span>
              </p>
            ) : (
              <p className="text-2xl font-semibold">{showNumber(figure.value ?? 0, figure.format)}</p>
            )}
          </Link>
        ))}
      </div>
      {query.data.charts.map((chart) => (
        <section key={chart.key} className="rounded-lg border border-stone-200 p-4 dark:border-stone-800">
          <h2 className="mb-2 font-medium">{chart.label}</h2>
          <Bars series={chart.series} />
        </section>
      ))}
      {query.data.tables.map((table) => (
        <section key={table.key}>
          <h2 className="mb-2 font-medium">{table.label}</h2>
          <div className="overflow-x-auto">
            <table className="min-w-full text-sm">
              <thead>
                <tr>
                  {table.columns.map((column) => (
                    <th key={column} className="px-2 py-1 text-left">
                      {column}
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {table.rows.map((row, index) => (
                  <tr key={index}>
                    {row.map((cell, cellIndex) => (
                      <td key={cellIndex} className="px-2 py-1">
                        {cellText(cell)}
                      </td>
                    ))}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>
      ))}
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
