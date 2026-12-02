import { useMutation } from '@tanstack/react-query'
import { useForm } from 'react-hook-form'

import { Alert, Button, TextField } from '../../components/form'
import type { ApiError } from '../../lib/api/errors'
import { changePassword } from '../hub/api'

type Values = { current_password: string; new_password: string; confirm_password: string }

export function ChangePasswordForm({ onDone }: { onDone: () => void }) {
  const form = useForm<Values>({
    defaultValues: { current_password: '', new_password: '', confirm_password: '' },
  })
  const mutation = useMutation<void, ApiError, Values>({
    mutationFn: changePassword,
    onSuccess: onDone,
    onError: (error) => {
      for (const field of ['current_password', 'new_password', 'confirm_password'] as const) {
        const messages = error.fieldMessages(field)
        if (messages.length) form.setError(field, { message: messages.join(' ') })
      }
    },
  })
  const { errors } = form.formState
  return (
    <form className="space-y-3" onSubmit={form.handleSubmit((values) => mutation.mutate(values))}>
      {mutation.isError && !errors.current_password && !errors.new_password && (
        <Alert>{mutation.error.message}</Alert>
      )}
      <TextField
        label="Current password"
        type="password"
        autoComplete="current-password"
        error={errors.current_password?.message}
        {...form.register('current_password')}
      />
      <TextField
        label="New password"
        type="password"
        autoComplete="new-password"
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
      <div className="flex gap-2">
        <Button type="button" variant="secondary" onClick={onDone}>
          Cancel
        </Button>
        <Button type="submit" disabled={mutation.isPending}>
          {mutation.isPending ? 'Saving...' : 'Change password'}
        </Button>
      </div>
    </form>
  )
}
