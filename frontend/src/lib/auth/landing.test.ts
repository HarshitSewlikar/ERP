import { describe, expect, it } from 'vitest'

import { landingPath } from './landing'

const routes = ['/sales', '/mis']

describe('landingPath', () => {
  it('keeps a module the user may open', () => {
    expect(landingPath(routes, '/sales')).toBe('/sales')
    expect(landingPath(routes, '/sales/invoice/view')).toBe('/sales/invoice/view')
  })

  it('refuses a module they do not hold and uses their only module', () => {
    expect(landingPath(['/sales'], '/materials')).toBe('/sales')
  })

  it('falls back to the hub when they hold several modules and the address is not one of them', () => {
    expect(landingPath(routes, '/materials')).toBe('/')
    expect(landingPath(routes, '/')).toBe('/')
  })

  it('falls back to hub when user holds multiple modules but next is none of them', () => {
    expect(landingPath(['/admin', '/sales'], '/materials')).toBe('/')
  })

  it('returns the only module when next does not match any held route', () => {
    expect(landingPath(['/sales'], '/login?next=/x')).toBe('/sales')
  })

  it('keeps a sub-route within an allowed module', () => {
    expect(landingPath(['/sales'], '/sales/invoice/view')).toBe('/sales/invoice/view')
  })
})
