import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'

import { fakeAccessToken } from '../../test/tokens'
import { readCsrfToken, refreshAccessToken } from '../api/client'
import { getAccessToken, setAccessToken } from '../api/tokenStore'
import { restoreSession, startSessionKeeper } from './keeper'

vi.mock('../api/client', () => ({ refreshAccessToken: vi.fn(), readCsrfToken: vi.fn() }))

const refresh = vi.mocked(refreshAccessToken)
const csrf = vi.mocked(readCsrfToken)
const now = () => Math.floor(Date.now() / 1000)

let stop: () => void = () => {}

beforeEach(() => {
  vi.useFakeTimers()
  refresh.mockReset()
  csrf.mockReset()
  setAccessToken(null)
})

afterEach(() => {
  stop()
  vi.useRealTimers()
})

describe('session keeper', () => {
  it('refreshes 60 seconds before the access token expires', async () => {
    refresh.mockResolvedValue('next')
    setAccessToken(fakeAccessToken({ exp: now() + 120 }))
    stop = startSessionKeeper()

    await vi.advanceTimersByTimeAsync(59_000)
    expect(refresh).not.toHaveBeenCalled()
    await vi.advanceTimersByTimeAsync(2_000)
    expect(refresh).toHaveBeenCalledOnce()
  })

  it('reschedules when a new token arrives', async () => {
    refresh.mockResolvedValue('next')
    setAccessToken(fakeAccessToken({ exp: now() + 120 }))
    stop = startSessionKeeper()
    setAccessToken(fakeAccessToken({ exp: now() + 3600 }))

    await vi.advanceTimersByTimeAsync(120_000)
    expect(refresh).not.toHaveBeenCalled()
  })

  it('drops the token when the server says the session has ended', async () => {
    refresh.mockResolvedValue(null)
    setAccessToken(fakeAccessToken({ exp: now() + 30 }))
    stop = startSessionKeeper()

    await vi.advanceTimersByTimeAsync(0)
    expect(getAccessToken()).toBeNull()
  })

  it('keeps the token when the server cannot be reached', async () => {
    refresh.mockRejectedValue(new Error('network'))
    const token = fakeAccessToken({ exp: now() + 30 })
    setAccessToken(token)
    stop = startSessionKeeper()

    await vi.advanceTimersByTimeAsync(0)
    expect(getAccessToken()).toBe(token)
  })

  it('refreshes when the tab regains focus, unless the token is brand new', async () => {
    refresh.mockResolvedValue('next')
    setAccessToken(fakeAccessToken({ iat: now() }))
    stop = startSessionKeeper()

    window.dispatchEvent(new Event('focus'))
    expect(refresh).not.toHaveBeenCalled()

    setAccessToken(fakeAccessToken({ iat: now() - 120 }))
    window.dispatchEvent(new Event('focus'))
    expect(refresh).toHaveBeenCalledOnce()
  })

  it('does nothing while signed out', async () => {
    stop = startSessionKeeper()
    window.dispatchEvent(new Event('focus'))
    await vi.advanceTimersByTimeAsync(3_600_000)
    expect(refresh).not.toHaveBeenCalled()
  })
})

describe('restoreSession', () => {
  it('uses the refresh cookie after a reload', async () => {
    csrf.mockReturnValue('c1')
    refresh.mockResolvedValue('restored')
    await restoreSession()
    expect(refresh).toHaveBeenCalledOnce()
  })

  it('does not try without the cookie or with a token already in memory', async () => {
    csrf.mockReturnValue(null)
    await restoreSession()
    csrf.mockReturnValue('c1')
    setAccessToken('in-memory')
    await restoreSession()
    expect(refresh).not.toHaveBeenCalled()
  })

  it('survives an unreachable server', async () => {
    csrf.mockReturnValue('c1')
    refresh.mockRejectedValue(new Error('network'))
    await expect(restoreSession()).resolves.toBeUndefined()
  })
})
