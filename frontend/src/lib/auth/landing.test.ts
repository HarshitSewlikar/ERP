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
})
