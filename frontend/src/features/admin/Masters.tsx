import { useState } from 'react'

import { DataTable } from '../../components/data/DataTable'
import { Dialog } from '../../components/data/Dialog'
import { Alert, Button, SelectField, TextField } from '../../components/form'
import type { ApiError } from '../../lib/api/errors'
import { useRights } from '../../lib/rights'
import { useMyModules } from '../hub/api'
import { useAdminQuery, useAdminWrite } from './api'

type Role = {
  id: number
  role_name: string
  role_desc: string
  is_superuser_role: boolean
  users: number
}
type Centre = {
  profcen_cd: string
  desc: string
  add1: string
  city: string
  state: string
  pin: string
  gst_no: string
  inuse_flag: string
}
type Year = { from_date: string; to_date: string; inuse_flag: string }
type Company = {
  company: string
  add1: string
  add2: string
  city: string
  state: string
  pin: string
  phone: string
  email: string
  pan_no: string
  switches: { key: string; value: string; explanation: string; profcen_cd: string }[]
}
type MenuRow = {
  menu_id: number
  menu_name: string
  menu_level: number
  parent_id: string
  sr_no: number
  is_hide: string
  route_path: string
}

function problem(error: ApiError | null): string {
  return error?.message ?? ''
}

export function RolesScreen() {
  const rights = useRights('RoleManagement')
  const roles = useAdminQuery<Role[]>('/api/admin/roles/')
  const write = useAdminWrite()
  const [editing, setEditing] = useState<Role | null>(null)
  const [creating, setCreating] = useState(false)
  const [error, setError] = useState('')
  if (roles.isError) return <Alert>{roles.error.message}</Alert>
  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <h1 className="text-xl font-semibold">Role management</h1>
        {rights.can_add && (
          <Button type="button" onClick={() => setCreating(true)}>
            Add role
          </Button>
        )}
      </div>
      {error && <Alert>{error}</Alert>}
      {!roles.data && <p className="text-sm text-stone-500">Loading...</p>}
      {roles.data && (
        <DataTable
          caption="Roles"
          rowKey={(row) => row.id}
          rows={roles.data}
          columns={[
            { header: 'Name', cell: (row) => row.role_name },
            { header: 'Description', cell: (row) => row.role_desc || '—' },
            { header: 'Users', cell: (row) => row.users },
            {
              header: 'Actions',
              cell: (row) => (
                <span className="flex gap-2">
                  {rights.can_edit && (
                    <Button type="button" variant="secondary" onClick={() => setEditing(row)}>
                      Edit
                    </Button>
                  )}
                  {rights.can_delete && row.users === 0 && (
                    <Button
                      type="button"
                      variant="secondary"
                      onClick={() => {
                        const reason = window.prompt('Reason for deleting this role') ?? ''
                        write.mutate(
                          {
                            method: 'delete',
                            path: `/api/admin/roles/${row.id}/?reason=${encodeURIComponent(reason)}`,
                          },
                          { onError: (err) => setError(problem(err)) },
                        )
                      }}
                    >
                      Delete
                    </Button>
                  )}
                </span>
              ),
            },
          ]}
        />
      )}
      {creating && (
        <RoleDialog
          title="Add role"
          onClose={() => setCreating(false)}
          onSubmit={(body) =>
            write.mutate(
              { method: 'post', path: '/api/admin/roles/', body },
              { onSuccess: () => setCreating(false), onError: (err) => setError(problem(err)) },
            )
          }
        />
      )}
      {editing && (
        <RoleDialog
          title={`Edit ${editing.role_name}`}
          initial={editing}
          onClose={() => setEditing(null)}
          onSubmit={(body) =>
            write.mutate(
              { method: 'patch', path: `/api/admin/roles/${editing.id}/`, body },
              { onSuccess: () => setEditing(null), onError: (err) => setError(problem(err)) },
            )
          }
        />
      )}
    </div>
  )
}

