import { useQuery } from '@tanstack/react-query'

import { api } from './api/client'
import type { Envelope, MyRights, RightsFlags } from './api/types'
import { sessionKey, useSession } from './auth/session'

const NONE: RightsFlags = {
  can_view: false,
  can_add: false,
  can_edit: false,
  can_delete: false,
  can_print: false,
  can_pdf: false,
  can_excel: false,
  can_approve: false,
}

async function fetchRights(): Promise<MyRights> {
  return (await api.get<Envelope<MyRights>>('/api/users/me/rights/')).data.data
}

export type GatedRights = RightsFlags & { ready: boolean }

/** The eight flags for one form in the session unit (section 4.8). `ready` is false while they load. */
export function useRights(formName: string): GatedRights {
  const { flags, ready } = useRightsState(formName)
  return { ...flags, ready }
}

/** Show an action while rights are still loading. Hide it only after a loaded denial. */
export function permit(rights: { ready: boolean }, allowed: boolean): boolean {
  return !rights.ready || allowed
}

export function useRightsState(formName: string): { flags: RightsFlags; ready: boolean } {
  const session = useSession()
  const query = useQuery({
    queryKey: [...sessionKey(session), 'rights'],
    queryFn: fetchRights,
    enabled: session !== null,
    staleTime: 5 * 60 * 1000,
  })
  const key = formName.trim().toUpperCase()
  return { flags: query.data?.forms[key] ?? NOTHING(), ready: query.isSuccess }
}

function NOTHING(): RightsFlags {
  return { ...NONE }
}
