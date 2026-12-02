export function showNumber(value: number, format?: string): string {
  if (format === 'money') {
    return value.toLocaleString('en-IN', { maximumFractionDigits: 2 })
  }
  return String(value)
}
