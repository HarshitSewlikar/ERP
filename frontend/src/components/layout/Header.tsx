import { useEffect, useRef, useState } from 'react'
import { Link, useLocation } from 'react-router'

import { ChangePasswordForm } from '../../features/shell/ChangePasswordForm'
import { SwitchContextForm } from '../../features/hub/SwitchContextForm'
import { useMe } from '../../features/hub/api'
import { ThemeToggle } from '../../app/theme'
import type { ModuleTile } from '../../lib/api/types'
import { useSession } from '../../lib/auth/session'
import { signOut } from '../../lib/auth/signOut'
import { Button } from '../form'
import { ModuleIcon } from '../icons'

type Props = { modules: ModuleTile[]; onSignedOut: () => void }

type Panel = 'modules' | 'user' | 'switch' | 'password' | 'session' | null

export function Header({ modules, onSignedOut }: Props) {
  const session = useSession()
  const me = useMe()
  const location = useLocation()
  const header = useRef<HTMLElement>(null)
  const [panel, setPanel] = useState<Panel>(null)

  useEffect(() => {
    const onKey = (event: KeyboardEvent) => {
      if (event.key === 'Escape') setPanel(null)
      if (event.ctrlKey && event.shiftKey && event.key.toLowerCase() === 'k') {
        event.preventDefault()
        setPanel('modules')
      }
    }
    const onPointer = (event: MouseEvent) => {
      if (!header.current?.contains(event.target as Node)) setPanel(null)
    }
    window.addEventListener('keydown', onKey)
    window.addEventListener('mousedown', onPointer)
    return () => {
      window.removeEventListener('keydown', onKey)
      window.removeEventListener('mousedown', onPointer)
    }
  }, [])

  if (!session) return null

  const unit = me.data?.company?.profit_centre?.profcen_desc || `Unit ${session.profcen_cd}`
  const year = me.data?.session?.fy_label ?? session.financial_year
  const brand = me.data?.company.name || 'Sanjeevani Mini'
  const monogram = brand
    .split(/\s+/)
    .map((part) => part[0])
    .join('')
    .slice(0, 2)
    .toUpperCase()
  const userMark = session.user_name.slice(0, 2).toUpperCase()

  return (
    <header ref={header} className="sticky top-0 z-20 border-b border-border bg-surface">
      <div className="relative flex min-h-14 flex-wrap items-center justify-between gap-3 px-4 py-2">
        <div className="flex items-center gap-3">
          <Link to="/?stay=1" className="flex items-center gap-2.5" aria-label={`${brand} home`}>
            <span className="flex h-8 w-8 items-center justify-center rounded-sm bg-primary font-mono text-[11px] font-semibold text-primary-foreground">
              {monogram}
            </span>
            <span className="max-w-48 truncate text-sm font-semibold tracking-tight text-foreground">
              {brand}
            </span>
          </Link>
          <span className="hidden h-5 w-px bg-border sm:block" aria-hidden="true" />
          <button
            type="button"
            className="inline-flex h-9 items-center gap-2 rounded-sm border border-border bg-background px-3 text-sm font-medium text-foreground transition-colors hover:border-primary/30 hover:bg-primary/5 focus:outline-none focus-visible:ring-2 focus-visible:ring-primary/30"
            aria-expanded={panel === 'modules'}
            aria-controls="module-switcher"
            onClick={() => setPanel((value) => (value === 'modules' ? null : 'modules'))}
          >
            Modules
            <span className="hidden font-mono text-[10px] text-muted-foreground sm:inline">
              Ctrl ⇧ K
            </span>
          </button>
        </div>
        <div className="flex items-center gap-2">
          <div
            className="hidden items-center gap-2 text-xs text-muted-foreground md:flex"
            role="group"
            aria-label="Session"
          >
            <span className="font-medium text-foreground">{unit}</span>
            <span aria-hidden="true">·</span>
            <span className="font-mono">FY {year}</span>
          </div>
          <ThemeToggle />
          <button
            type="button"
            className="inline-flex h-9 items-center gap-2 rounded-sm border border-border bg-surface px-1.5 pr-2 text-sm font-medium text-foreground transition-colors hover:bg-background focus:outline-none focus-visible:ring-2 focus-visible:ring-primary/30"
            aria-expanded={panel === 'user'}
            aria-haspopup="menu"
            aria-controls="user-menu"
            onClick={() => setPanel((value) => (value === 'user' ? null : 'user'))}
          >
            <span className="flex h-6 w-6 items-center justify-center rounded-sm bg-primary/10 font-mono text-[10px] font-semibold text-primary">
              {userMark}
            </span>
            <span className="hidden sm:inline">{session.user_name}</span>
          </button>
        </div>
        {panel === 'modules' && (
          <div className="absolute left-4 top-full z-30 mt-1.5 max-h-80 w-80 overflow-auto rounded-md border border-border bg-surface p-2 shadow-overlay">
            <p className="px-2 pb-2 pt-1 text-overline text-muted-foreground">Switch module</p>
            <ModuleList
              modules={modules}
              current={location.pathname}
              onClose={() => setPanel(null)}
            />
          </div>
        )}
        {panel === 'switch' && (
          <section
            className="absolute right-4 top-full z-30 mt-1.5 w-80 rounded-md border border-border bg-surface p-4 shadow-overlay"
            aria-label="Switch unit or year"
          >
            <SwitchContextForm userName={session.user_name} onDone={() => setPanel(null)} />
          </section>
        )}
        {panel === 'user' && (
          <div
            id="user-menu"
            className="absolute right-4 top-full z-30 mt-1.5 flex w-64 flex-col gap-1 rounded-md border border-border bg-surface p-2 shadow-overlay"
            role="menu"
          >
            <div className="mb-1 border-b border-border px-2 pb-2">
              <p className="text-sm font-medium text-foreground">{session.user_name}</p>
              <p className="text-xs text-muted-foreground">{session.role_name || 'No role'}</p>
              <p className="mt-1 text-xs text-muted-foreground sm:hidden">
                {unit} · FY {year}
              </p>
            </div>
            <Button
              className="w-full justify-start sm:hidden"
              variant="ghost"
              size="sm"
              role="menuitem"
              onClick={() => setPanel('switch')}
            >
              Switch
            </Button>
            <Button
              className="w-full justify-start"
              variant="ghost"
              size="sm"
              role="menuitem"
              onClick={() => setPanel('password')}
            >
              Change password
            </Button>
            <Button
              className="w-full justify-start"
              variant="ghost"
              size="sm"
              role="menuitem"
              onClick={() => setPanel('session')}
            >
              This session
            </Button>
            <Button
              className="w-full justify-start"
              variant="ghost"
              size="sm"
              role="menuitem"
              onClick={() => {
                void signOut().then(onSignedOut)
              }}
            >
              Sign out
            </Button>
          </div>
        )}
        {panel === 'password' && (
          <section
            className="absolute right-4 top-full z-30 mt-1.5 w-80 rounded-md border border-border bg-surface p-4 shadow-overlay"
            aria-label="Change password"
          >
            <ChangePasswordForm onDone={() => setPanel(null)} />
          </section>
        )}
        {panel === 'session' && (
          <section
            className="absolute right-4 top-full z-30 mt-1.5 w-80 rounded-md border border-border bg-surface p-4 text-sm shadow-overlay"
            aria-label="This session"
          >
            <p className="text-foreground">
              {session.user_name} · {session.role_name || 'No role'} · {unit} · FY {year}
            </p>
            <Button variant="secondary" size="sm" onClick={() => setPanel(null)}>
              Close
            </Button>
          </section>
        )}
      </div>
    </header>
  )
}

function ModuleList({
  modules,
  current,
  onClose,
}: {
  modules: ModuleTile[]
  current: string
  onClose: () => void
}) {
  return (
    <nav id="module-switcher" aria-label="Modules" className="flex flex-col gap-1">
      {modules.map((tile) => {
        const here = current === tile.route || current.startsWith(`${tile.route}/`)
        return (
          <Link
            key={tile.module}
            to={tile.route}
            onClick={onClose}
            aria-current={here ? 'page' : undefined}
            className={`flex items-center gap-2.5 rounded-sm border px-2.5 py-2 text-sm ${
              here
                ? 'border-primary/30 bg-primary/10 text-primary'
                : 'border-transparent text-foreground hover:bg-background'
            }`}
          >
            <span
              className={`flex h-7 w-7 items-center justify-center rounded-sm ${here ? 'bg-primary text-primary-foreground' : 'bg-background text-muted-foreground'}`}
            >
              <ModuleIcon module={tile.module} className="h-4 w-4" />
            </span>
            <span className="truncate">{tile.name}</span>
          </Link>
        )
      })}
    </nav>
  )
}