function RoleDialog({
  title,
  initial,
  onClose,
  onSubmit,
}: {
  title: string
  initial?: Role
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
            role_name: data.get('role_name'),
            role_desc: data.get('role_desc'),
            is_superuser_role: data.get('is_superuser_role') === 'on',
            reason: data.get('reason'),
          })
        }}
      >
        <TextField label="Name" name="role_name" defaultValue={initial?.role_name} required />
        <TextField label="Description" name="role_desc" defaultValue={initial?.role_desc} />
        <label className="flex items-center gap-2 text-sm">
          <input
            type="checkbox"
            name="is_superuser_role"
            defaultChecked={initial?.is_superuser_role}
          />
          Superuser role
        </label>
        <TextField label="Reason" name="reason" required hint="At least 3 characters." />
        <Button type="submit">Save</Button>
      </form>
    </Dialog>
  )
}

export function CentresScreen() {
  const rights = useRights('ProfitCentreMaster')
  const centres = useAdminQuery<Centre[]>('/api/admin/profit-centres/')
  const write = useAdminWrite()
  const [editing, setEditing] = useState<Centre | null>(null)
  const [error, setError] = useState('')
  if (centres.isError) return <Alert>{centres.error.message}</Alert>
  return (
    <div className="space-y-4">
      <h1 className="text-xl font-semibold">Profit centres</h1>
      {error && <Alert>{error}</Alert>}
      {centres.data && (
        <DataTable
          caption="Profit centres"
          rowKey={(row) => row.profcen_cd}
          rows={centres.data}
          columns={[
            { header: 'Code', cell: (row) => row.profcen_cd },
            { header: 'Description', cell: (row) => row.desc },
            { header: 'GSTIN', cell: (row) => row.gst_no || '—' },
            { header: 'In use', cell: (row) => row.inuse_flag },
            {
              header: 'Actions',
              cell: (row) =>
                rights.can_edit ? (
                  <Button type="button" variant="secondary" onClick={() => setEditing(row)}>
                    Edit
                  </Button>
                ) : null,
            },
          ]}
        />
      )}
      {editing && (
        <Dialog title={`Edit unit ${editing.profcen_cd}`} onClose={() => setEditing(null)}>
          <form
            className="space-y-3"
            onSubmit={(event) => {
              event.preventDefault()
              const data = new FormData(event.currentTarget)
              write.mutate(
                {
                  method: 'patch',
                  path: `/api/admin/profit-centres/${editing.profcen_cd}/`,
                  body: Object.fromEntries(data.entries()),
                },
                { onSuccess: () => setEditing(null), onError: (err) => setError(problem(err)) },
              )
            }}
          >
            <TextField label="Code" value={editing.profcen_cd} readOnly />
            <TextField label="Description" name="desc" defaultValue={editing.desc} />
            <TextField label="Address" name="add1" defaultValue={editing.add1} />
            <TextField label="City" name="city" defaultValue={editing.city} />
            <TextField label="State" name="state" defaultValue={editing.state} />
            <TextField label="PIN" name="pin" defaultValue={editing.pin} />
            <TextField label="GSTIN" name="gst_no" defaultValue={editing.gst_no} />
            <SelectField
              label="In use"
              name="inuse_flag"
              defaultValue={editing.inuse_flag}
              options={[
                { value: 'Y', label: 'Yes' },
                { value: 'N', label: 'No' },
              ]}
            />
            <TextField label="Reason" name="reason" required />
            <Button type="submit">Save</Button>
          </form>
        </Dialog>
      )}
    </div>
  )
}

