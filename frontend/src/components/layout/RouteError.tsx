import { Link } from 'react-router'

import { Alert, Button } from '../form'
import { PublicFrame } from './PublicFrame'

export function RouteError() {
  return (
    <PublicFrame title="Sanjeevani Mini" showSignIn={false}>
      <div className="mx-auto max-w-md space-y-3">
        <h2 className="text-lg font-semibold text-foreground">This page could not be loaded</h2>
        <Alert>This page could not be loaded. Reload it or return to the start page.</Alert>
        <div className="flex flex-wrap items-center gap-3">
          <Button type="button" variant="secondary" onClick={() => window.location.reload()}>
            Reload
          </Button>
          <Link
            to="/"
            className="inline-flex min-h-6 items-center text-primary underline hover:underline"
          >
            Back to the start page
          </Link>
        </div>
      </div>
    </PublicFrame>
  )
}
