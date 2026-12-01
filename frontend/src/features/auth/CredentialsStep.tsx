import { zodResolver } from '@hookform/resolvers/zod'
import { useMutation } from '@tanstack/react-query'
import { useForm } from 'react-hook-form'
import { z } from 'zod'

import { Alert, Button, TextField } from '../../components/form'
import { ApiError } from '../../lib/api/errors'
import type { LoginInitResponse } from '../../lib/api/types'
import { loginInit } from './api'

const schema = z.object({
  user_name: z.string().trim().min(1, 'Enter your user name.'),
  password: z.string().min(1, 'Enter your password.'),
})

export type Credentials = z.infer<typeof schema>

type Props = {
  initial?: Credentials
  notice?: string
  onSuccess: (credentials: Credentials, choices: LoginInitResponse) => void
}

export function CredentialsStep({ initial, notice, onSuccess }: Props) {
  const form = useForm<Credentials>({
    resolver: zodResolver(schema),
    defaultValues: initial ?? { user_name: '', password: '' },
  })
  const init = useMutation<LoginInitResponse, ApiError, Credentials>({
    mutationFn: loginInit,
    onSuccess: (choices, credentials) => onSuccess(credentials, choices),
    onError: (error) => {
      for (const field of ['user_name', 'password'] as const) {
        const messages = error.fieldMessages(field)
        if (messages.length) form.setError(field, { message: messages.join(' ') })
      }
    },
  })
  const { errors } = form.formState
  const failure = init.error && init.error.status !== 400 ? init.error.message : notice

  return (
    <form
      noValidate
      className="space-y-4"
      onSubmit={form.handleSubmit((values) => init.mutate(values))}
    >
      {failure && <Alert>{failure}</Alert>}
      <TextField
        label="User name"
        autoComplete="username"
        autoFocus
        error={errors.user_name?.message}
        {...form.register('user_name')}
      />
      <TextField
        label="Password"
        type="password"
        autoComplete="current-password"
        error={errors.password?.message}
        {...form.register('password')}
      />
      <Button type="submit" className="w-full" disabled={init.isPending}>
        {init.isPending ? 'Checking...' : 'Continue'}
      </Button>
    </form>
  )
}
