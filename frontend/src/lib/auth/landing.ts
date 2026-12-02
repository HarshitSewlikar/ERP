/**
 * Where a signed-in user lands (section 4.8): the requested address when they may open that module,
 * otherwise their only module, otherwise the hub.
 */
export function landingPath(moduleRoutes: string[], next: string): string {
  const allowed = moduleRoutes.some((route) => next === route || next.startsWith(`${route}/`))
  if (next.startsWith('/') && next !== '/' && allowed) return next
  if (moduleRoutes.length === 1) return moduleRoutes[0]
  return '/'
}
