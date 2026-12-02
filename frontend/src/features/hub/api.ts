import { useQuery } from '@tanstack/react-query'

import { api } from '../../lib/api/client'
import type { ApiError } from '../../lib/api/errors'
import type {
  CompanyName,
  Envelope,
  Epochs,
  LoginFinalizeResponse,
  Me,
  MenuNode,
  MenuTree,
  ModuleTile,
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

export async function fetchCompany(): Promise<CompanyName> {
  return (await api.get<Envelope<CompanyName>>('/api/core/company/')).data.data
}

export async function fetchCatalogue(): Promise<ModuleTile[]> {
  return (await api.get<Envelope<ModuleTile[]>>('/api/users/modules/catalogue/')).data.data
}

export async function fetchMyModules(): Promise<ModuleTile[]> {
  return (await api.get<Envelope<ModuleTile[]>>('/api/users/modules/')).data.data
}

export async function fetchMenuTree(module: string): Promise<MenuTree & { menus: MenuNode[] }> {
  const response = await api.get<Envelope<MenuTree>>('/api/users/menus/by-module/', {
    params: { module },
  })
  return response.data.data as MenuTree & { menus: MenuNode[] }
}

export async function fetchEpochs(): Promise<Epochs> {
  return (await api.get<Envelope<Epochs>>('/api/users/epochs/')).data.data
}

export async function changePassword(body: {
  current_password: string
  new_password: string
  confirm_password: string
}): Promise<void> {
  await api.post('/api/users/me/change-password/', body)
}

export function useCompany() {
  return useQuery<CompanyName, ApiError>({ queryKey: ['company'], queryFn: fetchCompany })
}

export function useCatalogue(enabled: boolean) {
  return useQuery<ModuleTile[], ApiError>({
    queryKey: ['module-catalogue'],
    queryFn: fetchCatalogue,
    enabled,
  })
}

export function useMyModules() {
  const session = useSession()
  return useQuery<ModuleTile[], ApiError>({
    queryKey: [...sessionKey(session), 'modules'],
    queryFn: fetchMyModules,
    enabled: session !== null,
  })
}

export function useEpoch() {
  const session = useSession()
  return useQuery<Epochs, ApiError>({
    queryKey: [...sessionKey(session), 'epochs'],
    queryFn: fetchEpochs,
    enabled: session !== null,
    refetchInterval: 30_000,
    refetchOnWindowFocus: true,
  })
}

export function useMenuTree(module: string) {
  const session = useSession()
  const epoch = useEpoch()
  return useQuery({
    queryKey: [...sessionKey(session), 'menu', module, epoch.data?.menus ?? ''],
    queryFn: () => fetchMenuTree(module),
    enabled: session !== null && module !== '',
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
