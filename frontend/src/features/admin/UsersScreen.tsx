import { useState } from 'react'
import { useSearchParams } from 'react-router'

import { Dialog } from '../../components/data/Dialog'
import { SearchList } from '../../components/data/SearchList'
import { Alert, Button, SelectField, TextField } from '../../components/form'
import type { ApiError } from '../../lib/api/errors'
import type { Envelope } from '../../lib/api/types'
import { useRights } from '../../lib/rights'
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
  const [params] = useSearchParams()
  const q = params.get('q') ?? ''
  const [creating, setCreating] = useState(false)
  const [editing, setEditing] = useState<UserRow | null>(null)
  const [sessionsFor, setSessionsFor] = useState<UserRow | null>(null)
  const [notice, setNotice] = useState('')
  const [error, setError] = useState('')
  const query = useQuery({
    queryKey: [...sessionKey(session), 'admin-users', q],
    queryFn: async () =>
      (await api.get<Envelope<UserRow[]>>('/api/admin/users/', { params: { q } })).data.data,
    enabled: q.length > 0 && rights.can_view,
  })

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
      <div className="flex items-center justify-between gap-3">
        <h1 className="text-xl font-semibold">User management</h1>
        {rights.can_add && (
          <Button type="button" onClick={() => setCreating(true)}>
            Add user
          </Button>
        )}
      </div>
      {notice && <Alert>{notice}</Alert>}
      {error && <Alert>{error}</Alert>}
      <SearchList
        label="Search"
        items={query.data}
        pending={query.isFetching}
        error={query.isError ? (query.error as ApiError).message : undefined}
        empty="No user matches."
        render={(user) => (
          <span className="flex flex-wrap items-center justify-between gap-2">
            <span>
              {user.user_name} · {user.role_name} · units {user.units.join(', ') || 'none'} ·{' '}
              {user.is_active ? 'active' : 'inactive'}
              {user.locked ? ' · locked' : ''}
            </span>
            <span className="flex flex-wrap gap-2">
              {rights.can_edit && (
                <Button type="button" variant="secondary" onClick={() => setEditing(user)}>
                  Edit
                </Button>
              )}
              {rights.can_edit && user.is_active && (
                <Button
                  type="button"
                  variant="secondary"
                  onClick={() => act(`/api/admin/users/${user.id}/deactivate/`, ask('Deactivate'))}
                >
                  Deactivate
                </Button>
              )}
              {rights.can_edit && (
                <Button
                  type="button"
                  variant="secondary"
                  onClick={() =>
                    act(
                      `/api/admin/users/${user.id}/reset-password/`,
                      ask('Reset password'),
                      (data) =>
                        setNotice(
                          `Temporary password for ${user.user_name}: ${data.temporary_password}`,
                        ),
                    )
                  }
                >
                  Reset password
                </Button>
              )}
              {rights.can_edit && user.locked && (
                <Button
                  type="button"
                  variant="secondary"
                  onClick={() => act(`/api/admin/users/${user.id}/unlock/`, ask('Unlock'))}
                >
                  Unlock
                </Button>
              )}
              {rights.can_view && (
                <Button type="button" variant="secondary" onClick={() => setSessionsFor(user)}>
                  Sessions
                </Button>
              )}
            </span>
          </span>
        )}
      />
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
    </div>
  )
}

function ask(action: string): string {
  return window.prompt(`Reason for: ${action}`) ?? ''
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
  return (
    <Dialog title={title} onClose={onClose}>
      <form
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
        <Button type="submit">Save</Button>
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
  return (
    <Dialog title={`Sessions for ${user.user_name}`} onClose={onClose}>
      {sessions.isError && <Alert>{sessions.error.message}</Alert>}
      {!sessions.data?.length && <p className="text-sm text-stone-500">No open session.</p>}
      <ul className="space-y-2 text-sm">
        {(sessions.data ?? []).map((row) => (
          <li key={row.session_id} className="flex items-center justify-between gap-2">
            <span>
              {row.profcen_cd} · {row.financial_year}
            </span>
            <Button
              type="button"
              variant="secondary"
              onClick={() =>
                write.mutate(
                  {
                    method: 'delete',
                    path: `/api/admin/users/${user.id}/sessions/${row.session_id}/`,
                    body: { reason: ask('End session') },
                  },
                  { onError: (err) => onError(err.message) },
                )
              }
            >
              End
            </Button>
          </li>
        ))}
      </ul>
    </Dialog>
  )
}
