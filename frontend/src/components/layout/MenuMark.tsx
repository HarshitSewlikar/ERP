export function MenuMark({
  report,
  built,
  className = '',
}: {
  report: boolean
  built?: boolean
  className?: string
}) {
  if (!report && built) return null
  return (
    <span
      className={`inline-flex w-fit items-center rounded-sm border px-1.5 py-0.5 text-[10px] font-semibold uppercase tracking-[0.06em] ${report ? 'border-primary/20 bg-primary/5 text-primary' : 'border-border bg-background text-muted-foreground'} ${className}`}
    >
      {report ? 'Report' : 'Soon'}
    </span>
  )
}
