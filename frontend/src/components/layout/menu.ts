import type { MenuNode } from '../../lib/api/types'

export function menuHref(moduleRoute: string, node: MenuNode): string {
  if (node.route_path.startsWith('/')) return node.route_path
  return `${moduleRoute}/menu/${node.menu_id}`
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
