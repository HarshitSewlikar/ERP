import type { ReactNode } from 'react'

export type Column<T> = { header: string; cell: (row: T) => ReactNode }

/** A labelled table that scrolls sideways on a narrow screen (plan E-09). */
export function DataTable<T>({
  caption,
  columns,
  rows,
  rowKey,
}: {
  caption: string
  columns: Column<T>[]
  rows: T[]
  rowKey: (row: T) => string | number
}) {
  return (
    <div className="overflow-x-auto rounded-lg border border-stone-200 dark:border-stone-800">
      <table className="min-w-full text-left text-sm">
        <caption className="sr-only">{caption}</caption>
        <thead className="bg-stone-50 text-stone-500 dark:bg-stone-900">
          <tr>
            {columns.map((column) => (
              <th key={column.header} className="px-3 py-2 font-medium">
                {column.header}
              </th>
            ))}
          </tr>
        </thead>
        <tbody className="bg-white dark:bg-stone-950">
          {rows.map((row) => (
            <tr key={rowKey(row)} className="border-t border-stone-200 dark:border-stone-800">
              {columns.map((column) => (
                <td key={column.header} className="px-3 py-2 align-top">
                  {column.cell(row)}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}
