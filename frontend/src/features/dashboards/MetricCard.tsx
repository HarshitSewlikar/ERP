import type { ReactNode } from 'react'
import { Link } from 'react-router'

const card = 'rounded-md border border-l-2 border-border border-l-primary/50 bg-surface p-4'

export function MetricCard({
  label,
  value,
  detail,
  href,
}: {
  label: string
  value: ReactNode
  detail?: ReactNode
  href?: string
}) {
  const body = (
    <>
      <p className="text-overline text-muted-foreground">{label}</p>
      <p className="numeric-lg mt-1.5 text-foreground">{value}</p>
      {detail && <p className="mt-1 text-caption text-muted-foreground">{detail}</p>}
    </>
  )
  if (!href) return <article className={card}>{body}</article>
  return (
    <Link
      to={href}
      className={`${card} block transition-colors hover:border-accent/50 hover:border-l-accent`}
    >
      {body}
    </Link>
  )
}
