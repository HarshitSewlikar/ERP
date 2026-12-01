import { AxiosError, AxiosHeaders, type AxiosAdapter, type InternalAxiosRequestConfig } from 'axios'
import { afterEach, describe, expect, it, vi } from 'vitest'

import { envelope, envelopeError, header, routeAdapter, setCookie } from '../../test/adapter'
import { api, refreshAccessToken, setUnauthorizedHandler } from './client'
import { ApiError } from './errors'
import { getAccessToken, setAccessToken } from './tokenStore'

const originalAdapter = api.defaults.adapter

function respondWith(
  status: number,
  data: unknown,
): { adapter: AxiosAdapter; seen: InternalAxiosRequestConfig[] } {
  const seen: InternalAxiosRequestConfig[] = []
  const adapter: AxiosAdapter = async (config) => {
    seen.push(config)
    const response = { data, status, statusText: '', headers: {}, config }
    if (status >= 400) throw new AxiosError('failed', String(status), config, null, response)
    return response
  }
  return { adapter, seen }
}

afterEach(() => {
  api.defaults.adapter = originalAdapter
  setUnauthorizedHandler(() => {})
})

describe('api client', () => {
  it('attaches the memory token and strips unit and year from screen requests', async () => {
    const { adapter, seen } = respondWith(200, { ok: true, data: {}, meta: {} })
    api.defaults.adapter = adapter
    setAccessToken('token-1')

    await api.post(
      '/api/sales/x/',
      { name: 'a', profcen_cd: '1' },
      { params: { financial_year: '04/2025', q: 'z' } },
    )

    const config = seen[0]
    expect(AxiosHeaders.from(config.headers).get('Authorization')).toBe('Bearer token-1')
    expect(JSON.parse(config.data as string)).toEqual({ name: 'a' })
    expect(config.params).toEqual({ q: 'z' })
    expect(config.withCredentials).toBe(true)
  })

  it('sends no token to the sign-in endpoints', async () => {
    const { adapter, seen } = respondWith(200, { ok: true, data: {}, meta: {} })
    api.defaults.adapter = adapter
    setAccessToken('stale')

    await api.post('/api/auth/login/init/', { user_name: 'sales', password: 'x' })

    expect(AxiosHeaders.from(seen[0].headers).get('Authorization')).toBeFalsy()
  })

  it('turns the error envelope into an ApiError', async () => {
    api.defaults.adapter = respondWith(423, {
      ok: false,
      error: {
        code: 'locked',
        message: 'Locked.',
        details: { locked_until: 'x' },
        request_id: 'r1',
      },
    }).adapter

    const error = await api.post('/api/auth/login/init/', {}).catch((e: unknown) => e)

    expect(error).toBeInstanceOf(ApiError)
    expect(error).toMatchObject({
      status: 423,
      code: 'locked',
      message: 'Locked.',
      requestId: 'r1',
    })
  })

  it('clears the session and asks for sign-in again on a 401 from a signed-in request', async () => {
    api.defaults.adapter = respondWith(401, {
      ok: false,
      error: {
        code: 'not_authenticated',
        message: 'Sign in again.',
        details: {},
        request_id: 'r2',
      },
    }).adapter
    const onUnauthorized = vi.fn()
    setUnauthorizedHandler(onUnauthorized)
    setAccessToken('expired')

    await expect(api.get('/api/users/me/')).rejects.toBeInstanceOf(ApiError)

    expect(getAccessToken()).toBeNull()
    expect(onUnauthorized).toHaveBeenCalledOnce()
  })

  it('does not treat a wrong password as an expired session', async () => {
    api.defaults.adapter = respondWith(401, {
      ok: false,
      error: {
        code: 'not_authenticated',
        message: 'Invalid username or password.',
        details: {},
        request_id: 'r3',
      },
    }).adapter
    const onUnauthorized = vi.fn()
    setUnauthorizedHandler(onUnauthorized)

    await expect(api.post('/api/auth/login/init/', {})).rejects.toMatchObject({
      message: 'Invalid username or password.',
    })
    expect(onUnauthorized).not.toHaveBeenCalled()
  })

  it('reports an unreachable server without a status', async () => {
    api.defaults.adapter = async (config) => {
      throw new AxiosError('Network Error', 'ERR_NETWORK', config)
    }
    await expect(api.get('/api/health/')).rejects.toMatchObject({
      status: 0,
      code: 'network_error',
    })
  })
})

