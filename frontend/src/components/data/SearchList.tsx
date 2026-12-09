import type { ReactNode } from 'react'
import { useSearchParams } from 'react-router'

import { Alert, Busy, Button, TextField } from '../form'

type Props<T> = {
  label: string
  items: T[] | undefined
  pending: boolean
  error?: string
  empty: string
  itemKey?: (item: T, index: number) => string | number
  render: (item: T) => ReactNode
}

/** Search-first list. The criteria live in the URL (section 4.8, plan E-09). Nothing loads until a search. */
export function SearchList<T>({ label, items, pending, error, empty, itemKey, render }: Props<T>) {
  const [params, setParams] = useSearchParams()
  const q = params.get('q') ?? ''
  return (
    <div className="space-y-4">
      <form
        className="flex flex-col gap-3 rounded-md border border-border bg-surface p-4 sm:flex-row sm:items-end"
        onSubmit={(event) => {
          event.preventDefault()
          const data = new FormData(event.currentTarget)
          const next = String(data.get('q') ?? '').trim()
          setParams(next ? { q: next } : {})
        }}
      >
        <div className="w-full sm:w-64">
          <TextField label={label} name="q" defaultValue={q} />
        </div>
        <Button type="submit">Search</Button>
      </form>
      {error && <Alert>{error}</Alert>}
      {pending && <Busy>Loading...</Busy>}
      {!pending && q && items?.length === 0 && (
        <p className="rounded-md border border-dashed border-border bg-surface-muted/50 p-4 text-sm text-muted-foreground">
          {empty}
        </p>
      )}
      {!pending && !q && (
        <p className="rounded-md border border-dashed border-border bg-surface-muted/50 p-4 text-sm text-muted-foreground">
          Search to see results.
        </p>
      )}
      <ul className="space-y-1 text-sm">
        {(q ? (items ?? []) : []).map((item, index) => (
          <li key={itemKey ? itemKey(item, index) : index}>{render(item)}</li>
        ))}
      </ul>
    </div>
  )
}
