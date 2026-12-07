import type { ReactNode } from 'react'

export function EmptyState({ children }: { children: ReactNode }) {
  return (
    <div className="flex flex-col items-center justify-center gap-2 rounded-md border border-dashed border-border bg-surface-muted/50 p-6 text-center text-sm text-muted-foreground">
      {children}
    </div>
  )
}
