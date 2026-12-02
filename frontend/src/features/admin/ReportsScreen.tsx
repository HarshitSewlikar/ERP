import { useState } from 'react'

import { DataTable } from '../../components/data/DataTable'
import { Alert, Button, TextField } from '../../components/form'
import { api } from '../../lib/api/client'
import { useAdminQuery } from './api'

type Report = { columns: string[]; rows: Record<string, unknown>[]; total: number }

export function ReportsScreen({
  title,
  path,
  filters,
}: {
  title: string
  path: string
  filters: { name: string; label: string }[]
}) {
  const [values, setValues] = useState<Record<string, string>>({})
  const [error, setError] = useState('')
  const queryText = filters
    .filter((filter) => values[filter.name])
    .map((filter) => `${filter.name}=${encodeURIComponent(values[filter.name])}`)
    .join('&')
  const report = useAdminQuery<Report>(queryText ? `${path}?${queryText}` : path)

  async function download(kind: 'xlsx' | 'pdf') {
    setError('')
    try {
      const joiner = path.includes('?') || queryText ? '&' : '?'
      const suffix = queryText ? `?${queryText}${joiner}export=${kind}` : `?export=${kind}`
      const response = await api.get(`${path}${suffix}`, { responseType: 'blob' })
      const url = URL.createObjectURL(response.data)
      const link = document.createElement('a')
      link.href = url
      link.download = `${title}.${kind === 'xlsx' ? 'xlsx' : 'pdf'}`
      link.click()
      URL.revokeObjectURL(url)
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : 'The file could not be downloaded.')
    }
  }

  const rows = report.data?.rows ?? []
  return (
    <div className="space-y-4">
      <h1 className="text-xl font-semibold">{title}</h1>
      <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
        {filters.map((filter) => (
          <TextField
            key={filter.name}
            label={filter.label}
            value={values[filter.name] ?? ''}
            onChange={(event) => setValues({ ...values, [filter.name]: event.target.value })}
          />
        ))}
      </div>
      {error && <Alert>{error}</Alert>}
      {report.isError && <Alert>{report.error.message}</Alert>}
      {report.data && <p className="text-sm text-stone-500">Total {report.data.total}</p>}
      {rows.length > 0 && (
        <DataTable
          caption={title}
          rowKey={(row) => JSON.stringify(row)}
          rows={rows}
          columns={(report.data?.columns ?? []).map((column) => ({
            header: column,
            cell: (row: Record<string, unknown>) => String(row[column] ?? ''),
          }))}
        />
      )}
      <div className="flex gap-2">
        <Button type="button" variant="secondary" onClick={() => void download('xlsx')}>
          Excel
        </Button>
        <Button type="button" variant="secondary" onClick={() => void download('pdf')}>
          PDF
        </Button>
      </div>
    </div>
  )
}
