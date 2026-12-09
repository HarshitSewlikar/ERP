import { useEffect, useState } from 'react'
import { RouterProvider } from 'react-router'

import { router } from './router'
import { restoreSession, startSessionKeeper } from '../lib/auth/keeper'

export function AppShellGate() {
  const [ready, setReady] = useState(false)

  useEffect(() => {
    let cancelled = false
    let stopKeeper: (() => void) | undefined
    let timer: ReturnType<typeof setTimeout> | undefined
    const timeout = new Promise<void>((resolve) => {
      timer = setTimeout(resolve, 4000)
    })
    void (async () => {
      try {
        await Promise.race([restoreSession(), timeout])
      } finally {
        if (timer !== undefined) clearTimeout(timer)
        if (!cancelled) {
          stopKeeper = startSessionKeeper()
          setReady(true)
        }
      }
    })()
    return () => {
      cancelled = true
      if (timer !== undefined) clearTimeout(timer)
      stopKeeper?.()
    }
  }, [])

  if (!ready) {
    return (
      <div className="flex min-h-svh items-center justify-center bg-background px-4 text-foreground">
        <div className="w-full max-w-sm rounded-lg border border-border bg-surface p-6 shadow-sm">
          <p className="text-xs font-medium uppercase tracking-wider text-muted-foreground">
            Sanjeevani Mini
          </p>
          <h1 className="mt-2 text-lg font-semibold text-foreground">Loading workspace</h1>
          <p className="mt-2 text-sm text-muted-foreground">Restoring your session…</p>
        </div>
      </div>
    )
  }

  return <RouterProvider router={router} />
}
