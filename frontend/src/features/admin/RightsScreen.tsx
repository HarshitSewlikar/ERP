import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'

import { Alert, Button, SelectField, TextField } from '../../components/form'
import { api } from '../../lib/api/client'
import type { Envelope } from '../../lib/api/types'
import { sessionKey, useSession } from '../../lib/auth/session'
import { useMyModules } from '../hub/api'
import { getJson, useAdminQuery, useAdminWrite } from './api'

const FLAG_NAMES = ['view', 'add', 'edit', 'delete', 'print', 'pdf', 'excel', 'approve'] as const
type FlagName = (typeof FLAG_NAMES)[number]
type Flags = Record<FlagName, boolean>
type MenuRow = { menu_id: number; menu_name: string; level: number; flags: Flags }
type Grid = {
  editable: boolean
  role_id: number
  snapshot_id: number | null
  menus: MenuRow[]
}
type Role = { id: number; role_name: string; is_superuser_role: boolean }
type Centre = { profcen_cd: string; desc: string }
type Person = { id: number; user_name: string }

export function RightsScreen() {
  const session = useSession()
  const roles = useAdminQuery<Role[]>('/api/admin/roles/')
  const centres = useAdminQuery<Centre[]>('/api/admin/profit-centres/')
  const modules = useMyModules()
  const write = useAdminWrite()
  const [subject, setSubject] = useState('role')
  const [roleId, setRoleId] = useState('')
  const [userQuery, setUserQuery] = useState('')
  const [userId, setUserId] = useState('')
  const [people, setPeople] = useState<Person[]>([])
  const [module, setModule] = useState('')
  const [unit, setUnit] = useState('1')
  const [reason, setReason] = useState('')
  const [draft, setDraft] = useState<MenuRow[] | null>(null)
  const [error, setError] = useState('')
  const [because, setBecause] = useState<string[]>([])
  const ready = Boolean((subject === 'user' ? userId : roleId) && module && unit)
  const path = ready
    ? `/api/admin/rights/grid/?subject=${subject}&role_id=${roleId}&user_id=${userId}&module=${module}&unit=${encodeURIComponent(unit)}`
    : ''
  const grid = useQuery({
    queryKey: [...sessionKey(session), 'admin', path],
    queryFn: () => getJson<Grid>(path),
    enabled: ready,
  })
  const rows = draft ?? grid.data?.menus ?? []

  function setFlag(menuId: number, name: FlagName, checked: boolean) {
    setDraft(
      rows.map((row) => {
        if (row.menu_id !== menuId) return row
        const flags = { ...row.flags, [name]: checked }
        if (name === 'view' && !checked) {
          flags.print = false
          flags.pdf = false
          flags.excel = false
        }
        return { ...row, flags }
      }),
    )
  }

  async function findUsers() {
    setError('')
    try {
      const found = await getJson<Person[]>(`/api/admin/users/?q=${encodeURIComponent(userQuery)}`)
      setPeople(found)
      if (found[0]) setUserId(String(found[0].id))
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : 'The search failed.')
    }
  }

  async function save() {
    setError('')
    try {
      await write.mutateAsync({
        method: 'post',
        path: '/api/admin/rights/grid/',
        body: {
          subject,
          role_id: Number(roleId || grid.data?.role_id || 0),
          user_id: userId ? Number(userId) : undefined,
          module,
          unit,
          menus: rows,
          reason,
        },
      })
      setDraft(null)
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : 'The save failed.')
    }
  }

  async function extra(pathName: string, body: unknown) {
    setError('')
    try {
      await write.mutateAsync({ method: 'post', path: pathName, body })
      setDraft(null)
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : 'The change failed.')
    }
  }

  async function explain(menuId: number) {
    if (!userId) return
    const body = await (
      await api.get<Envelope<{ because: string[] }>>(
        `/api/admin/rights/explain/?user_id=${userId}&menu_id=${menuId}&unit=${encodeURIComponent(unit === 'all' ? '' : unit)}`,
      )
    ).data.data
    setBecause(body.because)
  }

  return (
    <div className="space-y-4">
      <h1 className="text-xl font-semibold">Rights management</h1>
      <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
        <SelectField
          label="Whose rights"
          value={subject}
          onChange={(event) => {
            setSubject(event.target.value)
            setDraft(null)
          }}
          options={[
            { value: 'role', label: 'A role' },
            { value: 'user', label: 'A user' },
          ]}
        />
        <SelectField
          label="Role"
          value={roleId}
          onChange={(event) => {
            setRoleId(event.target.value)
            setDraft(null)
          }}
          options={(roles.data ?? []).map((role) => ({ value: String(role.id), label: role.role_name }))}
        />
        <SelectField
          label="Module"
          value={module}
          onChange={(event) => {
            setModule(event.target.value)
            setDraft(null)
          }}
          options={(modules.data ?? []).map((tile) => ({ value: tile.module, label: tile.name }))}
        />
        <SelectField
          label="Unit"
          value={unit}
          onChange={(event) => {
            setUnit(event.target.value)
            setDraft(null)
          }}
          options={[
            { value: 'all', label: 'All units' },
            ...(centres.data ?? []).map((centre) => ({
              value: centre.profcen_cd.trim(),
              label: centre.desc || centre.profcen_cd,
            })),
          ]}
        />
      </div>
      {subject === 'user' && (
        <div className="flex flex-wrap items-end gap-3">
          <TextField label="Find a user" value={userQuery} onChange={(event) => setUserQuery(event.target.value)} />
          <Button type="button" variant="secondary" onClick={() => void findUsers()}>
            Search
          </Button>
          <SelectField
            label="User"
            value={userId}
            onChange={(event) => {
              setUserId(event.target.value)
              setDraft(null)
            }}
            options={people.map((person) => ({ value: String(person.id), label: person.user_name }))}
          />
        </div>
      )}
      {error && <Alert>{error}</Alert>}
      {grid.isError && <Alert>{grid.error.message}</Alert>}
      {ready && (
        <div className="overflow-x-auto">
          <table className="min-w-full text-sm">
            <caption className="sr-only">Rights</caption>
            <thead>
              <tr>
                <th className="px-2 py-1 text-left">Menu</th>
                {FLAG_NAMES.map((name) => (
                  <th key={name} className="px-2 py-1 text-left capitalize">
                    {name}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody>
              {rows.map((row) => (
                <tr key={row.menu_id}>
                  <th className="px-2 py-1 text-left font-normal" style={{ paddingLeft: row.level * 12 }}>
                    {subject === 'user' ? (
                      <button type="button" className="underline" onClick={() => void explain(row.menu_id)}>
                        {row.menu_name}
                      </button>
                    ) : (
                      row.menu_name
                    )}
                  </th>
                  {FLAG_NAMES.map((name) => (
                    <td key={name} className="px-2 py-1">
                      <input
                        type="checkbox"
                        aria-label={`${row.menu_name} ${name}`}
                        checked={row.flags[name]}
                        disabled={grid.data?.editable === false}
                        onChange={(event) => setFlag(row.menu_id, name, event.target.checked)}
                      />
                    </td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
      {because.length > 0 && (
        <ul className="list-disc pl-5 text-sm">
          {because.map((step) => (
            <li key={step}>{step}</li>
          ))}
        </ul>
      )}
      <TextField label="Reason" value={reason} onChange={(event) => setReason(event.target.value)} />
      <div className="flex flex-wrap gap-2">
        <Button type="button" onClick={() => void save()} disabled={!ready || write.isPending}>
          Save
        </Button>
        <Button
          type="button"
          variant="secondary"
          disabled={!grid.data?.snapshot_id}
          onClick={() =>
            void extra('/api/admin/rights/undo/', {
              subject,
              role_id: Number(roleId || grid.data?.role_id || 0),
              user_id: userId ? Number(userId) : undefined,
              module,
              reason,
            })
          }
        >
          Undo
        </Button>
        {subject === 'user' && (
          <Button
            type="button"
            variant="secondary"
            onClick={() =>
              void extra('/api/admin/rights/put-back/', {
                user_id: Number(userId),
                module,
                unit,
                reason,
              })
            }
          >
            Put back to the role's rights
          </Button>
        )}
      </div>
    </div>
  )
}
