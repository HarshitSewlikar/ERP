import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'

import { DataTable } from '../../components/data/DataTable'
import { Dialog } from '../../components/data/Dialog'
import { ReasonDialog } from '../../components/data/ReasonDialog'
import { PageHeader } from '../../components/layout/PageHeader'
import { MetricCard } from '../dashboards/MetricCard'
import { Alert, Busy, Button, Status, TextField } from '../../components/form'
import { api } from '../../lib/api/client'
import type { ApiError } from '../../lib/api/errors'
import type { Envelope } from '../../lib/api/types'
import { sessionKey, useSession } from '../../lib/auth/session'

import { CentresScreen, CompanyScreen, MenusScreen, RolesScreen, YearsScreen } from './Masters'
import { ReportsScreen } from './ReportsScreen'
import { RightsScreen } from './RightsScreen'
import { UsersScreen } from './UsersScreen'
import { useAdminQuery, useAdminWrite } from './api'
import { adminKind } from './screens'

export function AdminScreen({ formName }: { formName: string }) {
  const kind = adminKind(formName)
  if (kind === 'dashboard') return <Dashboard />
  if (kind === 'users') return <UsersScreen />
  if (kind === 'roles') return <RolesScreen />
  if (kind === 'menus') return <MenusScreen />
  if (kind === 'centres') return <CentresScreen />
  if (kind === 'years') return <YearsScreen />
  if (kind === 'company') return <CompanyScreen />
  if (kind === 'switches') return <SwitchesScreen />
  if (kind === 'numbering') return <NumberingScreen />
  if (kind === 'rights-grid') return <RightsScreen />
  if (kind === 'user-report')
    return (
      <ReportsScreen
        title="User list"
        formName="rptAdminUserList"
        path="/api/admin/reports/users/"
        filters={[
          { name: 'user_name', label: 'User name' },
          { name: 'role_name', label: 'Role' },
          { name: 'active', label: 'Active (Y or N)' },
        ]}
      />
    )
  if (kind === 'logins')
    return (
      <ReportsScreen
        title="Login history"
        formName="rptAdminLoginHistory"
        path="/api/admin/reports/login-history/"
        filters={[
          { name: 'user_name', label: 'User name' },
          { name: 'event', label: 'Event' },
          { name: 'date_from', label: 'From' },
          { name: 'date_to', label: 'To' },
        ]}
      />
    )
  if (kind === 'rights')
    return (
      <ReportsScreen
        title="Rights report"
        formName="rptAdminRights"
        path="/api/admin/reports/rights/"
        filters={[
          { name: 'by', label: 'By (role, user or menu)' },
          { name: 'role_name', label: 'Role' },
          { name: 'user_name', label: 'User' },
          { name: 'menu_id', label: 'Menu id' },
        ]}
      />
    )
  if (kind === 'logs')
    return (
      <ReportsScreen
        title="System logs"
        formName="SystemLogs"
        path="/api/admin/system-logs/"
        filters={[
          { name: 'user_name', label: 'User' },
          { name: 'module', label: 'Module' },
          { name: 'document', label: 'Document number' },
          { name: 'date_from', label: 'From' },
          { name: 'date_to', label: 'To' },
        ]}
      />
    )
  return null
}

type Figure = { key: string; label: string; value: number; route: string }
type RoleCount = { role_name: string; users: number }
type Change = {
  at: string
  actor_name: string
  action: string
  target_label: string
  reason: string
}

