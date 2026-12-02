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

/** The eight flags for one form in the session unit (section 4.8). */
export function useRights(formName: string): RightsFlags {
  return useRightsState(formName).flags
}

export function useRightsState(formName: string): { flags: RightsFlags; ready: boolean } {
  const session = useSession()
  const query = useQuery({
    queryKey: [...sessionKey(session), 'rights'],
    queryFn: fetchRights,
    enabled: session !== null,
  })
  const key = formName.trim().toUpperCase()
  return { flags: query.data?.forms[key] ?? NOTHING(), ready: query.isSuccess }
}

function NOTHING(): RightsFlags {
  return { ...NONE }
}
