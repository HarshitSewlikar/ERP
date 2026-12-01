import { AxiosError, AxiosHeaders, type AxiosAdapter, type InternalAxiosRequestConfig } from 'axios'

export type Reply = { status: number; data?: unknown }
type Handler = (config: InternalAxiosRequestConfig) => Reply

/** An axios adapter that answers by "METHOD url" and records every request it saw. */
export function routeAdapter(routes: Record<string, Handler | Reply | Reply[]>) {
  const seen: InternalAxiosRequestConfig[] = []
  const queues = new Map<string, Reply[]>()
  const adapter: AxiosAdapter = async (config) => {
    seen.push(config)
    const key = `${(config.method ?? 'get').toUpperCase()} ${config.url}`
    const route = routes[key]
    let reply: Reply
    if (route === undefined) reply = { status: 404, data: envelopeError('not_found', 'Not found.') }
    else if (typeof route === 'function') reply = route(config)
    else if (Array.isArray(route)) {
      if (!queues.has(key)) queues.set(key, [...route])
      const queue = queues.get(key)!
      reply = queue.length > 1 ? queue.shift()! : queue[0]
    } else reply = route
    const response = { data: reply.data, status: reply.status, statusText: '', headers: {}, config }
    if (reply.status >= 400) {
      throw new AxiosError('failed', String(reply.status), config, null, response)
    }
    return response
  }
  return { adapter, seen }
}

export function envelope(data: unknown) {
  return { ok: true, data, meta: {} }
}

export function envelopeError(code: string, message: string, details: object = {}) {
  return { ok: false, error: { code, message, details, request_id: 'r' } }
}

export function header(config: InternalAxiosRequestConfig, name: string): string | undefined {
  const value = AxiosHeaders.from(config.headers).get(name)
  return value ? String(value) : undefined
}

export function setCookie(name: string, value: string | null): void {
  document.cookie =
    value === null
      ? `${name}=; expires=Thu, 01 Jan 1970 00:00:00 GMT; path=/`
      : `${name}=${encodeURIComponent(value)}; path=/`
}
