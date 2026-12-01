import { zodResolver } from '@hookform/resolvers/zod'
import { useMutation } from '@tanstack/react-query'
import { useMemo } from 'react'
import { useForm } from 'react-hook-form'
import { z } from 'zod'

import { Alert, Button, ReadOnlyField, SelectField, TextField } from '../../components/form'
import { ApiError } from '../../lib/api/errors'
import type { LoginFinalizeResponse, LoginInitResponse } from '../../lib/api/types'
import { rememberedContext } from '../../lib/auth/remember'
import { loginFinalize } from './api'
import type { Credentials } from './CredentialsStep'
import { yearLabel } from './fy'

const FIELDS = ['profcen_cd', 'financial_year', 'new_password', 'confirm_password'] as const

function contextSchema(mustChangePassword: boolean) {
  return z
    .object({
      profcen_cd: z.string().min(1, 'Choose a profit centre.'),
      financial_year: z.string().min(1, 'Choose a financial year.'),
      new_password: z.string(),
      confirm_password: z.string(),
    })
    .superRefine((values, ctx) => {
      if (!mustChangePassword) return
      if (!values.new_password) {
        ctx.addIssue({ code: 'custom', path: ['new_password'], message: 'Choose a new password.' })
      }
      if (!values.confirm_password) {
        ctx.addIssue({
          code: 'custom',
          path: ['confirm_password'],
          message: 'Type the new password again.',
        })
      } else if (values.new_password !== values.confirm_password) {
        ctx.addIssue({
          code: 'custom',
          path: ['confirm_password'],
          message: 'The two passwords do not match.',
        })
      }
    })
}

type ContextValues = z.infer<ReturnType<typeof contextSchema>>

/** 401, 423 and an inactive account end the attempt: the user starts again from step 1. */
function endsTheAttempt(error: ApiError): boolean {
  return error.status === 401 || error.status === 423 || error.code === 'account_inactive'
}

type Props = {
  credentials: Credentials
  choices: LoginInitResponse
  onBack: (notice?: string) => void
  onSuccess: (
    result: LoginFinalizeResponse,
    context: { profcen_cd: string; financial_year: string },
  ) => void
}

export function ContextStep({ credentials, choices, onBack, onSuccess }: Props) {
  const units = choices.eligible_profit_centers
  const years = choices.financial_years
  const mustChange = choices.must_change_password
  const schema = useMemo(() => contextSchema(mustChange), [mustChange])

  const defaults = useMemo(() => {
    const remembered = rememberedContext(credentials.user_name)
    const unit = units.find((u) => u.profcen_cd === remembered?.profcen_cd) ?? units[0]
    const year = years.find((y) => y.from_date === remembered?.financial_year) ?? years[0]
    return {
      profcen_cd: unit?.profcen_cd ?? '',
      financial_year: year?.from_date ?? '',
      new_password: '',
      confirm_password: '',
    }
  }, [credentials.user_name, units, years])

  const form = useForm<ContextValues>({ resolver: zodResolver(schema), defaultValues: defaults })

  const finalize = useMutation<LoginFinalizeResponse, ApiError, ContextValues>({
    mutationFn: (values) =>
      loginFinalize({
        user_name: credentials.user_name,
        password: credentials.password,
        profcen_cd: values.profcen_cd,
        financial_year: values.financial_year,
        ...(mustChange
          ? { new_password: values.new_password, confirm_password: values.confirm_password }
          : {}),
      }),
    onSuccess: (result, values) =>
      onSuccess(result, { profcen_cd: values.profcen_cd, financial_year: values.financial_year }),
    onError: (error) => {
      if (endsTheAttempt(error)) {
        onBack(error.message)
        return
      }
      if (error.code === 'profit_centre_denied') {
        form.setError('profcen_cd', { message: error.message })
        return
      }
      for (const field of FIELDS) {
        const messages = error.fieldMessages(field)
        if (messages.length) form.setError(field, { message: messages.join(' ') })
      }
    },
  })

  const { errors } = form.formState
  const fieldErrorShown =
    finalize.error && FIELDS.some((f) => finalize.error.fieldMessages(f).length > 0)
  const failure =
    finalize.error && !fieldErrorShown && finalize.error.code !== 'profit_centre_denied'
      ? finalize.error.message
      : null
  const nothingOpen = units.length === 0 || years.length === 0

  return (
    <form
      noValidate
      className="space-y-4"
      onSubmit={form.handleSubmit((values) => finalize.mutate(values))}
    >
      {failure && <Alert>{failure}</Alert>}
      {units.length === 0 && (
        <Alert>No profit centre is open for you. Contact your administrator.</Alert>
      )}
      {years.length === 0 && (
        <Alert>No financial year is open for sign-in. Contact your administrator.</Alert>
      )}

      <ReadOnlyField label="User name" value={credentials.user_name} />
      <ReadOnlyField label="Role" value={choices.available_roles[0] ?? 'No role assigned'} />
      <SelectField
        label="Profit centre"
        error={errors.profcen_cd?.message}
        disabled={units.length === 0}
        options={units.map((u) => ({ value: u.profcen_cd, label: u.profcen_desc || u.profcen_cd }))}
        {...form.register('profcen_cd')}
      />
      <SelectField
        label="Financial year"
        error={errors.financial_year?.message}
        disabled={years.length === 0}
        options={years.map((y) => ({ value: y.from_date, label: yearLabel(y) }))}
        {...form.register('financial_year')}
      />

      {mustChange && (
        <fieldset className="space-y-4 rounded-md border border-amber-300 p-3 dark:border-amber-800">
          <legend className="px-1 text-sm font-medium">
            Your password must be changed before you continue
          </legend>
          <TextField
            label="New password"
            type="password"
            autoComplete="new-password"
            hint="At least 8 characters, not a common password, not only numbers, not like your user name."
            error={errors.new_password?.message}
            {...form.register('new_password')}
          />
          <TextField
            label="Confirm new password"
            type="password"
            autoComplete="new-password"
            error={errors.confirm_password?.message}
            {...form.register('confirm_password')}
          />
        </fieldset>
      )}

      <div className="flex gap-3">
        <Button
          type="button"
          variant="secondary"
          onClick={() => onBack()}
          disabled={finalize.isPending}
        >
          Back
        </Button>
        <Button type="submit" className="flex-1" disabled={finalize.isPending || nothingOpen}>
          {finalize.isPending ? 'Signing in...' : 'Sign in'}
        </Button>
      </div>
    </form>
  )
}
