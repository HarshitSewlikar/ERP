import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'

import { Alert, Button } from '../../components/form'
import { Bars } from '../dashboards/Bars'
import { showNumber } from '../dashboards/format'
import { api } from '../../lib/api/client'
import type { ApiError } from '../../lib/api/errors'
import type { Envelope } from '../../lib/api/types'
import { sessionKey, useSession } from '../../lib/auth/session'

type Tab = { key: string; label: string; shown: boolean }
type Summary = { context: { fy_label: string; profcen: string }; tabs: Tab[] }
type Block = {
  type: string
  title?: string
  chart?: string
  columns?: string[]
  rows?: unknown[][]
  series?: { label: string; value: number }[]
  figures?: { label: string; value: number; format?: string }[]
  total?: { label: string; value: number; format?: string }
}
type TabBody = { label: string; period: string; blocks: Block[]; notes: string[] }

export function MisScreen() {
  const session = useSession()
  const summary = useQuery({
    queryKey: [...sessionKey(session), 'mis-summary'],
    queryFn: async () => (await api.get<Envelope<Summary>>('/api/mis/summary/')).data.data,
  })
  const [tab, setTab] = useState('sales')
  const body = useQuery({
    queryKey: [...sessionKey(session), 'mis-tab', tab],
    queryFn: async () => (await api.get<Envelope<TabBody>>(`/api/mis/summary/${tab}/`)).data.data,
    enabled: summary.isSuccess,
  })
  if (summary.isError) return <Alert>{(summary.error as ApiError).message}</Alert>
  if (!summary.data) return <p className="text-sm text-stone-500">Loading MIS...</p>
  const visible = summary.data.tabs.filter((item) => item.shown)
  return (
    <div className="space-y-4">
      <h1 className="text-xl font-semibold">
        MIS · unit {summary.data.context.profcen} · {summary.data.context.fy_label}
      </h1>
      <div className="flex flex-wrap gap-2">
        {visible.map((item) => (
          <Button key={item.key} type="button" variant={item.key === tab ? 'primary' : 'secondary'} onClick={() => setTab(item.key)}>
            {item.label}
          </Button>
        ))}
      </div>
      {body.isError && <Alert>{(body.error as ApiError).message}</Alert>}
      {body.data && (
        <section className="space-y-3">
          <p className="text-sm text-stone-500">{body.data.period}</p>
          {body.data.notes.map((note) => (
            <p key={note}>{note}</p>
          ))}
          {body.data.blocks.map((block, index) => (
            <BlockView key={index} block={block} />
          ))}
        </section>
      )}
    </div>
  )
}

function BlockView({ block }: { block: Block }) {
  if (block.type === 'stats') {
    return (
      <div className="grid gap-3 sm:grid-cols-2">
        {(block.figures ?? []).map((figure) => (
          <article key={figure.label} className="rounded-lg border border-stone-200 p-4 dark:border-stone-800">
            <p className="text-sm text-stone-500">{figure.label}</p>
            <p className="text-2xl font-semibold">{showNumber(figure.value, figure.format)}</p>
          </article>
        ))}
      </div>
    )
  }
  if (block.type === 'chart') {
    return (
      <section>
        <h2 className="mb-2 font-medium">{block.title}</h2>
        <Bars series={block.series ?? []} />
      </section>
    )
  }
  return (
    <div className="overflow-x-auto">
      <h2 className="mb-2 font-medium">{block.title}</h2>
      <table className="min-w-full text-sm">
        <thead>
          <tr>
            {(block.columns ?? []).map((column) => (
              <th key={column} className="px-2 py-1 text-left">{column}</th>
            ))}
          </tr>
        </thead>
        <tbody>
          {(block.rows ?? []).map((row, index) => (
            <tr key={index}>
              {row.map((cell, cellIndex) => (
                <td key={cellIndex} className="px-2 py-1">
                  {typeof cell === 'object' && cell && 'value' in (cell as object)
                    ? showNumber((cell as { value: number; format?: string }).value, (cell as { format?: string }).format)
                    : String(cell)}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
      {block.total && (
        <p className="mt-2 text-sm">
          {block.total.label}: {showNumber(block.total.value, block.total.format)}
        </p>
      )}
    </div>
  )
}
