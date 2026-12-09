import { useState, useId } from 'react'
import { useSearchParams } from 'react-router'

import { DataTable } from '../../components/data/DataTable'
import { Dialog } from '../../components/data/Dialog'
import { EmptyState } from '../../components/data/EmptyState'
import { FilterBar } from '../../components/data/FilterBar'
import { ReasonDialog } from '../../components/data/ReasonDialog'
import { PageHeader } from '../../components/layout/PageHeader'
import {
  Alert,
  Busy,
  Button,
  SelectField,
  Status,
  StatusMark,
  TextField,
} from '../../components/form'
import type { ApiError } from '../../lib/api/errors'
import type { Envelope } from '../../lib/api/types'
import { permit, useRights } from '../../lib/rights'
import { api } from '../../lib/api/client'
import { sessionKey, useSession } from '../../lib/auth/session'
import { useQuery } from '@tanstack/react-query'
import { useAdminQuery, useAdminWrite } from './api'

type UserRow = {
  id: number
  user_name: string
  email: string
  role_id: number
  role_name: string
  units: string[]
  is_active: boolean
  locked: boolean
}
type Role = { id: number; role_name: string }
type SessionRow = { session_id: string; profcen_cd: string; financial_year: string }

export function UsersScreen() {
  const session = useSession()
  const rights = useRights('UserManagement')
  const roles = useAdminQuery<Role[]>('/api/admin/roles/')
  const write = useAdminWrite()
  const [params, setParams] = useSearchParams()
  const q = params.get('q') ?? ''
  const [creating, setCreating] = useState(false)
  const [editing, setEditing] = useState<UserRow | null>(null)
  const [sessionsFor, setSessionsFor] = useState<UserRow | null>(null)
  const [notice, setNotice] = useState('')
  const [error, setError] = useState('')
  const [pending, setPending] = useState<{ title: string; run: (reason: string) => void } | null>(
    null,
  )
  const query = useQuery({
    queryKey: [...sessionKey(session), 'admin-users', q],
    queryFn: async () =>
      (await api.get<Envelope<UserRow[]>>('/api/admin/users/', { params: { q } })).data.data,
    enabled: q.length > 0 && rights.can_view,
  })

  const users = query.data ?? []
  const filtered = users.filter(
    (user) =>
      !q ||
      user.user_name.toLowerCase().includes(q.toLowerCase()) ||
      user.role_name.toLowerCase().includes(q.toLowerCase()) ||
      user.email.toLowerCase().includes(q.toLowerCase()),
  )

  function act(
    path: string,
    reason: string,
    onDone?: (data: { temporary_password?: string }) => void,
  ) {
    write.mutate(
      { method: 'post', path, body: { reason } },
      {
        onSuccess: (data) => onDone?.(data as { temporary_password?: string }),
        onError: (err) => setError(err.message),
      },
    )
  }

  return (
    <div className="space-y-4">
      <PageHeader
        title="User management"
        actions={
          permit(rights, rights.can_add) && (
            <Button type="button" disabled={!rights.ready} onClick={() => setCreating(true)}>
              Add user
            </Button>
          )
        }
      />
      {notice && (
        <div className="flex items-start justify-between gap-3">
          <Status>{notice}</Status>
          <Button type="button" variant="secondary" onClick={() => setNotice('')}>
            Dismiss
          </Button>
        </div>
      )}
      {error && <Alert>{error}</Alert>}
      {query.isError && <Alert>{(query.error as ApiError).message}</Alert>}
      {!query.data && q.length === 0 && (
        <EmptyState>
          <p className="text-sm text-muted-foreground">Search to see results.</p>
        </EmptyState>
      )}
      {!query.data && q.length > 0 && <Busy>Loading users...</Busy>}
      {query.data && (
        <>
          <FilterBar>
            <form
              className="flex flex-wrap items-end gap-2"
              onSubmit={(event) => {
                event.preventDefault()
                const next = String(new FormData(event.currentTarget).get('q') ?? '').trim()
                setParams(next ? { q: next } : {})
              }}
            >
              <div className="w-64">
                <TextField label="Search" name="q" defaultValue={q} />
              </div>
              <Button type="submit">Search</Button>
            </form>
          </FilterBar>
          {filtered.length === 0 && (
            <EmptyState>
              <p className="text-sm text-muted-foreground">
                {q ? 'No users match your search.' : 'Search to see results.'}
              </p>
              {permit(rights, rights.can_add) && (
                <Button
                  type="button"
                  variant="primary"
                  onClick={() => setCreating(true)}
                  className="mt-3"
                >
                  Add user
                </Button>
              )}
            </EmptyState>
          )}
          {filtered.length > 0 && (
            <DataTable
              caption="Users"
              rows={filtered}
              rowKey={(user) => user.id}
              density="dense"
              columns={[
                { header: 'User', cell: (user) => user.user_name },
                { header: 'Role', cell: (user) => user.role_name },
                { header: 'Units', cell: (user) => user.units.join(', ') || 'none' },
                {
                  header: 'Status',
                  cell: (user) => (
                    <span className="flex gap-1">
                      <StatusMark value={user.is_active ? 'active' : 'inactive'} />
                      {user.locked && <StatusMark value="locked" />}
                    </span>
                  ),
                },
                {
                  header: 'Actions',
                  cell: (user) => (
                    <span className="flex flex-wrap gap-2">
                      {permit(rights, rights.can_edit) && (
                        <Button
                          type="button"
                          size="sm"
                          variant="secondary"
                          disabled={!rights.ready}
                          onClick={() => setEditing(user)}
                        >
                          Edit
                        </Button>
                      )}
                      {permit(rights, rights.can_edit) && (
                        <Button
                          type="button"
                          size="sm"
                          variant="secondary"
                          disabled={!rights.ready}
                          onClick={() =>
                            setPending({
                              title: 'Reset password',
                              run: (reason) =>
                                act(`/api/admin/users/${user.id}/reset-password/`, reason, (data) =>
                                  setNotice(
                                    `Temporary password for ${user.user_name}: ${data.temporary_password}`,
                                  ),
                                ),
                            })
                          }
                        >
                          Reset password
                        </Button>
                      )}
                      {permit(rights, rights.can_edit) && user.locked && (
                        <Button
                          type="button"
                          size="sm"
                          variant="secondary"
                          disabled={!rights.ready}
                          onClick={() =>
                            setPending({
                              title: 'Unlock',
                              run: (reason) => act(`/api/admin/users/${user.id}/unlock/`, reason),
                            })
                          }
                        >
                          Unlock
                        </Button>
                      )}
                      {permit(rights, rights.can_view) && (
                        <Button
                          type="button"
                          size="sm"
                          variant="secondary"
                          onClick={() => setSessionsFor(user)}
                        >
                          Sessions
                        </Button>
                      )}
                      {permit(rights, rights.can_edit) && user.is_active && (
                        <Button
                          type="button"
                          size="sm"
                          variant="destructive"
                          disabled={!rights.ready}
                          onClick={() =>
                            setPending({
                              title: 'Deactivate',
                              run: (reason) =>
                                act(`/api/admin/users/${user.id}/deactivate/`, reason),
                            })
                          }
                        >
                          Deactivate
                        </Button>
                      )}
                    </span>
                  ),
                },
              ]}
            />
          )}
        </>
      )}
      {creating && (
        <UserDialog
          title="Add user"
          roles={roles.data ?? []}
          onClose={() => setCreating(false)}
          onSubmit={(body) =>
            write.mutate(
              { method: 'post', path: '/api/admin/users/', body },
              {
                onSuccess: (data) => {
                  const created = data as { temporary_password?: string; user_name?: string }
                  setNotice(
                    `Temporary password for ${created.user_name}: ${created.temporary_password}`,
                  )
                  setCreating(false)
                },
                onError: (err) => setError(err.message),
              },
            )
          }
        />
      )}
      {editing && (
        <UserDialog
          title={`Edit ${editing.user_name}`}
          roles={roles.data ?? []}
          initial={editing}
          onClose={() => setEditing(null)}
          onSubmit={(body) =>
            write.mutate(
              { method: 'patch', path: `/api/admin/users/${editing.id}/`, body },
              { onSuccess: () => setEditing(null), onError: (err) => setError(err.message) },
            )
          }
        />
      )}
      {sessionsFor && (
        <SessionsDialog
          user={sessionsFor}
          onClose={() => setSessionsFor(null)}
          onError={setError}
        />
      )}
      {pending && (
        <ReasonDialog
          title={pending.title}
          onClose={() => setPending(null)}
          onConfirm={(reason) => {
            pending.run(reason)
            setPending(null)
          }}
        />
      )}
    </div>
  )
}