function Dashboard() {
  const session = useSession()
  const query = useQuery({
    queryKey: [...sessionKey(session), 'admin-dashboard'],
    queryFn: async () =>
      (
        await api.get<
          Envelope<{ figures: Figure[]; roles: RoleCount[]; recent_changes: Change[] }>
        >('/api/admin/dashboard/')
      ).data.data,
  })
  if (query.isError) return <Alert>{(query.error as ApiError).message}</Alert>
  if (!query.data) return <Busy>Loading the dashboard...</Busy>
  return (
    <div className="space-y-6">
      <PageHeader
        kicker="Administration"
        title="Dashboard"
        description="Roles, users and recently audited administrative changes."
      />
      <div className="grid gap-3 sm:grid-cols-3">
        {query.data.figures.map((figure) => (
          <MetricCard
            key={figure.key}
            label={figure.label}
            value={String(figure.value)}
            href={figure.route || undefined}
          />
        ))}
      </div>
      <DataTable
        caption="Roles"
        rows={query.data.roles}
        rowKey={(role) => role.role_name}
        columns={[
          { header: 'Role', cell: (role) => role.role_name },
          { header: 'Users', align: 'end', cell: (role) => role.users },
        ]}
      />
      <section>
        <h2 className="mb-2 text-h3 text-foreground">Last 10 admin changes</h2>
        <ul className="space-y-2 text-sm">
          {query.data.recent_changes.map((change) => (
            <li
              key={`${change.at}-${change.target_label}`}
              className="rounded-md border border-border bg-surface p-3"
            >
              <p className="text-sm text-muted-foreground">{change.at}</p>
              <p>
                {change.actor_name} {change.action} {change.target_label}
              </p>
              <p>{change.reason}</p>
            </li>
          ))}
        </ul>
      </section>
    </div>
  )
}

type Flag = { id: number; key: string; profcen_cd: string; enabled: boolean }
type Policy = { id: number; key: string; value: string }
type Series = {
  register: string
  document: string
  doc_type: string
  period: string
  start_no: string
  last_no: string
  doc_date: string
}

function SwitchesScreen() {
  const query = useAdminQuery<{ feature_flags: Flag[]; policies: Policy[] }>(
    '/api/admin/feature-switches/',
  )
  const write = useAdminWrite()
  const [editing, setEditing] = useState<Flag | Policy | null>(null)
  const [kind, setKind] = useState<'flag' | 'policy'>('flag')
  const [value, setValue] = useState('')
  const [reason, setReason] = useState('')
  const [error, setError] = useState('')
  if (query.isError) return <Alert>{query.error.message}</Alert>
  if (!query.data) return <Busy>Loading switches...</Busy>

  async function save() {
    if (!editing) return
    if (reason.trim().length < 3) {
      setError('Give a reason of at least 3 characters.')
      return
    }
    setError('')
    try {
      if (kind === 'flag') {
        const flag = editing as Flag
        await write.mutateAsync({
          method: 'patch',
          path: `/api/admin/feature-switches/${flag.id}/`,
          body: { enabled: !flag.enabled, reason },
        })
      } else {
        await write.mutateAsync({
          method: 'patch',
          path: `/api/admin/feature-switches/policies/${editing.id}/`,
          body: { value, reason },
        })
      }
      setEditing(null)
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : 'The change failed.')
    }
  }

  return (
    <div className="space-y-6">
      <PageHeader title="Feature switches" />
      <DataTable
        caption="Feature flags"
        rowKey={(row) => row.id}
        rows={query.data.feature_flags}
        columns={[
          { header: 'Key', cell: (row) => row.key },
          { header: 'Unit', cell: (row) => row.profcen_cd || 'All' },
          { header: 'On', cell: (row) => (row.enabled ? 'Yes' : 'No') },
          {
            header: 'Action',
            cell: (row) => (
              <Button
                type="button"
                size="sm"
                variant="secondary"
                onClick={() => {
                  setKind('flag')
                  setEditing(row)
                  setReason('')
                }}
              >
                {row.enabled ? 'Turn off' : 'Turn on'}
              </Button>
            ),
          },
        ]}
      />
      <DataTable
        caption="Policies"
        rowKey={(row) => row.id}
        rows={query.data.policies}
        columns={[
          { header: 'Key', cell: (row) => row.key },
          { header: 'Value', cell: (row) => row.value },
          {
            header: 'Action',
            cell: (row) => (
              <Button
                type="button"
                size="sm"
                variant="secondary"
                onClick={() => {
                  setKind('policy')
                  setEditing(row)
                  setValue(row.value)
                  setReason('')
                }}
              >
                Edit
              </Button>
            ),
          },
        ]}
      />
      {editing && (
        <Dialog
          title="Reason for the change"
          onClose={() => setEditing(null)}
          footer={
            <>
              <Button type="button" variant="secondary" onClick={() => setEditing(null)}>
                Cancel
              </Button>
              <Button type="button" onClick={() => void save()}>
                Save
              </Button>
            </>
          }
        >
          {error && <Alert>{error}</Alert>}
          {kind === 'policy' && (
            <TextField
              label="Value"
              value={value}
              onChange={(event) => setValue(event.target.value)}
            />
          )}
          <TextField
            label="Reason"
            value={reason}
            hint="At least 3 characters."
            onChange={(event) => setReason(event.target.value)}
          />
        </Dialog>
      )}
    </div>
  )
}

