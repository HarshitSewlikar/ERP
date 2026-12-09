export function RouteLoading() {
  return (
    <div className="flex min-h-svh items-center justify-center bg-background px-4 text-foreground">
      <div className="w-full max-w-sm rounded-lg border border-border bg-surface p-6 shadow-sm">
        <p className="text-xs font-medium uppercase tracking-wider text-muted-foreground">
          Sanjeevani Mini
        </p>
        <h1 className="mt-2 text-lg font-semibold text-foreground">Loading…</h1>
        <p className="mt-2 text-sm text-muted-foreground">Preparing this page.</p>
      </div>
    </div>
  )
}
