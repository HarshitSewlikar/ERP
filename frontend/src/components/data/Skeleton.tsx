type SkeletonProps = {
  className?: string
}

/** A subtle loading placeholder that respects prefers-reduced-motion. */
export function Skeleton({ className }: SkeletonProps) {
  return (
    <div className={`animate-pulse rounded-sm bg-surface-muted ${className ?? ''}`} />
  )
}

/** A line of skeleton text. */
export function SkeletonLine({ className }: { className?: string }) {
  return (
    <div className={`h-4 rounded-sm bg-surface-muted ${className ?? ''}`} />
  )
}