export function YearsScreen() {
  const rights = useRights('FinancialYearMaster')
  const years = useAdminQuery<Year[]>('/api/admin/financial-years/')
  const write = useAdminWrite()
  const [error, setError] = useState('')
  if (years.isError) return <Alert>{years.error.message}</Alert>
  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <h1 className="text-xl font-semibold">Financial years</h1>
        {rights.can_add && (
          <Button
            type="button"
            onClick={() => {
              const reason = window.prompt('Reason for adding the next year') ?? ''
              write.mutate(
                { method: 'post', path: '/api/admin/financial-years/', body: { reason } },
                { onError: (err) => setError(problem(err)) },
              )
            }}
          >
            Add next year
          </Button>
        )}
      </div>
      {error && <Alert>{error}</Alert>}
      {years.data && (
        <DataTable
          caption="Financial years"
          rowKey={(row) => row.from_date}
          rows={years.data}
          columns={[
            { header: 'From', cell: (row) => row.from_date },
            { header: 'To', cell: (row) => row.to_date },
            { header: 'In use', cell: (row) => row.inuse_flag },
            {
              header: 'Actions',
              cell: (row) =>
                rights.can_edit ? (
                  <Button
                    type="button"
                    variant="secondary"
                    onClick={() => {
                      const reason = window.prompt('Reason') ?? ''
                      write.mutate(
                        {
                          method: 'patch',
                          path: '/api/admin/financial-years/',
                          body: {
                            from_date: row.from_date,
                            inuse_flag: row.inuse_flag === 'Y' ? 'N' : 'Y',
                            reason,
                          },
                        },
                        { onError: (err) => setError(problem(err)) },
                      )
                    }}
                  >
                    {row.inuse_flag === 'Y' ? 'Close' : 'Open'}
                  </Button>
                ) : null,
            },
          ]}
        />
      )}
    </div>
  )
}

export function CompanyScreen() {
  const rights = useRights('CompanyMaster')
  const company = useAdminQuery<Company>('/api/admin/company/')
  const write = useAdminWrite()
  const [error, setError] = useState('')
  if (company.isError) return <Alert>{company.error.message}</Alert>
  if (!company.data) return <p className="text-sm text-stone-500">Loading...</p>
  const row = company.data
  return (
    <div className="space-y-6">
      <h1 className="text-xl font-semibold">Company</h1>
      {error && <Alert>{error}</Alert>}
      <form
        className="grid max-w-xl gap-3"
        onSubmit={(event) => {
          event.preventDefault()
          write.mutate(
            {
              method: 'patch',
              path: '/api/admin/company/',
              body: Object.fromEntries(new FormData(event.currentTarget)),
            },
            { onError: (err) => setError(problem(err)) },
          )
        }}
      >
        <TextField
          label="Name"
          name="company"
          defaultValue={row.company}
          disabled={!rights.can_edit}
        />
        <TextField
          label="Address"
          name="add1"
          defaultValue={row.add1}
          disabled={!rights.can_edit}
        />
        <TextField
          label="Address line 2"
          name="add2"
          defaultValue={row.add2}
          disabled={!rights.can_edit}
        />
        <TextField label="City" name="city" defaultValue={row.city} disabled={!rights.can_edit} />
        <TextField
          label="State"
          name="state"
          defaultValue={row.state}
          disabled={!rights.can_edit}
        />
        <TextField label="PIN" name="pin" defaultValue={row.pin} disabled={!rights.can_edit} />
        <TextField
          label="Phone"
          name="phone"
          defaultValue={row.phone}
          disabled={!rights.can_edit}
        />
        <TextField
          label="Email"
          name="email"
          defaultValue={row.email}
          disabled={!rights.can_edit}
        />
        <TextField
          label="PAN"
          name="pan_no"
          defaultValue={row.pan_no}
          disabled={!rights.can_edit}
        />
        {rights.can_edit && <TextField label="Reason" name="reason" required />}
        {rights.can_edit && <Button type="submit">Save</Button>}
      </form>
      <section>
        <h2 className="mb-2 font-medium">Behaviour switches</h2>
        <p className="mb-2 text-sm text-stone-500">
          Read only. These are changed with the data, not on this form.
        </p>
        <DataTable
          caption="Behaviour switches"
          rowKey={(item) => `${item.key}-${item.profcen_cd}`}
          rows={row.switches}
          columns={[
            { header: 'Switch', cell: (item) => item.key },
            { header: 'Value', cell: (item) => item.value },
            { header: 'Unit', cell: (item) => item.profcen_cd || 'All' },
            { header: 'Meaning', cell: (item) => item.explanation },
          ]}
        />
      </section>
    </div>
  )
}

