import type { ReactNode } from 'react'
import { Link } from 'react-router'

import { ThemeToggle } from '../../app/theme'

export function PublicFrame({
  title,
  showSignIn = true,
  children,
}: {
  title: string
  showSignIn?: boolean
  children: ReactNode
}) {
  const monogram = title
    .split(/\s+/)
    .map((part) => part[0])
    .join('')
    .slice(0, 2)
    .toUpperCase()

  return (
    <div className="min-h-screen bg-background">
      <header className="border-b border-border bg-surface">
        <div className="mx-auto flex min-h-14 max-w-6xl items-center justify-between gap-3 px-4">
          <div className="flex items-center gap-2.5">
            <span className="flex h-8 w-8 items-center justify-center rounded-sm bg-primary font-mono text-[11px] font-semibold text-primary-foreground">
              {monogram}
            </span>
            <div>
              <h1 className="text-sm font-semibold tracking-tight text-foreground">{title}</h1>
              <p className="text-[10px] font-semibold uppercase tracking-[0.1em] text-muted-foreground">
                ERP workspace
              </p>
            </div>
          </div>
          <div className="flex items-center gap-2">
            {showSignIn && (
              <Link
                to="/login"
                className="inline-flex h-9 items-center rounded-sm border border-border bg-background px-3 text-sm font-medium text-foreground transition-colors hover:border-primary/30 hover:bg-primary/5"
              >
                Sign in
              </Link>
            )}
            <ThemeToggle />
          </div>
        </div>
      </header>
      <div className="mx-auto max-w-6xl px-4 py-8">{children}</div>
    </div>
  )
}
