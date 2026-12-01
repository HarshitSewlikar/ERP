import { useQuery } from '@tanstack/react-query'

import { api } from '../../lib/api/client'
import type { ApiError } from '../../lib/api/errors'
import type {
  Envelope,
  LoginFinalizeResponse,
  Me,
  SwitchContextChoices,
  SwitchContextRequest,
} from '../../lib/api/types'
import { sessionKey, useSession } from '../../lib/auth/session'

const SWITCH_URL = '/api/auth/switch-context/'

export async function fetchMe(): Promise<Me> {
  return (await api.get<Envelope<Me>>('/api/users/me/')).data.data
}

export async function fetchSwitchChoices(): Promise<SwitchContextChoices> {
  return (await api.get<Envelope<SwitchContextChoices>>(SWITCH_URL)).data.data
}

export async function switchContext(body: SwitchContextRequest): Promise<LoginFinalizeResponse> {
  return (await api.post<Envelope<LoginFinalizeResponse>>(SWITCH_URL, body)).data.data
}

export function useMe() {
  const session = useSession()
  return useQuery<Me, ApiError>({
    queryKey: [...sessionKey(session), 'me'],
    queryFn: fetchMe,
    enabled: session !== null,
  })
}

export function useSwitchChoices(enabled: boolean) {
  const session = useSession()
  return useQuery<SwitchContextChoices, ApiError>({
    queryKey: [...sessionKey(session), 'switch-context'],
    queryFn: fetchSwitchChoices,
    enabled: enabled && session !== null,
  })
}
