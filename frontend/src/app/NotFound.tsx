import { Link } from 'react-router'

import { EmptyState } from '../components/data/EmptyState'
import { PublicFrame } from '../components/layout/PublicFrame'

export function NotFound() {
  return (
    <PublicFrame title="Sanjeevani Mini">
      <EmptyState>
        <p className="text-base font-medium text-foreground">This page does not exist</p>
        <Link
          to="/"
          className="inline-flex min-h-6 items-center text-primary underline hover:underline"
        >
          Back to the start page
        </Link>
      </EmptyState>
    </PublicFrame>
  )
}
