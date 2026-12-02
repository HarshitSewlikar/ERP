import { useState } from 'react'
import { NavLink } from 'react-router'

import type { MenuNode } from '../../lib/api/types'
import { containsHref, menuHref } from './menu'

type Props = { moduleRoute: string; menus: MenuNode[]; pathname: string }
type BranchProps = { node: MenuNode; moduleRoute: string; pathname: string }

/** The current module's tree (section 4.6). Groups collapse; the open route stays expanded. */
export function Sidebar({ moduleRoute, menus, pathname }: Props) {
  return (
    <nav aria-label="Module menu" className="space-y-1 px-3 py-4">
      {menus.map((node) => (
        <Branch key={node.menu_id} node={node} moduleRoute={moduleRoute} pathname={pathname} />
      ))}
    </nav>
  )
}

function Branch({ node, moduleRoute, pathname }: BranchProps) {
  const href = menuHref(moduleRoute, node)
  const active = href === pathname
  const open = containsHref(node, moduleRoute, pathname)
  const [opened, setOpened] = useState(false)
  const expanded = open || opened
  if (node.children.length > 0) {
    return (
      <div>
        <button
          type="button"
          className="flex w-full items-center justify-between rounded-md px-2 py-1.5 text-left text-sm font-medium hover:bg-stone-100 dark:hover:bg-stone-800"
          aria-expanded={expanded}
          onClick={() => setOpened((value) => !value)}
        >
          {node.menu_name}
          <span className="text-xs text-stone-400">{expanded ? '−' : '+'}</span>
        </button>
        {expanded && (
          <div className="ml-3 border-l border-stone-200 pl-2 dark:border-stone-700">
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
  return (
    <NavLink
      to={href}
      className={`flex items-center justify-between rounded-md px-2 py-1.5 text-sm ${
        active ? 'bg-teal-700 text-white' : 'hover:bg-stone-100 dark:hover:bg-stone-800'
      }`}
      aria-current={active ? 'page' : undefined}
    >
      <span>{node.menu_name}</span>
      {node.is_report && (
        <span className="text-[10px] uppercase tracking-wide opacity-70">Report</span>
      )}
    </NavLink>
  )
}
