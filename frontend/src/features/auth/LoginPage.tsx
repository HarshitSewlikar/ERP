import { useState } from 'react'
import { Navigate, useNavigate, useSearchParams } from 'react-router'

import { PublicFrame } from '../../components/layout/PublicFrame'
import { setAccessToken } from '../../lib/api/tokenStore'
import type { LoginInitResponse } from '../../lib/api/types'
import { rememberContext } from '../../lib/auth/remember'
import { safeNext, useAccessToken } from '../../lib/auth/session'
import { ContextStep } from './ContextStep'
import { CredentialsStep, type Credentials } from './CredentialsStep'

type Step =
  | { name: 'credentials'; initial?: Credentials; notice?: string }
  | { name: 'context'; credentials: Credentials; choices: LoginInitResponse }

export function LoginPage() {
  const [searchParams] = useSearchParams()
  const next = safeNext(searchParams.get('next'))
  const navigate = useNavigate()
  const signedIn = useAccessToken() !== null
  const [step, setStep] = useState<Step>({ name: 'credentials' })
  const [attempt, setAttempt] = useState(0)

  if (signedIn) return <Navigate to={next} replace />

  return (
    <PublicFrame title="Sanjeevani Mini" showSignIn={false}>
      <div className="grid gap-10 lg:grid-cols-[1fr_420px] lg:items-center">
        <section className="hidden lg:block">
          <p className="text-overline text-accent">Operations console</p>
          <h2 className="mt-3 max-w-xl text-4xl font-semibold leading-tight tracking-tight text-foreground">
            Run the business from one console.
          </h2>
          <p className="mt-4 max-w-lg text-sm leading-6 text-muted-foreground">
            Materials, sales, finance and administration share the same profit-centre context,
            permissions and audit trail.
          </p>
          <dl className="mt-8 grid max-w-xl gap-3 sm:grid-cols-3">
            {[
              ['Context', 'Profit centre + financial year'],
              ['Access', 'Role and menu permissions'],
              ['Control', 'Reasoned, auditable actions'],
            ].map(([term, detail]) => (
              <div key={term} className="border-t border-border pt-3">
                <dt className="text-overline text-muted-foreground">{term}</dt>
                <dd className="mt-1 text-sm font-medium text-foreground">{detail}</dd>
              </div>
            ))}
          </dl>
        </section>
        <div className="mx-auto w-full max-w-md space-y-4 lg:mx-0 lg:justify-self-end">
          <div className="flex items-center gap-2">
            <span className="flex h-6 w-6 items-center justify-center rounded-sm bg-primary/10 font-mono text-[10px] font-semibold text-primary">
              {step.name === 'credentials' ? '01' : '02'}
            </span>
            <p className="text-sm text-muted-foreground">
              {step.name === 'credentials'
                ? 'Sign in with your ERP account'
                : 'Choose your profit centre and financial year'}
            </p>
          </div>
          <section className="rounded-md border border-border bg-surface p-6 shadow-sm">
            {step.name === 'credentials' ? (
              <CredentialsStep
                key={attempt}
                initial={step.initial}
                notice={step.notice}
                onSuccess={(credentials, choices) =>
                  setStep({ name: 'context', credentials, choices })
                }
              />
            ) : (
              <ContextStep
                credentials={step.credentials}
                choices={step.choices}
                onBack={(notice) => {
                  setAttempt((n) => n + 1)
                  setStep({
                    name: 'credentials',
                    initial: { user_name: step.credentials.user_name, password: '' },
                    notice,
                  })
                }}
                onSuccess={(result, context) => {
                  rememberContext(step.credentials.user_name, context)
                  setAccessToken(result.access)
                  navigate(next, { replace: true })
                }}
              />
            )}
          </section>
        </div>
      </div>
    </PublicFrame>
  )
}
