import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'

import { api } from '../../lib/api/client'
import type { ApiError } from '../../lib/api/errors'
import type { Envelope } from '../../lib/api/types'
import { sessionKey, useSession } from '../../lib/auth/session'

export async function getJson<T>(path: string): Promise<T> {
  return (await api.get<Envelope<T>>(path)).data.data
}

export function useAdminQuery<T>(path: string) {
  const session = useSession()
  return useQuery<T, ApiError>({
    queryKey: [...sessionKey(session), 'admin', path],
    queryFn: () => getJson<T>(path),
    enabled: session !== null,
  })
}

export function useAdminWrite() {
  const client = useQueryClient()
  return useMutation<
    unknown,
    ApiError,
    { method: 'post' | 'patch' | 'delete'; path: string; body?: unknown }
  >({
    mutationFn: async ({ method, path, body }) => {
      const response = await api.request<Envelope<unknown>>({ method, url: path, data: body })
      return response.data?.data
    },
    onSuccess: () => {
      void client.invalidateQueries({
        predicate: (query) => query.queryKey.some((part) => String(part).startsWith('admin')),
      })
    },
  })
}
