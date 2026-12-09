import { useEffect, useRef, useState, type ReactNode } from 'react'
import { useNavigate } from 'react-router'

import { useMyModules } from '../../features/hub/api'
import type { MenuNode } from '../../lib/api/types'
import { MenuIcon } from '../icons'
import { Header } from './Header'
import { Sidebar } from './Sidebar'

type Props = {
  moduleRoute?: string
  moduleName?: string
  menus?: MenuNode[]
  pathname?: string
  children: ReactNode
}

export function AppShell({ moduleRoute, moduleName, menus, pathname, children }: Props) {
  const modules = useMyModules()
  const navigate = useNavigate()
  const [openedAt, setOpenedAt] = useState<string | null>(null)
  const showMenu = Boolean(moduleRoute && menus && pathname)
  const menuOpen = openedAt !== null && openedAt === pathname
  const drawer = useRef<HTMLDivElement>(null)

  useEffect(() => {
    if (!menuOpen) return
    const node = drawer.current
    const previous = document.activeElement instanceof HTMLElement ? document.activeElement : null
    node?.querySelector<HTMLElement>('a, button')?.focus()
    const onKey = (event: KeyboardEvent) => {
      if (event.key === 'Escape') {
        setOpenedAt(null)
        return
      }
      if (event.key !== 'Tab' || !node) return
      const items = [...node.querySelectorAll<HTMLElement>('a, button')].filter(
        (item) => !item.hasAttribute('disabled'),
      )
      if (items.length === 0) return
      const first = items[0]
      const last = items[items.length - 1]
      if (event.shiftKey && document.activeElement === first) {
        event.preventDefault()
        last.focus()
      } else if (!event.shiftKey && document.activeElement === last) {
        event.preventDefault()
        first.focus()
      }
    }
    document.addEventListener('keydown', onKey)
    return () => {
      document.removeEventListener('keydown', onKey)
      previous?.focus()
    }
  }, [menuOpen])

  return (
    <div className="min-h-screen bg-background">
      <a href="#main" className="sr-only-focusable">
        Skip to content
      </a>
      <Header
        modules={modules.data ?? []}
        onSignedOut={() => navigate('/login', { replace: true })}
      />
      <div className="flex w-full">
        {showMenu && (
          <aside className="hidden w-60 shrink-0 border-r border-border bg-surface md:block">
            <Sidebar
              moduleRoute={moduleRoute!}
              moduleName={moduleName}
              menus={menus!}
              pathname={pathname!}
            />
          </aside>
        )}
        <div className="min-w-0 flex-1">
          {showMenu && (
            <div className="border-b border-border px-4 py-2 md:hidden">
              <button
                type="button"
                className="inline-flex h-9 items-center gap-2 rounded-sm border border-border bg-surface px-3 text-sm font-medium focus:outline-none focus-visible:ring-2 focus-visible:ring-primary/30"
                aria-expanded={menuOpen}
                aria-controls="module-menu-drawer"
                onClick={() => setOpenedAt(pathname ?? null)}
              >
                <MenuIcon />
                Menu
              </button>
            </div>
          )}
          <main id="main" className="min-w-0 flex-1 px-4 py-6">
            {children}
          </main>
        </div>
      </div>
      {showMenu && menuOpen && (
        <div ref={drawer} id="module-menu-drawer" className="fixed inset-0 z-30 flex md:hidden">
          <aside className="h-full w-72 max-w-[85vw] overflow-auto bg-surface shadow-overlay">
            <Sidebar
              moduleRoute={moduleRoute!}
              moduleName={moduleName}
              menus={menus!}
              pathname={pathname!}
            />
          </aside>
          <button
            type="button"
            className="min-w-0 flex-1 bg-black/40"
            aria-label="Close menu"
            onClick={() => setOpenedAt(null)}
          />
        </div>
      )}
    </div>
  )
}