describe('refresh on 401 (section 4.4 / 4.8)', () => {
  const expired = { status: 401, data: envelopeError('authentication_failed', 'Token expired.') }
  const fresh = { status: 200, data: envelope({ access: 'fresh', refresh_in_cookie: true }) }

  afterEach(() => setCookie('erp_csrf', null))

  it('refreshes once with the CSRF header and retries the request with the new token', async () => {
    setCookie('erp_csrf', 'c1')
    setAccessToken('old')
    const { adapter, seen } = routeAdapter({
      'GET /api/users/me/': (config) =>
        header(config, 'Authorization') === 'Bearer fresh'
          ? { status: 200, data: envelope({ user: 'sales' }) }
          : expired,
      'POST /api/auth/token/refresh/': fresh,
    })
    api.defaults.adapter = adapter

    const response = await api.get('/api/users/me/')

    expect(response.data).toEqual(envelope({ user: 'sales' }))
    expect(getAccessToken()).toBe('fresh')
    const refresh = seen.find((c) => c.url === '/api/auth/token/refresh/')!
    expect(header(refresh, 'X-CSRF-Token')).toBe('c1')
    expect(header(refresh, 'Authorization')).toBeUndefined()
    expect(refresh.withCredentials).toBe(true)
  })

  it('sends one refresh for many requests that fail together', async () => {
    setCookie('erp_csrf', 'c1')
    setAccessToken('old')
    const { adapter, seen } = routeAdapter({
      'GET /api/a/': (c) =>
        header(c, 'Authorization') === 'Bearer fresh' ? { status: 200 } : expired,
      'GET /api/b/': (c) =>
        header(c, 'Authorization') === 'Bearer fresh' ? { status: 200 } : expired,
      'POST /api/auth/token/refresh/': fresh,
    })
    api.defaults.adapter = adapter

    await Promise.all([api.get('/api/a/'), api.get('/api/b/'), api.get('/api/a/')])

    expect(seen.filter((c) => c.url === '/api/auth/token/refresh/')).toHaveLength(1)
  })

  it('signs out with a return address when the refresh is refused', async () => {
    setCookie('erp_csrf', 'c1')
    setAccessToken('old')
    api.defaults.adapter = routeAdapter({
      'GET /api/users/me/': expired,
      'POST /api/auth/token/refresh/': {
        status: 401,
        data: envelopeError('session_ended', 'Your session has ended. Please sign in again.'),
      },
    }).adapter
    const onUnauthorized = vi.fn()
    setUnauthorizedHandler(onUnauthorized)

    await expect(api.get('/api/users/me/')).rejects.toMatchObject({ status: 401 })

    expect(getAccessToken()).toBeNull()
    expect(onUnauthorized).toHaveBeenCalledOnce()
  })

  it('retries only once: a second 401 after a good refresh signs out', async () => {
    setCookie('erp_csrf', 'c1')
    setAccessToken('old')
    const { adapter, seen } = routeAdapter({
      'GET /api/users/me/': expired,
      'POST /api/auth/token/refresh/': fresh,
    })
    api.defaults.adapter = adapter
    const onUnauthorized = vi.fn()
    setUnauthorizedHandler(onUnauthorized)

    await expect(api.get('/api/users/me/')).rejects.toMatchObject({ status: 401 })

    expect(seen.filter((c) => c.url === '/api/users/me/')).toHaveLength(2)
    expect(onUnauthorized).toHaveBeenCalledOnce()
  })

  it('tries the new cookie when another tab rotated the pair at the same moment', async () => {
    setCookie('erp_csrf', 'c1')
    let calls = 0
    api.defaults.adapter = routeAdapter({
      'POST /api/auth/token/refresh/': (config) => {
        calls += 1
        if (header(config, 'X-CSRF-Token') === 'c1') {
          setCookie('erp_csrf', 'c2') // the other tab's refresh landed first
          return { status: 401, data: envelopeError('session_ended', 'Ended.') }
        }
        return fresh
      },
    }).adapter

    await expect(refreshAccessToken()).resolves.toBe('fresh')
    expect(calls).toBe(2)
  })

  it('does not refresh without the CSRF cookie (never signed in here)', async () => {
    setAccessToken('old')
    const { adapter, seen } = routeAdapter({ 'GET /api/users/me/': expired })
    api.defaults.adapter = adapter

    await expect(api.get('/api/users/me/')).rejects.toMatchObject({ status: 401 })
    expect(seen.map((c) => c.url)).toEqual(['/api/users/me/'])
  })

  it('a 401 from logout neither refreshes nor redirects', async () => {
    setCookie('erp_csrf', 'c1')
    const { adapter, seen } = routeAdapter({ 'POST /api/auth/logout/': expired })
    api.defaults.adapter = adapter
    const onUnauthorized = vi.fn()
    setUnauthorizedHandler(onUnauthorized)

    await expect(api.post('/api/auth/logout/')).rejects.toMatchObject({ status: 401 })
    expect(seen).toHaveLength(1)
    expect(onUnauthorized).not.toHaveBeenCalled()
  })

  it('an unreachable server during refresh keeps the session', async () => {
    setCookie('erp_csrf', 'c1')
    setAccessToken('old')
    api.defaults.adapter = async (config) => {
      if (config.url === '/api/auth/token/refresh/') {
        throw new AxiosError('Network Error', 'ERR_NETWORK', config)
      }
      throw new AxiosError('failed', '401', config, null, {
        data: expired.data,
        status: 401,
        statusText: '',
        headers: {},
        config,
      })
    }
    const onUnauthorized = vi.fn()
    setUnauthorizedHandler(onUnauthorized)

    await expect(api.get('/api/users/me/')).rejects.toMatchObject({ status: 401 })
    expect(getAccessToken()).toBe('old')
    expect(onUnauthorized).not.toHaveBeenCalled()
  })
})
