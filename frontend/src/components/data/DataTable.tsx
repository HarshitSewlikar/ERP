import type { ReactNode } from 'react'

import { EmptyState } from './EmptyState'

export type Column<T> = {
  id?: string
  header: string
  align?: 'start' | 'end'
  cell: (row: T) => ReactNode
}

type Density = 'dense' | 'comfortable'

/** A labelled data table with sticky header, right-aligned numbers, and density control (plan E-09). */
export function DataTable<T>({
  caption,
  columns,
  rows,
  rowKey,
  density = 'dense',
  emptyMessage = 'No rows.',
}: {
  caption: string
  columns: Column<T>[]
  rows: T[]
  rowKey: (row: T) => string | number
  density?: Density
  emptyMessage?: string
}) {
  const isDense = density === 'dense'
  const cellPadY = isDense ? 'py-2' : 'py-2.5'
  const cellPadX = isDense ? 'px-3' : 'px-4'

  return (
    <section className="space-y-2">
      <div className="flex items-center justify-between gap-3">
        <h2 className="text-overline font-semibold text-muted-foreground">{caption}</h2>
        <span className="font-mono text-[11px] text-muted-foreground">
          {rows.length} row{rows.length === 1 ? '' : 's'}
        </span>
      </div>
      <div className="overflow-x-auto rounded-md border border-border bg-surface">
        <table className="min-w-full text-left text-sm">
          <caption className="sr-only">{caption}</caption>
          <thead>
            <tr className="border-b border-border bg-surface-muted">
              {columns.map((column, index) => {
                const id = column.id ?? `${column.header}-${index}`
                return (
                  <th
                    key={id}
                    scope="col"
                    className={`sticky top-0 z-20 ${cellPadX} ${cellPadY} text-left text-[11px] font-semibold uppercase tracking-[0.08em] text-muted-foreground`}
                  >
                    {column.header}
                  </th>
                )
              })}
            </tr>
          </thead>
          <tbody>
            {rows.length === 0 ? (
              <tr>
                <td colSpan={columns.length} className={`${cellPadX} py-6 text-center`}>
                  <EmptyState>{emptyMessage}</EmptyState>
                </td>
              </tr>
            ) : (
              rows.map((row, rowIndex) => {
                const id = String(rowKey(row))
                return (
                  <tr
                    key={`${id}-${rowIndex}`}
                    aria-rowindex={rowIndex + 1}
                    className={`border-t border-border transition-colors first:border-t-0 hover:bg-primary/[0.04]`}
                  >
                    {columns.map((column, index) => {
                      const key = column.id ?? `${column.header}-${index}`
                      return (
                        <td
                          key={key}
                          className={`${cellPadX} ${cellPadY} align-middle text-foreground ${
                            column.align === 'end' ? 'text-right font-mono text-numeric' : ''
                          }`}
                        >
                          {column.cell(row)}
                        </td>
                      )
                    })}
                  </tr>
                )
              })
            )}
          </tbody>
        </table>
      </div>
    </section>
  )
}