function UserDialog({
  title,
  roles,
  initial,
  onClose,
  onSubmit,
}: {
  title: string
  roles: Role[]
  initial?: UserRow
  onClose: () => void
  onSubmit: (body: Record<string, unknown>) => void
}) {
  const formId = useId()
  return (
    <Dialog
      title={title}
      onClose={onClose}
      footer={
        <>
          <Button type="button" variant="secondary" onClick={onClose}>
            Cancel
          </Button>
          <Button type="submit" form={formId} variant="primary">
            Save
          </Button>
        </>
      }
    >
      <form
        id={formId}
        className="space-y-3"
        onSubmit={(event) => {
          event.preventDefault()
          const data = new FormData(event.currentTarget)
          onSubmit({
            user_name: data.get('user_name'),
            email: data.get('email'),
            role_id: Number(data.get('role_id')),
            units: String(data.get('units') ?? '')
              .split(',')
              .map((part) => part.trim())
              .filter(Boolean),
            is_active: data.get('is_active') === 'on',
            reason: data.get('reason'),
          })
        }}
      >
        <TextField
          label="User name"
          name="user_name"
          defaultValue={initial?.user_name}
          required
          readOnly={Boolean(initial)}
        />
        <TextField label="Email" name="email" defaultValue={initial?.email} />
        <SelectField
          label="Role"
          name="role_id"
          defaultValue={initial ? String(initial.role_id) : ''}
          options={roles.map((role) => ({ value: String(role.id), label: role.role_name }))}
        />
        <TextField
          label="Units"
          name="units"
          defaultValue={initial?.units.join(', ')}
          hint="Codes separated by commas, for example 1, 2."
        />
        <label className="flex items-center gap-2 text-sm">
          <input type="checkbox" name="is_active" defaultChecked={initial?.is_active ?? true} />
          Active
        </label>
        <TextField label="Reason" name="reason" required hint="At least 3 characters." />
      </form>
    </Dialog>
  )
}

