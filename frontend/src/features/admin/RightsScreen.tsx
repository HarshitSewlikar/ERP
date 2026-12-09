import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'

import { FilterBar } from '../../components/data/FilterBar'
import { PageHeader } from '../../components/layout/PageHeader'
import { Alert, Busy, Button, SelectField, Status, TextField } from '../../components/form'
import { useMedia } from '../../lib/useMedia'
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
  const [saved, setSaved] = useState('')
  const [menuQuery, setMenuQuery] = useState('')
  const wide = useMedia('(min-width: 768px)')
  const chosenRole = roleId || (roles.data?.[0] ? String(roles.data[0].id) : '')
  const chosenModule = module || modules.data?.[0]?.module || ''
  const ready = Boolean((subject === 'user' ? userId : chosenRole) && chosenModule && unit)
  const path = ready
    ? `/api/admin/rights/grid/?subject=${subject}&role_id=${chosenRole}&user_id=${userId}&module=${chosenModule}&unit=${encodeURIComponent(unit)}`
    : ''
  const grid = useQuery({
    queryKey: [...sessionKey(session), 'admin', path],
    queryFn: () => getJson<Grid>(path),
    enabled: ready,
  })
  const rows = draft ?? grid.data?.menus ?? []
  const shown = rows.filter((row) =>
    row.menu_name.toLowerCase().includes(menuQuery.trim().toLowerCase()),
  )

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
    setSaved('')
    try {
      await write.mutateAsync({
        method: 'post',
        path: '/api/admin/rights/grid/',
        body: {
          subject,
          role_id: Number(chosenRole || grid.data?.role_id || 0),
          user_id: userId ? Number(userId) : undefined,
          module: chosenModule,
          unit,
          menus: rows,
          reason,
        },
      })
      setDraft(null)
      setSaved('Saved.')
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

  async function explain(menuId: number, menuName: string) {
    if (!userId) return
    if (unit === 'all') {
      setBecause([`Choose one unit to explain ${menuName}.`])
      return
    }
    const body = await (
      await api.get<Envelope<{ because: string[] }>>(
        `/api/admin/rights/explain/?user_id=${userId}&menu_id=${menuId}&unit=${encodeURIComponent(unit)}`,
      )
    ).data.data
    setBecause([`${menuName}:`, ...body.because])
  }

  return (
    <div className="space-y-4">
      <PageHeader
        title="Rights management"
        actions={
          <>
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
                  role_id: Number(chosenRole || grid.data?.role_id || 0),
                  user_id: userId ? Number(userId) : undefined,
                  module: chosenModule,
                  reason,
                })
              }
            >
              Undo
            </Button>
          </>
        }
      />
      <FilterBar>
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
          value={chosenRole}
          onChange={(event) => {
            setRoleId(event.target.value)
            setDraft(null)
          }}
          options={(roles.data ?? []).map((role) => ({
            value: String(role.id),
            label: role.role_name,
          }))}
        />
        <SelectField
          label="Module"
          value={chosenModule}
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
        {ready && (
          <TextField
            label="Find a menu"
            value={menuQuery}
            onChange={(event) => setMenuQuery(event.target.value)}
          />
        )}
      </FilterBar>
      {subject === 'user' && (
        <div className="flex flex-wrap items-end gap-3">
          <TextField
            label="Find a user"
            value={userQuery}
            onChange={(event) => setUserQuery(event.target.value)}
          />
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
            options={people.map((person) => ({
              value: String(person.id),
              label: person.user_name,
            }))}
          />
        </div>
      )}
      {grid.isLoading && <Busy>Loading the rights...</Busy>}
      {error && <Alert>{error}</Alert>}
      {saved && <Status>{saved}</Status>}
      {grid.isError && <Alert>{grid.error.message}</Alert>}
      {ready && !wide && (
        <div className="space-y-2">
          {shown.map((row) => (
            <article key={row.menu_id} className="rounded-sm border border-border p-3">
              <div className="flex items-center justify-between gap-2">
                <h2 className="font-medium">{row.menu_name}</h2>
                <label className="flex items-center gap-2 text-sm">
                  <input
                    type="checkbox"
                    className="h-4 w-4"
                    checked={row.flags.view}
                    disabled={grid.data?.editable === false}
                    onChange={(event) => setFlag(row.menu_id, 'view', event.target.checked)}
                  />
                  View
                </label>
              </div>
              <details className="mt-2 text-sm">
                <summary>Other rights</summary>
                <div className="mt-2 grid grid-cols-2 gap-2">
                  {FLAG_NAMES.filter((name) => name !== 'view').map((name) => (
                    <label key={name} className="flex items-center gap-2 capitalize">
                      <input
                        type="checkbox"
                        className="h-4 w-4"
                        checked={row.flags[name]}
                        disabled={grid.data?.editable === false}
                        onChange={(event) => setFlag(row.menu_id, name, event.target.checked)}
                      />
                      {name}
                    </label>
                  ))}
                </div>
              </details>
              {subject === 'user' && (
                <button
                  type="button"
                  className="mt-2 text-sm underline disabled:text-muted-foreground"
                  disabled={unit === 'all'}
                  onClick={() => void explain(row.menu_id, row.menu_name)}
                >
                  Explain {row.menu_name}
                </button>
              )}
            </article>
          ))}
        </div>
      )}
      {ready && wide && (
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
              {shown.map((row) => (
                <tr key={row.menu_id}>
                  <th
                    className={`sticky left-0 z-10 border-r border-border bg-surface px-2 py-1 text-left font-normal text-muted-foreground pl-${Math.min(row.level, 3) * 3}`}
                  >
                    {subject === 'user' ? (
                      <button
                        type="button"
                        className="underline disabled:text-muted-foreground"
                        disabled={unit === 'all'}
                        onClick={() => void explain(row.menu_id, row.menu_name)}
                      >
                        {row.menu_name}
                      </button>
                    ) : (
                      row.menu_name
                    )}
                  </th>
                  {FLAG_NAMES.map((name) => (
                    <td key={name} className="px-2 py-1">
                      <input
                        className="h-4 w-4"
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
      <TextField
        label="Reason"
        hint="At least 3 characters."
        value={reason}
        onChange={(event) => setReason(event.target.value)}
      />
      <div className="flex flex-wrap gap-2">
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
