import { api } from '../../lib/api/client'
import type {
  Envelope,
  LoginFinalizeRequest,
  LoginFinalizeResponse,
  LoginInitRequest,
  LoginInitResponse,
} from '../../lib/api/types'

export async function loginInit(body: LoginInitRequest): Promise<LoginInitResponse> {
  const response = await api.post<Envelope<LoginInitResponse>>('/api/auth/login/init/', body)
  return response.data.data
}

export async function loginFinalize(body: LoginFinalizeRequest): Promise<LoginFinalizeResponse> {
  const response = await api.post<Envelope<LoginFinalizeResponse>>(
    '/api/auth/login/finalize/',
    body,
  )
  return response.data.data
}
