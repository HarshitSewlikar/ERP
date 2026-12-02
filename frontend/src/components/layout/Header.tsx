import { useEffect, useState } from 'react'
import { Link } from 'react-router'

import { ChangePasswordForm } from '../../features/shell/ChangePasswordForm'
import { SwitchContextForm } from '../../features/hub/SwitchContextForm'
import { useMe } from '../../features/hub/api'
import { ThemeToggle } from '../../app/theme'
import type { ModuleTile } from '../../lib/api/types'
import { useSession } from '../../lib/auth/session'
import { signOut } from '../../lib/auth/signOut'
import { Button } from '../form'

type Props = { modules: ModuleTile[]; onSignedOut: () => void }

export function Header({ modules, onSignedOut }: Props) {
  const session = useSession()
  const me = useMe()
  const [switching, setSwitching] = useState(false)
  const [modulesOpen, setModulesOpen] = useState(false)
  const [userOpen, setUserOpen] = useState(false)
  const [password, setPassword] = useState(false)
  const [sessionOpen, setSessionOpen] = useState(false)

  useEffect(() => {
    const onKey = (event: KeyboardEvent) => {
      if (event.ctrlKey && event.shiftKey && event.key.toLowerCase() === 'k') {
        event.preventDefault()
        setModulesOpen(true)
      }
    }
    window.addEventListener('keydown', onKey)
    return () => window.removeEventListener('keydown', onKey)
  }, [])

  if (!session) return null

  const unit = me.data?.company.profit_centre.profcen_desc || `Unit ${session.profcen_cd}`
  const year = me.data?.session.fy_label ?? session.financial_year

  return (
    <header className="flex flex-wrap items-center justify-between gap-3 border-b border-stone-200 bg-white px-4 py-3 dark:border-stone-800 dark:bg-stone-900">
      <div className="flex items-center gap-4">
        <Link to="/" className="text-lg font-semibold">
          {me.data?.company.name || 'Sanjeevani Mini'}
        </Link>
        <button
          type="button"
          className="rounded-md border border-stone-300 px-2 py-1 text-sm dark:border-stone-700"
          onClick={() => setModulesOpen((value) => !value)}
        >
          Modules
        </button>
      </div>
      <div className="flex items-center gap-2">
        <span
          className="rounded bg-stone-100 px-2 py-0.5 text-sm dark:bg-stone-800"
          aria-label="Session"
        >
          {unit}
        </span>
        <span className="rounded bg-stone-100 px-2 py-0.5 text-sm dark:bg-stone-800">
          FY {year}
        </span>
        <Button variant="secondary" onClick={() => setSwitching(true)}>
          Switch
        </Button>
        <ThemeToggle />
        <button
          type="button"
          className="rounded-md border border-stone-300 px-2 py-1 text-sm dark:border-stone-700"
          onClick={() => setUserOpen((value) => !value)}
        >
          {session.user_name}
        </button>
      </div>
      {modulesOpen && <ModuleList modules={modules} onClose={() => setModulesOpen(false)} />}
      {switching && (
        <section
          className="basis-full rounded-md border border-stone-200 p-4 dark:border-stone-700"
          aria-label="Switch unit or year"
        >
          <SwitchContextForm userName={session.user_name} onDone={() => setSwitching(false)} />
        </section>
      )}
      {userOpen && (
        <div className="basis-full flex gap-2">
          <Button variant="secondary" onClick={() => setPassword(true)}>
            Change password
          </Button>
          <Button variant="secondary" onClick={() => setSessionOpen(true)}>
            This session
          </Button>
          <Button
            variant="secondary"
            onClick={() => {
              void signOut().then(onSignedOut)
            }}
          >
            Sign out
          </Button>
        </div>
      )}
      {password && (
        <section className="basis-full max-w-md" aria-label="Change password">
          <ChangePasswordForm onDone={() => setPassword(false)} />
        </section>
      )}
      {sessionOpen && (
        <section className="basis-full text-sm" aria-label="This session">
          <p>
            {session.user_name} · {session.role_name || 'No role'} · {unit} · FY {year}
          </p>
          <Button variant="secondary" onClick={() => setSessionOpen(false)}>
            Close
          </Button>
        </section>
      )}
    </header>
  )
}

function ModuleList({ modules, onClose }: { modules: ModuleTile[]; onClose: () => void }) {
  return (
    <nav aria-label="Modules" className="basis-full flex flex-wrap gap-2">
      {modules.map((tile) => (
        <Link
          key={tile.module}
          to={tile.route}
          onClick={onClose}
          className="rounded-md border border-stone-300 px-3 py-1 text-sm hover:bg-stone-50 dark:border-stone-700 dark:hover:bg-stone-800"
        >
          {tile.name}
        </Link>
      ))}
    </nav>
  )
}
