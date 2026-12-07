import { useState } from 'react'
import { useNavigate } from 'react-router'

import { ThemeToggle } from '../../app/theme'
import { Alert, Button } from '../../components/form'
import { useSession } from '../../lib/auth/session'
import { signOut } from '../../lib/auth/signOut'
import { useMe } from './api'
import { SwitchContextForm } from './SwitchContextForm'

const card =
  'rounded-md border border-border bg-surface p-6 shadow-sm'

/** Stands in for the hub until the menu endpoints exist (Milestone 3). */
export function SignedInPage() {
  const session = useSession()
  const me = useMe()
  const navigate = useNavigate()
  const [switching, setSwitching] = useState(false)
  const [signingOut, setSigningOut] = useState(false)
  if (!session) return null

  const unitName = me.data?.company.profit_centre.profcen_desc || `Unit ${session.profcen_cd}`
  const facts = [
    ['User', session.user_name],
    ['Role', session.role_name || 'No role assigned'],
    ['Profit centre', `${session.profcen_cd} · ${unitName}`],
    [
      'Financial year',
      me.data ? `${me.data.session.fy_label} (${session.financial_year})` : session.financial_year,
    ],
  ]

  return (
    <main className="mx-auto max-w-2xl space-y-6 px-4 py-10">
      <header className="flex items-center justify-between gap-4">
        <div>
          <h1 className="text-h1 text-foreground">{me.data?.company.name || 'Sanjeevani Mini'}</h1>
          <p className="text-sm text-muted-foreground" aria-label="Session">
            <span className="mr-2 rounded-sm border border-border bg-surface px-2 py-0.5 text-xs font-medium text-foreground">
              {unitName}
            </span>
            <span className="rounded-sm border border-border bg-surface px-2 py-0.5 text-xs font-medium text-foreground">
              FY {me.data?.session.fy_label ?? session.financial_year}
            </span>
          </p>
        </div>
        <div className="flex items-center gap-2">
          <ThemeToggle />
          <Button variant="secondary" onClick={() => setSwitching(true)} disabled={switching}>
            Switch
          </Button>
          <Button
            variant="secondary"
            disabled={signingOut}
            onClick={() => {
              setSigningOut(true)
              void signOut().then(() => navigate('/login', { replace: true }))
            }}
          >
            {signingOut ? 'Signing out...' : 'Sign out'}
          </Button>
        </div>
      </header>

      {me.isError && <Alert>{me.error.message}</Alert>}

      {switching && (
        <section className={card} aria-label="Switch unit or year">
          <h2 className="mb-4 text-h2 text-foreground">Switch profit centre or financial year</h2>
          <SwitchContextForm userName={session.user_name} onDone={() => setSwitching(false)} />
        </section>
      )}

      <section className={card}>
        <h2 className="mb-4 text-h2 text-foreground">You are signed in</h2>
        <dl className="grid grid-cols-[max-content_1fr] gap-x-6 gap-y-2 text-sm">
          {facts.map(([label, value]) => (
            <div key={label} className="contents">
              <dt className="text-overline text-muted-foreground">{label}</dt>
              <dd>{value}</dd>
            </div>
          ))}
        </dl>
      </section>
    </main>
  )
}