export function MenusScreen() {
  const rights = useRights('MenuManagement')
  const modules = useMyModules()
  const [chosen, setChosen] = useState('')
  const module = chosen || modules.data?.[0]?.module || ''
  const menus = useAdminQuery<MenuRow[]>(`/api/admin/menus/?module=${module}`)
  const write = useAdminWrite()
  const [adding, setAdding] = useState(false)
  const [editing, setEditing] = useState<MenuRow | null>(null)
  const [error, setError] = useState('')
  return (
    <div className="space-y-4">
      <div className="flex flex-wrap items-end justify-between gap-3">
        <h1 className="text-xl font-semibold">Menu management</h1>
        <SelectField
          label="Module"
          value={module}
          onChange={(event) => setChosen(event.target.value)}
          options={(modules.data ?? []).map((tile) => ({ value: tile.module, label: tile.name }))}
        />
        {rights.can_add && (
          <Button type="button" onClick={() => setAdding(true)}>
            Add menu
          </Button>
        )}
      </div>
      {menus.isError && <Alert>{menus.error.message}</Alert>}
      {error && <Alert>{error}</Alert>}
      {menus.data && (
        <DataTable
          caption="Menus"
          rowKey={(row) => row.menu_id}
          rows={menus.data}
          columns={[
            { header: 'Id', cell: (row) => row.menu_id },
            { header: 'Name', cell: (row) => row.menu_name },
            { header: 'Level', cell: (row) => row.menu_level },
            { header: 'Parent', cell: (row) => row.parent_id || '—' },
            { header: 'Order', cell: (row) => row.sr_no },
            { header: 'Hidden', cell: (row) => row.is_hide },
            {
              header: 'Actions',
              cell: (row) => (
                <span className="flex gap-2">
                  {rights.can_edit && (
                    <Button type="button" variant="secondary" onClick={() => setEditing(row)}>
                      Edit
                    </Button>
                  )}
                  {rights.can_delete && (
                    <Button
                      type="button"
                      variant="secondary"
                      onClick={() => {
                        const reason = window.prompt('Reason for deleting this menu') ?? ''
                        write.mutate(
                          {
                            method: 'delete',
                            path: `/api/admin/menus/${row.menu_id}/?reason=${encodeURIComponent(reason)}`,
                          },
                          { onError: (err) => setError(problem(err)) },
                        )
                      }}
                    >
                      Delete
                    </Button>
                  )}
                </span>
              ),
            },
          ]}
        />
      )}
      {adding && (
        <Dialog title="Add menu" onClose={() => setAdding(false)}>
          <form
            className="space-y-3"
            onSubmit={(event) => {
              event.preventDefault()
              write.mutate(
                {
                  method: 'post',
                  path: '/api/admin/menus/',
                  body: Object.fromEntries(new FormData(event.currentTarget)),
                },
                { onSuccess: () => setAdding(false), onError: (err) => setError(problem(err)) },
              )
            }}
          >
            <TextField label="Parent menu id" name="parent_id" required />
            <TextField label="Name" name="menu_name" required />
            <TextField label="Route" name="route_path" />
            <TextField label="Order" name="sr_no" defaultValue="0" />
            <TextField label="Reason" name="reason" required />
            <Button type="submit">Add</Button>
          </form>
        </Dialog>
      )}
      {editing && (
        <Dialog title={`Edit ${editing.menu_name}`} onClose={() => setEditing(null)}>
          <form
            className="space-y-3"
            onSubmit={(event) => {
              event.preventDefault()
              write.mutate(
                {
                  method: 'patch',
                  path: `/api/admin/menus/${editing.menu_id}/`,
                  body: Object.fromEntries(new FormData(event.currentTarget)),
                },
                { onSuccess: () => setEditing(null), onError: (err) => setError(problem(err)) },
              )
            }}
          >
            <TextField label="Name" name="menu_name" defaultValue={editing.menu_name} required />
            <TextField
              label="Order among siblings"
              name="sr_no"
              defaultValue={String(editing.sr_no)}
            />
            <SelectField
              label="Hidden"
              name="is_hide"
              defaultValue={editing.is_hide || 'N'}
              options={[
                { value: 'N', label: 'Shown' },
                { value: 'Y', label: 'Hidden' },
              ]}
            />
            <TextField label="Route" name="route_path" defaultValue={editing.route_path} />
            <TextField label="Reason" name="reason" required />
            <Button type="submit">Save</Button>
          </form>
        </Dialog>
      )}
    </div>
  )
}
