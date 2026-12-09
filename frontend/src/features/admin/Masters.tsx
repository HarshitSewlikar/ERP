import { useState, useId } from 'react'

import { DataTable } from '../../components/data/DataTable'
import { PageHeader } from '../../components/layout/PageHeader'
import { Dialog } from '../../components/data/Dialog'
import { ReasonDialog } from '../../components/data/ReasonDialog'
import { Alert, Busy, Button, SelectField, Status, TextField } from '../../components/form'
import type { ApiError } from '../../lib/api/errors'
import { permit, useRights } from '../../lib/rights'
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
  const [pendingDelete, setPendingDelete] = useState<number | null>(null)
  if (roles.isError) return <Alert>{roles.error.message}</Alert>
  return (
    <div className="space-y-4">
      <PageHeader
        title="Role management"
        actions={
          permit(rights, rights.can_add) && (
            <Button type="button" disabled={!rights.ready} onClick={() => setCreating(true)}>
              Add role
            </Button>
          )
        }
      />
      {error && <Alert>{error}</Alert>}
      {!roles.data && <Busy>Loading roles...</Busy>}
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
                  {permit(rights, rights.can_edit) && (
                    <Button
                      type="button"
                      size="sm"
                      variant="secondary"
                      disabled={!rights.ready}
                      onClick={() => setEditing(row)}
                    >
                      Edit
                    </Button>
                  )}
                  {permit(rights, rights.can_delete) && row.users === 0 && (
                    <Button
                      type="button"
                      size="sm"
                      variant="destructive"
                      className="ml-2"
                      disabled={!rights.ready}
                      onClick={() => setPendingDelete(row.id)}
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
      {pendingDelete !== null && (
        <ReasonDialog
          title="Delete role"
          onClose={() => setPendingDelete(null)}
          onConfirm={(reason) => {
            write.mutate(
              {
                method: 'delete',
                path: `/api/admin/roles/${pendingDelete}/?reason=${encodeURIComponent(reason)}`,
              },
              { onError: (err) => setError(problem(err)) },
            )
            setPendingDelete(null)
          }}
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
  const formId = useId()
  return (
    <Dialog
      title={title}
      onClose={onClose}
      footer={
        <Button type="button" variant="secondary" onClick={onClose}>
          Cancel
        </Button>
      }
    >
      <form
        id={formId}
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
        <div className="mt-4 flex justify-end gap-2">
          <Button type="button" variant="secondary" onClick={onClose}>
            Cancel
          </Button>
          <Button type="submit" variant="primary">
            Save
          </Button>
        </div>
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
  const centreFormId = useId()
  if (centres.isError) return <Alert>{centres.error.message}</Alert>
  return (
    <div className="space-y-4">
      <PageHeader title="Profit centres" />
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
                permit(rights, rights.can_edit) ? (
                  <Button
                    type="button"
                    size="sm"
                    variant="secondary"
                    disabled={!rights.ready}
                    onClick={() => setEditing(row)}
                  >
                    Edit
                  </Button>
                ) : null,
            },
          ]}
        />
      )}
      {editing && (
        <Dialog
          title={`Edit unit ${editing.profcen_cd}`}
          onClose={() => setEditing(null)}
          footer={
            <Button type="button" variant="secondary" onClick={() => setEditing(null)}>
              Cancel
            </Button>
          }
        >
          <form
            id={centreFormId}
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
            <TextField label="Reason" name="reason" required hint="At least 3 characters." />
            <div className="mt-4 flex justify-end gap-2">
              <Button type="button" variant="secondary" onClick={() => setEditing(null)}>
                Cancel
              </Button>
              <Button type="submit" variant="primary">
                Save
              </Button>
            </div>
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
  const [pending, setPending] = useState<null | { title: string; run: (reason: string) => void }>(
    null,
  )
  if (years.isError) return <Alert>{years.error.message}</Alert>
  return (
    <div className="space-y-4">
      <PageHeader
        title="Financial years"
        actions={
          permit(rights, rights.can_add) && (
            <Button
              type="button"
              disabled={!rights.ready}
              onClick={() =>
                setPending({
                  title: 'Add the next year',
                  run: (reason) =>
                    write.mutate(
                      { method: 'post', path: '/api/admin/financial-years/', body: { reason } },
                      { onError: (err) => setError(problem(err)) },
                    ),
                })
              }
            >
              Add next year
            </Button>
          )
        }
      />
      {error && <Alert>{error}</Alert>}
      {!years.data && <Busy>Loading financial years...</Busy>}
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
                permit(rights, rights.can_edit) ? (
                  <Button
                    type="button"
                    size="sm"
                    variant="secondary"
                    disabled={!rights.ready}
                    onClick={() =>
                      setPending({
                        title: row.inuse_flag === 'Y' ? 'Close this year' : 'Open this year',
                        run: (reason) =>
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
                          ),
                      })
                    }
                  >
                    {row.inuse_flag === 'Y' ? 'Close' : 'Open'}
                  </Button>
                ) : null,
            },
          ]}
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

export function CompanyScreen() {
  const rights = useRights('CompanyMaster')
  const company = useAdminQuery<Company>('/api/admin/company/')
  const write = useAdminWrite()
  const [error, setError] = useState('')
  const [saved, setSaved] = useState('')
  if (company.isError) return <Alert>{company.error.message}</Alert>
  if (!company.data) return <Busy>Loading the company...</Busy>
  const row = company.data
  return (
    <div className="space-y-6">
      <PageHeader title="Company" />
      {error && <Alert>{error}</Alert>}
      {saved && <Status>{saved}</Status>}
      <form
        className="grid gap-3 sm:grid-cols-2"
        onSubmit={(event) => {
          event.preventDefault()
          write.mutate(
            {
              method: 'patch',
              path: '/api/admin/company/',
              body: Object.fromEntries(new FormData(event.currentTarget)),
            },
            {
              onSuccess: () => setSaved('Saved.'),
              onError: (err) => setError(problem(err)),
            },
          )
        }}
      >
        <div className="sm:col-span-2">
          <TextField
            label="Name"
            name="company"
            defaultValue={row.company}
            disabled={!rights.ready || !rights.can_edit}
          />
        </div>
        <TextField
          label="Address"
          name="add1"
          defaultValue={row.add1}
          disabled={!rights.ready || !rights.can_edit}
        />
        <TextField
          label="Address line 2"
          name="add2"
          defaultValue={row.add2}
          disabled={!rights.ready || !rights.can_edit}
        />
        <TextField
          label="City"
          name="city"
          defaultValue={row.city}
          disabled={!rights.ready || !rights.can_edit}
        />
        <TextField
          label="State"
          name="state"
          defaultValue={row.state}
          disabled={!rights.ready || !rights.can_edit}
        />
        <TextField
          label="PIN"
          name="pin"
          defaultValue={row.pin}
          disabled={!rights.ready || !rights.can_edit}
        />
        <TextField
          label="Phone"
          name="phone"
          defaultValue={row.phone}
          disabled={!rights.ready || !rights.can_edit}
        />
        <TextField
          label="Email"
          name="email"
          defaultValue={row.email}
          disabled={!rights.ready || !rights.can_edit}
        />
        <TextField
          label="PAN"
          name="pan_no"
          defaultValue={row.pan_no}
          disabled={!rights.ready || !rights.can_edit}
        />
        {permit(rights, rights.can_edit) && (
          <div className="sm:col-span-2">
            <TextField
              label="Reason"
              name="reason"
              required
              minLength={3}
              hint="At least 3 characters."
            />
          </div>
        )}
        {permit(rights, rights.can_edit) && (
          <div className="flex justify-end sm:col-span-2">
            <Button type="submit" disabled={!rights.ready}>
              Save
            </Button>
          </div>
        )}
      </form>
      <section>
        <h2 className="mb-2 font-medium">Behaviour switches</h2>
        <p className="mb-2 text-sm text-muted-foreground">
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
  const [pendingDelete, setPendingDelete] = useState<number | null>(null)
  const menuAddFormId = useId()
  const menuEditFormId = useId()
  return (
    <div className="space-y-4">
      <PageHeader
        title="Menu management"
        actions={
          <>
            <SelectField
              label="Module"
              value={module}
              onChange={(event) => setChosen(event.target.value)}
              options={(modules.data ?? []).map((tile) => ({
                value: tile.module,
                label: tile.name,
              }))}
            />
            {permit(rights, rights.can_add) && (
              <Button type="button" disabled={!rights.ready} onClick={() => setAdding(true)}>
                Add menu
              </Button>
            )}
          </>
        }
      />
      {menus.isError && <Alert>{menus.error.message}</Alert>}
      {error && <Alert>{error}</Alert>}
      {!menus.data && !menus.isError && <Busy>Loading menus...</Busy>}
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
                  {permit(rights, rights.can_edit) && (
                    <Button
                      type="button"
                      size="sm"
                      variant="secondary"
                      disabled={!rights.ready}
                      onClick={() => setEditing(row)}
                    >
                      Edit
                    </Button>
                  )}
                  {permit(rights, rights.can_delete) && (
                    <Button
                      type="button"
                      size="sm"
                      variant="destructive"
                      className="ml-2"
                      disabled={!rights.ready}
                      onClick={() => setPendingDelete(row.menu_id)}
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
        <Dialog
          title="Add menu"
          onClose={() => setAdding(false)}
          footer={
            <Button type="button" variant="secondary" onClick={() => setAdding(false)}>
              Cancel
            </Button>
          }
        >
          <form
            id={menuAddFormId}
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
            <SelectField
              label="Parent menu"
              name="parent_id"
              required
              options={(menus.data ?? []).map((item) => ({
                value: String(item.menu_id),
                label: item.menu_name,
              }))}
            />
            <TextField label="Name" name="menu_name" required />
            <TextField label="Route" name="route_path" />
            <TextField label="Order" name="sr_no" defaultValue="0" />
            <TextField label="Reason" name="reason" required hint="At least 3 characters." />
            <div className="mt-4 flex justify-end gap-2">
              <Button type="button" variant="secondary" onClick={() => setAdding(false)}>
                Cancel
              </Button>
              <Button type="submit" variant="primary">
                Add
              </Button>
            </div>
          </form>
        </Dialog>
      )}
      {editing && (
        <Dialog
          title={`Edit ${editing.menu_name}`}
          onClose={() => setEditing(null)}
          footer={
            <Button type="button" variant="secondary" onClick={() => setEditing(null)}>
              Cancel
            </Button>
          }
        >
          <form
            id={menuEditFormId}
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
            <TextField label="Reason" name="reason" required hint="At least 3 characters." />
            <div className="mt-4 flex justify-end gap-2">
              <Button type="button" variant="secondary" onClick={() => setEditing(null)}>
                Cancel
              </Button>
              <Button type="submit" variant="primary">
                Save
              </Button>
            </div>
          </form>
        </Dialog>
      )}
      {pendingDelete !== null && (
        <ReasonDialog
          title="Delete menu"
          onClose={() => setPendingDelete(null)}
          onConfirm={(reason) => {
            write.mutate(
              {
                method: 'delete',
                path: `/api/admin/menus/${pendingDelete}/?reason=${encodeURIComponent(reason)}`,
              },
              { onError: (err) => setError(problem(err)) },
            )
            setPendingDelete(null)
          }}
        />
      )}
    </div>
  )
}
