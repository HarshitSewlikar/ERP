import { Link } from 'react-router'

import type { MenuNode } from '../../lib/api/types'
import { breadcrumbTrail } from './menu'

type Props = { moduleName: string; moduleRoute: string; menus: MenuNode[]; pathname: string }

export function Breadcrumbs({ moduleName, moduleRoute, menus, pathname }: Props) {
  const trail = breadcrumbTrail(menus, moduleRoute, pathname)
  const crumbs = [
    { name: 'Hub', to: '/?stay=1' as string | null },
    { name: moduleName, to: moduleRoute },
    ...trail.map((node) => ({
      name: node.menu_name,
      to: node.children.length > 0 ? `${moduleRoute}#group-${node.menu_id}` : null,
    })),
  ]
  return (
    <nav aria-label="Breadcrumb" className="mb-4 flex flex-wrap items-center gap-1">
      <ol className="flex flex-wrap items-center gap-1 text-sm">
        {crumbs.map((crumb, index) => {
          const last = index === crumbs.length - 1
          return (
            <li key={`${crumb.name}-${index}`} className="flex items-center gap-1">
              {index > 0 && (
                <span className="text-muted-foreground" aria-hidden="true">
                  /
                </span>
              )}
              {last || !crumb.to ? (
                <span
                  className={`inline-flex min-h-6 items-center ${last ? 'text-foreground' : 'text-muted-foreground'}`}
                  aria-current={last ? 'page' : undefined}
                >
                  {crumb.name}
                </span>
              ) : (
                <Link
                  to={crumb.to}
                  className="inline-flex min-h-6 items-center text-muted-foreground hover:text-foreground hover:underline"
                >
                  {crumb.name}
                </Link>
              )}
            </li>
          )
        })}
      </ol>
    </nav>
  )
}
