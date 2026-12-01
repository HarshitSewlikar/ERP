import { isAxiosError } from 'axios'

import type { ErrorEnvelope } from './types'

export class ApiError extends Error {
  readonly status: number
  readonly code: string
  readonly details: Record<string, unknown>
  readonly requestId: string

  constructor(
    status: number,
    code: string,
    message: string,
    details: Record<string, unknown> = {},
    requestId = '',
  ) {
    super(message)
    this.name = 'ApiError'
    this.status = status
    this.code = code
    this.details = details
    this.requestId = requestId
  }

  /** The messages the server attached to one request field, if any. */
  fieldMessages(field: string): string[] {
    const value = this.details[field]
    if (Array.isArray(value)) return value.map(String)
    if (typeof value === 'string') return [value]
    return []
  }
}

function isErrorEnvelope(body: unknown): body is ErrorEnvelope {
  return (
    typeof body === 'object' &&
    body !== null &&
    (body as { ok?: unknown }).ok === false &&
    'error' in body
  )
}

export function toApiError(error: unknown): ApiError {
  if (error instanceof ApiError) return error
  if (isAxiosError(error)) {
    const status = error.response?.status ?? 0
    const body: unknown = error.response?.data
    if (isErrorEnvelope(body)) {
      const { code, message, details, request_id } = body.error
      return new ApiError(status, code, message, details ?? {}, request_id)
    }
    if (status === 0)
      return new ApiError(
        0,
        'network_error',
        'Cannot reach the server. Check that the backend is running.',
      )
    return new ApiError(status, 'unexpected_response', `The server answered ${status}.`)
  }
  return new ApiError(
    0,
    'client_error',
    error instanceof Error ? error.message : 'Something went wrong.',
  )
}
