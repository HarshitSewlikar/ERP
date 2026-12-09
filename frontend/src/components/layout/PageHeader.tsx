import type { ReactNode } from 'react'

export function PageHeader({
  title,
  kicker,
  description,
  actions,
}: {
  title: string
  kicker?: string
  description?: string
  actions?: ReactNode
}) {
  return (
    <div className="flex flex-wrap items-end justify-between gap-3 border-b border-border pb-3">
      <div className="min-w-0">
        {kicker && <p className="text-overline text-muted-foreground">{kicker}</p>}
        <h1 className="text-h1 text-foreground">{title}</h1>
        {description && (
          <p className="mt-1 max-w-3xl text-sm text-muted-foreground">{description}</p>
        )}
      </div>
      {actions && <div className="flex flex-wrap items-center gap-2">{actions}</div>}
    </div>
  )
}