function SessionsDialog({
  user,
  onClose,
  onError,
}: {
  user: UserRow
  onClose: () => void
  onError: (message: string) => void
}) {
  const sessions = useAdminQuery<SessionRow[]>(`/api/admin/users/${user.id}/sessions/`)
  const write = useAdminWrite()
  const [ending, setEnding] = useState<string | null>(null)
  return (
    <>
      <Dialog title={`Sessions for ${user.user_name}`} onClose={onClose}>
        {sessions.isError && <Alert>{sessions.error.message}</Alert>}
        {!sessions.data?.length && (
          <p className="text-sm text-muted-foreground">No open session.</p>
        )}
        <ul className="space-y-2 text-sm">
          {(sessions.data ?? []).map((row) => (
            <li key={row.session_id} className="flex items-center justify-between gap-2">
              <span>
                {row.profcen_cd} · {row.financial_year}
              </span>
              <Button
                type="button"
                size="sm"
                variant="secondary"
                onClick={() => setEnding(row.session_id)}
              >
                End
              </Button>
            </li>
          ))}
        </ul>
      </Dialog>
      {ending && (
        <ReasonDialog
          title="End session"
          onClose={() => setEnding(null)}
          onConfirm={(reason) => {
            write.mutate(
              {
                method: 'delete',
                path: `/api/admin/users/${user.id}/sessions/${ending}/`,
                body: { reason },
              },
              { onError: (err) => onError(err.message) },
            )
            setEnding(null)
          }}
        />
      )}
    </>
  )
}
