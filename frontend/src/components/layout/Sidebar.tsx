import { useState } from 'react'
import { NavLink } from 'react-router'

import { ChevronIcon } from '../icons'
import type { MenuNode } from '../../lib/api/types'
import { isBuiltRoute, isBuiltScreen } from '../../lib/screens'
import { containsHref, menuHref } from './menu'
import { MenuMark } from './MenuMark'

type Props = { moduleRoute: string; moduleName?: string; menus: MenuNode[]; pathname: string }

/** The current module's tree (section 4.6). Groups collapse; the open route stays expanded. */
export function Sidebar({ moduleRoute, moduleName, menus, pathname }: Props) {
  return (
    <nav aria-label="Module menu" className="px-3 py-4">
      {moduleName && (
        <div className="mb-3 border-b border-border px-2 pb-3">
          <p className="text-overline text-muted-foreground">Module</p>
          <p className="mt-1 truncate text-sm font-semibold text-foreground">{moduleName}</p>
        </div>
      )}
      <div className="space-y-0.5">
        {menus.map((node) => (
          <Branch
            key={node.menu_id}
            node={node}
            moduleRoute={moduleRoute}
            pathname={pathname}
          />
        ))}
      </div>
    </nav>
  )
}

function Branch({
  node,
  moduleRoute,
  pathname,
}: {
  node: MenuNode
  moduleRoute: string
  pathname: string
}) {
  const href = menuHref(moduleRoute, node)
  const active = href === pathname
  const open = containsHref(node, moduleRoute, pathname)
  const [opened, setOpened] = useState(open)
  const expanded = opened

  if (node.children.length > 0) {
    return (
      <div>
        <button
          type="button"
          className={`flex min-h-10 w-full items-center justify-between rounded-sm px-2 text-left text-sm font-medium focus:outline-none focus-visible:ring-2 focus-visible:ring-primary/30 hover:bg-background ${active ? 'bg-primary/5 text-primary' : 'text-foreground'}`}
          aria-expanded={expanded}
          onClick={() => setOpened((prev) => !prev)}
        >
          {node.menu_name}
          <ChevronIcon open={expanded} className="h-4 w-4 text-muted-foreground" />
        </button>
        {expanded && (
          <div className={`ml-3 border-l border-border pl-2`}>
            {node.children.map((child) => (
              <Branch
                key={child.menu_id}
                node={child}
                moduleRoute={moduleRoute}
                pathname={pathname}
              />
            ))}
          </div>
        )}
      </div>
    )
  }
  const built = isBuiltRoute(href) || isBuiltScreen(node.form_name)
  return (
    <NavLink
      to={href}
      className={`flex min-h-10 flex-col justify-center rounded-sm px-2 text-sm focus:outline-none focus-visible:ring-2 focus-visible:ring-primary/30 ${
        active
          ? 'border-l-2 border-accent bg-primary/5 font-medium text-primary'
          : built
            ? 'text-foreground hover:bg-background'
            : 'text-muted-foreground hover:bg-background hover:text-foreground'
      }`}
      aria-current={active ? 'page' : undefined}
      title={built ? undefined : 'Not built yet'}
    >
      <span className="line-clamp-1">{node.menu_name}</span>
      <MenuMark report={node.is_report} built={built} />
    </NavLink>
  )
}
