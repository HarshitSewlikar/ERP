import { useState } from 'react'
import { Navigate, useNavigate, useSearchParams } from 'react-router'

import { ThemeToggle } from '../../app/theme'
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
    <main className="flex min-h-screen items-center justify-center px-4 py-10">
      <div className="w-full max-w-sm space-y-6">
        <header className="flex items-center justify-between">
          <div>
            <h1 className="text-xl font-semibold">Sanjeevani Mini</h1>
            <p className="text-sm text-stone-500">
              {step.name === 'credentials'
                ? 'Sign in'
                : 'Choose your profit centre and financial year'}
            </p>
          </div>
          <ThemeToggle />
        </header>
        <section className="rounded-lg border border-stone-200 bg-white p-6 shadow-sm dark:border-stone-800 dark:bg-stone-900">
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
    </main>
  )
}
