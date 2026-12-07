import type { MenuNode } from '../../lib/api/types'
import { isBuiltRoute, isBuiltScreen } from '../../lib/screens'

function normalisePath(path: string): string {
  const trimmed = path.trim()
  return trimmed === '/' ? '/' : trimmed.replace(/\/+$/, '')
}

export function menuHref(moduleRoute: string, node: MenuNode): string {
  const base = normalisePath(moduleRoute)
  const path = normalisePath(node.route_path)
  const built = isBuiltRoute(path) || isBuiltScreen(node.form_name)

  if (!path || path === '/') return `${base}/menu/${node.menu_id}`
  if (path === base) return built ? path : `${base}/menu/${node.menu_id}`
  if (path.startsWith('/')) {
    if (built || path.startsWith(`${base}/`)) return path
    return `${base}/menu/${node.menu_id}`
  }
  return `${base}/${path}`
}

export function findMenu(
  nodes: MenuNode[],
  predicate: (node: MenuNode) => boolean,
): MenuNode | null {
  for (const node of nodes) {
    if (predicate(node)) return node
    const found = findMenu(node.children, predicate)
    if (found) return found
  }
  return null
}

/** The groups and the screen that lead to this address, for the breadcrumb. */
export function breadcrumbTrail(
  nodes: MenuNode[],
  moduleRoute: string,
  pathname: string,
): MenuNode[] {
  function walk(level: MenuNode[], trail: MenuNode[]): MenuNode[] | null {
    for (const node of level) {
      const next = [...trail, node]
      if (menuHref(moduleRoute, node) === pathname && node.children.length === 0) return next
      const found = walk(node.children, next)
      if (found) return found
    }
    return null
  }
  return walk(nodes, []) ?? []
}

export function containsHref(node: MenuNode, moduleRoute: string, pathname: string): boolean {
  if (menuHref(moduleRoute, node) === pathname) return true
  return node.children.some((child) => containsHref(child, moduleRoute, pathname))
}
