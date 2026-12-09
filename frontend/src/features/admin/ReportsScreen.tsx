import { useState } from 'react'
import axios from 'axios'

import { DataTable } from '../../components/data/DataTable'
import { FilterBar } from '../../components/data/FilterBar'
import { PageHeader } from '../../components/layout/PageHeader'
import { Alert, Busy, Button, SelectField, TextField } from '../../components/form'
import { api } from '../../lib/api/client'
import { permit, useRights } from '../../lib/rights'
import { useAdminQuery } from './api'

type Report = { columns: string[]; rows: Record<string, unknown>[]; total: number }

export function ReportsScreen({
  title,
  path,
  filters,
  formName,
}: {
  title: string
  path: string
  filters: { name: string; label: string }[]
  formName: string
}) {
  const rights = useRights(formName)
  const [values, setValues] = useState<Record<string, string>>({})
  const [error, setError] = useState('')
  const queryText = filters
    .filter((filter) => values[filter.name])
    .map((filter) => `${filter.name}=${encodeURIComponent(values[filter.name])}`)
    .join('&')
  const report = useAdminQuery<Report>(queryText ? `${path}?${queryText}` : path)

  async function download(kind: 'xlsx' | 'pdf') {
    setError('')
    const params = new URLSearchParams(queryText)
    params.set('export', kind)
    try {
      const response = await api.get(`${path}?${params.toString()}`, { responseType: 'blob' })
      const url = URL.createObjectURL(response.data)
      const link = document.createElement('a')
      link.href = url
      link.download = `${title}.${kind === 'xlsx' ? 'xlsx' : 'pdf'}`
      link.click()
      URL.revokeObjectURL(url)
    } catch (caught) {
      setError(await downloadError(caught))
    }
  }

  const rows = report.data?.rows ?? []
  return (
    <div className="space-y-4">
      <PageHeader title={title} />
      <FilterBar
        actions={
          <>
            {permit(rights, rights.can_excel) && (
              <Button
                type="button"
                variant="secondary"
                disabled={!rights.ready}
                onClick={() => void download('xlsx')}
              >
                Excel
              </Button>
            )}
            {permit(rights, rights.can_pdf) && (
              <Button
                type="button"
                variant="secondary"
                disabled={!rights.ready}
                onClick={() => void download('pdf')}
              >
                PDF
              </Button>
            )}
          </>
        }
      >
        {filters.map((filter) => (
          <div key={filter.name} className="w-48">
            <FilterField
              filter={filter}
              value={values[filter.name] ?? ''}
              onChange={(value) => setValues({ ...values, [filter.name]: value })}
            />
          </div>
        ))}
      </FilterBar>
      {error && <Alert>{error}</Alert>}
      {report.isLoading && <Busy>Loading the report...</Busy>}
      {report.isError && <Alert>{report.error.message}</Alert>}
      {report.data && <p className="text-sm text-muted-foreground">Total {report.data.total}</p>}
      {report.data && (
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
    </div>
  )
}

function FilterField({
  filter,
  value,
  onChange,
}: {
  filter: { name: string; label: string }
  value: string
  onChange: (value: string) => void
}) {
  if (filter.name === 'date_from' || filter.name === 'date_to') {
    return (
      <TextField
        label={filter.label}
        type="date"
        value={value}
        onChange={(event) => onChange(event.target.value)}
      />
    )
  }
  if (filter.name === 'active') {
    return (
      <SelectField
        label={filter.label}
        value={value}
        onChange={(event) => onChange(event.target.value)}
        options={[
          { value: '', label: 'Either' },
          { value: 'Y', label: 'Active' },
          { value: 'N', label: 'Inactive' },
        ]}
      />
    )
  }
  if (filter.name === 'by') {
    return (
      <SelectField
        label={filter.label}
        value={value}
        onChange={(event) => onChange(event.target.value)}
        options={[
          { value: '', label: 'Any' },
          { value: 'role', label: 'Role' },
          { value: 'user', label: 'User' },
          { value: 'menu', label: 'Menu' },
        ]}
      />
    )
  }
  return (
    <TextField
      label={filter.label}
      value={value}
      onChange={(event) => onChange(event.target.value)}
    />
  )
}

async function downloadError(caught: unknown): Promise<string> {
  if (axios.isAxiosError(caught) && caught.response?.data instanceof Blob) {
    try {
      const body = JSON.parse(await caught.response.data.text()) as { error?: { message?: string } }
      if (body.error?.message) return body.error.message
    } catch {
      /* the body was not the JSON envelope */
    }
  }
  return caught instanceof Error ? caught.message : 'The file could not be downloaded.'
}
