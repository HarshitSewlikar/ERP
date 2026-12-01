import axios, { type InternalAxiosRequestConfig } from 'axios'

import { toApiError } from './errors'
import { isSignInRequest, stripSessionFields } from './stripSession'
import { getAccessToken, setAccessToken } from './tokenStore'
import type { Envelope, LoginFinalizeResponse } from './types'

export const REFRESH_URL = '/api/auth/token/refresh/'
export const LOGOUT_URL = '/api/auth/logout/'
const CSRF_COOKIE = 'erp_csrf'

export const api = axios.create({
  baseURL: '/',
  withCredentials: true,
  headers: { Accept: 'application/json' },
})

let onUnauthorized: () => void = () => {}

/** Called when the session cannot be renewed, once the memory token is gone. */
export function setUnauthorizedHandler(handler: () => void): void {
  onUnauthorized = handler
}

/** Requests that carry no bearer token and never trigger a refresh. */
function isSessionEndpoint(url: string | undefined): boolean {
  return isSignInRequest(url) || url === REFRESH_URL
}

function attachSession(config: InternalAxiosRequestConfig): InternalAxiosRequestConfig {
  config.data = stripSessionFields(config.data, config.url)
  config.params = stripSessionFields(config.params, config.url)
  const token = getAccessToken()
  if (token && !isSessionEndpoint(config.url)) {
    config.headers.set('Authorization', `Bearer ${token}`)
  }
  return config
}

/** The double-submit value: the erp_csrf cookie, readable by script by design (section 4.4). */
export function readCsrfToken(): string | null {
  const prefix = `${CSRF_COOKIE}=`
  const cookie = document.cookie.split('; ').find((part) => part.startsWith(prefix))
  return cookie ? decodeURIComponent(cookie.slice(prefix.length)) : null
}

let inflight: Promise<string | null> | null = null

/**
 * A new access token from the refresh cookie, one request at a time however many callers ask.
 * Resolves to null when the session has ended; rejects when the server cannot be reached.
 */
export function refreshAccessToken(): Promise<string | null> {
  inflight ??= runRefresh().finally(() => {
    inflight = null
  })
  return inflight
}

async function runRefresh(): Promise<string | null> {
  for (let attempt = 0; attempt < 2; attempt++) {
    const csrf = readCsrfToken()
    if (!csrf) return null
    try {
      const response = await api.post<Envelope<LoginFinalizeResponse>>(REFRESH_URL, null, {
        headers: { 'X-CSRF-Token': csrf },
      })
      setAccessToken(response.data.data.access)
      return response.data.data.access
    } catch (error) {
      const apiError = toApiError(error)
      // Another tab rotated the pair meanwhile (the erp_csrf cookie changes with it): use the new one.
      if (apiError.status === 401 && attempt === 0 && readCsrfToken() !== csrf) continue
      if (apiError.status === 0 || apiError.status >= 500) throw apiError
      return null
    }
  }
  return null
}

type RetriableConfig = InternalAxiosRequestConfig & { _retried?: boolean }

function endSession(): void {
  setAccessToken(null)
  onUnauthorized()
}

api.interceptors.request.use(attachSession)

api.interceptors.response.use(
  (response) => response,
  async (error: unknown) => {
    const apiError = toApiError(error)
    const config = axios.isAxiosError(error)
      ? (error.config as RetriableConfig | undefined)
      : undefined
    const url = config?.url
    if (apiError.status !== 401 || !config || isSessionEndpoint(url) || url === LOGOUT_URL) {
      throw apiError
    }
    if (!config._retried) {
      config._retried = true
      let token: string | null
      try {
        token = await refreshAccessToken()
      } catch {
        throw apiError
      }
      if (token) return api.request(config)
    }
    endSession()
    throw apiError
  },
)
