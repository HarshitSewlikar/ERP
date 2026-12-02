import { Link } from 'react-router'

import type { MenuNode } from '../../lib/api/types'
import { breadcrumbTrail } from './menu'

type Props = { moduleName: string; moduleRoute: string; menus: MenuNode[]; pathname: string }

export function Breadcrumbs({ moduleName, moduleRoute, menus, pathname }: Props) {
  const trail = breadcrumbTrail(menus, moduleRoute, pathname)
  const crumbs = [
    { name: 'Hub', to: '/' as string | null },
    { name: moduleName, to: moduleRoute },
    ...trail.map((node) => ({ name: node.menu_name, to: null as string | null })),
  ]
  return (
    <nav aria-label="Breadcrumb" className="mb-4 text-sm text-stone-500">
      <ol className="flex flex-wrap items-center gap-1">
        {crumbs.map((crumb, index) => {
          const last = index === crumbs.length - 1
          return (
            <li key={`${crumb.name}-${index}`} className="flex items-center gap-1">
              {index > 0 && <span aria-hidden="true">/</span>}
              {last || !crumb.to ? (
                <span className={last ? 'text-stone-800 dark:text-stone-200' : undefined}>
                  {crumb.name}
                </span>
              ) : (
                <Link to={crumb.to} className="hover:underline">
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