function NumberingScreen() {
  const query = useAdminQuery<Series[]>('/api/admin/numbering/')
  const write = useAdminWrite()
  const [next, setNext] = useState<Record<string, string>>({})
  const [error, setError] = useState('')
  const [saved, setSaved] = useState('')
  const [pending, setPending] = useState<null | { title: string; body: Record<string, string> }>(
    null,
  )
  if (query.isError) return <Alert>{query.error.message}</Alert>
  if (!query.data) return <Busy>Loading number series...</Busy>
  const rows = query.data

  async function post(body: Record<string, string>, reason: string) {
    setError('')
    setSaved('')
    try {
      await write.mutateAsync({
        method: 'post',
        path: '/api/admin/numbering/',
        body: { ...body, reason },
      })
      setSaved('Saved.')
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : 'The change failed.')
    }
  }

  return (
    <div className="space-y-4">
      <PageHeader
        title="Document numbering"
        actions={
          <Button
            type="button"
            variant="secondary"
            disabled={write.isPending}
            onClick={() =>
              setPending({ title: "Create next year's rows", body: { action: 'copy_next_year' } })
            }
          >
            Create next year's rows
          </Button>
        }
      />
      {error && <Alert>{error}</Alert>}
      {saved && <Status>{saved}</Status>}
      <DataTable
        caption="Number series"
        rowKey={(row) => `${row.register}-${row.document}-${row.doc_type}`}
        rows={rows}
        columns={[
          { header: 'Register', cell: (row) => row.register },
          { header: 'Document', cell: (row) => row.document },
          { header: 'Type', cell: (row) => row.doc_type },
          { header: 'Last', cell: (row) => row.last_no },
          { header: 'Closed', cell: (row) => row.doc_date || 'Open' },
          {
            header: 'Move forward',
            cell: (row) => {
              const key = `${row.register}:${row.document}:${row.doc_type}`
              return (
                <span className="flex flex-wrap items-center gap-2">
                  <input
                    aria-label={`New last number for ${row.document}`}
                    className="w-28 rounded border border-border px-2 py-1"
                    value={next[key] ?? ''}
                    onChange={(event) => setNext({ ...next, [key]: event.target.value })}
                  />
                  <Button
                    type="button"
                    size="sm"
                    variant="secondary"
                    disabled={write.isPending}
                    onClick={() =>
                      setPending({
                        title: `Move ${row.document}`,
                        body: {
                          action: 'move',
                          register: row.register,
                          document: row.document,
                          doc_type: row.doc_type,
                          last_no: next[key] ?? '',
                        },
                      })
                    }
                  >
                    Move
                  </Button>
                  <Button
                    type="button"
                    size="sm"
                    variant="secondary"
                    disabled={write.isPending}
                    onClick={() =>
                      setPending({
                        title: `Close ${row.document}`,
                        body: {
                          action: 'close',
                          register: row.register,
                          document: row.document,
                          doc_type: row.doc_type,
                        },
                      })
                    }
                  >
                    Close
                  </Button>
                </span>
              )
            },
          },
        ]}
      />
      {pending && (
        <ReasonDialog
          title={pending.title}
          onClose={() => setPending(null)}
          onConfirm={(reason) => {
            void post(pending.body, reason)
            setPending(null)
          }}
        />
      )}
    </div>
  )
}
