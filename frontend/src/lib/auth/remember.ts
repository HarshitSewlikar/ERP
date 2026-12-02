const STORAGE_KEY = 'erp.lastContext'

type Remembered = { profcen_cd: string; financial_year: string }

function readAll(): Record<string, Remembered> {
  try {
    const raw = localStorage.getItem(STORAGE_KEY)
    if (!raw) return {}
    const parsed = JSON.parse(raw) as unknown
    if (!parsed || typeof parsed !== 'object') return {}
    return parsed as Record<string, Remembered>
  } catch {
    return {}
  }
}

export function rememberedContext(userName: string): Remembered | null {
  const row = readAll()[userName.trim().toLowerCase()]
  if (!row?.profcen_cd || !row.financial_year) return null
  return row
}

export function rememberContext(userName: string, context: Remembered): void {
  const all = readAll()
  all[userName.trim().toLowerCase()] = context
  localStorage.setItem(STORAGE_KEY, JSON.stringify(all))
}

const MODULE_KEY = 'erp.lastModule'

function readModules(): Record<string, string> {
  try {
    const raw = localStorage.getItem(MODULE_KEY)
    if (!raw) return {}
    const parsed = JSON.parse(raw) as unknown
    if (!parsed || typeof parsed !== 'object') return {}
    return parsed as Record<string, string>
  } catch {
    return {}
  }
}

export function rememberedModule(userName: string): string | null {
  const value = readModules()[userName.trim().toLowerCase()]
  return value || null
}

export function rememberModule(userName: string, module: string): void {
  const all = readModules()
  all[userName.trim().toLowerCase()] = module
  localStorage.setItem(MODULE_KEY, JSON.stringify(all))
}
