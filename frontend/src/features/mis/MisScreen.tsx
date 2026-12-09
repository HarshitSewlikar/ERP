import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'

import { DataTable } from '../../components/data/DataTable'
import { PageHeader } from '../../components/layout/PageHeader'
import { Alert, Busy } from '../../components/form'
import { Bars } from '../dashboards/Bars'
import { showNumber } from '../dashboards/format'
import { MetricCard } from '../dashboards/MetricCard'

import { api } from '../../lib/api/client'
import type { ApiError } from '../../lib/api/errors'
import type { Envelope } from '../../lib/api/types'
import { sessionKey, useSession } from '../../lib/auth/session'

const chartCard = 'rounded-md border border-border bg-surface p-4'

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
  const [tab, setTab] = useState('')
  const visible = (summary.data?.tabs ?? []).filter((item) => item.shown)
  const selected = visible.some((item) => item.key === tab) ? tab : (visible[0]?.key ?? '')
  const body = useQuery({
    queryKey: [...sessionKey(session), 'mis-tab', selected],
    queryFn: async () =>
      (await api.get<Envelope<TabBody>>(`/api/mis/summary/${selected}/`)).data.data,
    enabled: summary.isSuccess && selected !== '',
  })
  if (summary.isError) return <Alert>{(summary.error as ApiError).message}</Alert>
  if (!summary.data) return <Busy>Loading MIS...</Busy>
  return (
    <div className="space-y-4">
      <PageHeader
        kicker="Management information"
        title="MIS"
        description={`Unit ${summary.data.context.profcen} · FY ${summary.data.context.fy_label}`}
      />
      <div
        role="tablist"
        aria-label="MIS sections"
        className="flex flex-wrap gap-1 border-b border-border"
      >
        {visible.map((item) => {
          const active = item.key === selected
          return (
            <button
              key={item.key}
              type="button"
              role="tab"
              aria-selected={active}
              className={
                active
                  ? 'border-b-2 border-primary px-2 pb-2 text-sm font-semibold text-primary'
                  : 'border-b-2 border-transparent px-2 pb-2 text-sm text-muted-foreground hover:text-foreground'
              }
              onClick={() => setTab(item.key)}
            >
              {item.label}
            </button>
          )
        })}
      </div>
      {body.isError && <Alert>{(body.error as ApiError).message}</Alert>}
      {body.isFetching && !body.data && <Busy>Loading this tab...</Busy>}
      {body.data && (
        <section className="space-y-3">
          <div className="flex flex-wrap items-center justify-between gap-2 rounded-md border border-border bg-surface px-3 py-2">
            <p className="text-sm text-muted-foreground">{body.data.period}</p>
            <p className="font-mono text-[11px] uppercase tracking-[0.06em] text-muted-foreground">
              Read-only view
            </p>
          </div>
          {body.data.notes.map((note) => (
            <p key={note} className="text-sm text-muted-foreground">
              {note}
            </p>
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
          <MetricCard
            key={figure.label}
            label={figure.label}
            value={showNumber(figure.value, figure.format)}
          />
        ))}
      </div>
    )
  }
  if (block.type === 'chart') {
    return (
      <section className={chartCard}>
        <h2 className="mb-3 text-h3 text-foreground">{block.title}</h2>
        <Bars label={block.title ?? 'Chart'} series={block.series ?? []} />
      </section>
    )
  }
  const columns = block.columns ?? []
  const records = (block.rows ?? []).map((row) =>
    Object.fromEntries(columns.map((column, index) => [column, cellText(row[index])])),
  )
  return (
    <div>
      <DataTable
        caption={block.title ?? 'Table'}
        rows={records}
        rowKey={(row) => columns.map((column) => row[column]).join('|')}
        columns={columns.map((column) => ({
          header: column,
          cell: (row: Record<string, string>) => row[column],
        }))}
      />
      {block.total && (
        <p className="mt-2 text-sm">
          {block.total.label}: {showNumber(block.total.value, block.total.format)}
        </p>
      )}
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
