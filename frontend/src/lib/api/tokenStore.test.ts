import { describe, expect, it, vi } from 'vitest'

import { getAccessToken, setAccessToken, subscribeAccessToken } from './tokenStore'

describe('tokenStore', () => {
  it('keeps the token in memory and never in web storage', () => {
    const setItem = vi.spyOn(Storage.prototype, 'setItem')
    setAccessToken('header.payload.sig')
    expect(getAccessToken()).toBe('header.payload.sig')
    expect(setItem).not.toHaveBeenCalled()
    expect(localStorage.length).toBe(0)
    expect(sessionStorage.length).toBe(0)
    setItem.mockRestore()
  })

  it('tells subscribers about every change until they unsubscribe', () => {
    const listener = vi.fn()
    const unsubscribe = subscribeAccessToken(listener)
    setAccessToken('a')
    setAccessToken(null)
    unsubscribe()
    setAccessToken('b')
    expect(listener).toHaveBeenCalledTimes(2)
  })
})
