import type { FinancialYearChoice } from '../../lib/api/types'

/** "04/2026" -> "2026-27"; anything unexpected is shown as the server sent it. */
export function yearLabel(year: FinancialYearChoice): string {
  const match = /^\d{2}\/(\d{4})$/.exec(year.from_date)
  if (!match) return year.display_value
  const start = Number(match[1])
  return `${start}-${String((start + 1) % 100).padStart(2, '0')} (${year.display_value})`
}
