import type { ReactNode } from 'react'
import { useSearchParams } from 'react-router'

import { Alert, Button, TextField } from '../form'

type Props<T> = {
  label: string
  items: T[] | undefined
  pending: boolean
  error?: string
  empty: string
  render: (item: T) => ReactNode
}

/** Search-first list. The criteria live in the URL (section 4.8, plan E-09). Nothing loads until a search. */
export function SearchList<T>({ label, items, pending, error, empty, render }: Props<T>) {
  const [params, setParams] = useSearchParams()
  const q = params.get('q') ?? ''
  return (
    <div className="space-y-4">
      <form
        className="flex flex-col gap-2 sm:flex-row sm:items-end"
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
      {pending && <p className="text-sm text-stone-500">Loading...</p>}
      {!pending && q && items?.length === 0 && <p className="text-sm text-stone-500">{empty}</p>}
      {!pending && !q && <p className="text-sm text-stone-500">Search to see results.</p>}
      <ul className="space-y-1 text-sm">
        {(q ? (items ?? []) : []).map((item, index) => (
          <li key={index}>{render(item)}</li>
        ))}
      </ul>
    </div>
  )
}
