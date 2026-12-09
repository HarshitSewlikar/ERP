import { useMutation } from '@tanstack/react-query'
import { useForm } from 'react-hook-form'

import { Alert, Button, SelectField } from '../../components/form'
import type { ApiError } from '../../lib/api/errors'
import { setAccessToken } from '../../lib/api/tokenStore'
import type { LoginFinalizeResponse, SwitchContextChoices } from '../../lib/api/types'
import { rememberContext } from '../../lib/auth/remember'
import { queryClient } from '../../lib/queryClient'
import { yearLabel } from '../auth/fy'
import { switchContext, useSwitchChoices } from './api'

type Values = { profcen_cd: string; financial_year: string }
const FIELDS = ['profcen_cd', 'financial_year'] as const

type Props = { userName: string; onDone: () => void }

/** Section 4.4: another unit or year without signing in again; every cached screen is dropped. */
export function SwitchContextForm({ userName, onDone }: Props) {
  const choices = useSwitchChoices(true)
  if (choices.isPending)
    return <p className="text-sm text-muted-foreground">Loading the choices...</p>
  if (choices.isError) return <Alert>{choices.error.message}</Alert>
  return <SwitchForm choices={choices.data} userName={userName} onDone={onDone} />
}

function SwitchForm({
  choices,
  userName,
  onDone,
}: Props & {
  choices: SwitchContextChoices
}) {
  const form = useForm<Values>({
    defaultValues: {
      profcen_cd: choices.current.profcen_cd,
      financial_year: choices.current.financial_year.slice(0, 7),
    },
  })
  const mutation = useMutation<LoginFinalizeResponse, ApiError, Values>({
    mutationFn: switchContext,
    onSuccess: (result, values) => {
      rememberContext(userName, values)
      queryClient.clear()
      setAccessToken(result.access)
      onDone()
    },
    onError: (error) => {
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
  const failure =
    mutation.error &&
    !FIELDS.some((f) => errors[f]) &&
    mutation.error.code !== 'profit_centre_denied'
      ? mutation.error.message
      : null

  return (
    <form
      noValidate
      className="space-y-4"
      onSubmit={form.handleSubmit((values) => mutation.mutate(values))}
    >
      {failure && <Alert>{failure}</Alert>}
      <SelectField
        label="Profit centre"
        error={errors.profcen_cd?.message}
        options={choices.eligible_profit_centers.map((u) => ({
          value: u.profcen_cd,
          label: u.profcen_desc || u.profcen_cd,
        }))}
        {...form.register('profcen_cd')}
      />
      <SelectField
        label="Financial year"
        error={errors.financial_year?.message}
        options={choices.financial_years.map((y) => ({ value: y.from_date, label: yearLabel(y) }))}
        {...form.register('financial_year')}
      />
      <div className="flex gap-3">
        <Button type="button" variant="secondary" onClick={onDone} disabled={mutation.isPending}>
          Cancel
        </Button>
        <Button type="submit" className="flex-1" disabled={mutation.isPending}>
          {mutation.isPending ? 'Switching...' : 'Switch'}
        </Button>
      </div>
    </form>
  )
}
