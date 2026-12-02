import type { ReactNode } from 'react'
import { useNavigate } from 'react-router'

import { useMyModules } from '../../features/hub/api'
import { Header } from './Header'
import { Sidebar } from './Sidebar'
import type { MenuNode } from '../../lib/api/types'

type Props = {
  moduleRoute?: string
  menus?: MenuNode[]
  pathname?: string
  children: ReactNode
}

export function AppShell({ moduleRoute, menus, pathname, children }: Props) {
  const modules = useMyModules()
  const navigate = useNavigate()
  return (
    <div className="min-h-screen">
      <Header
        modules={modules.data ?? []}
        onSignedOut={() => navigate('/login', { replace: true })}
      />
      <div className="mx-auto flex max-w-6xl">
        {moduleRoute && menus && pathname && (
          <aside className="hidden w-64 shrink-0 border-r border-stone-200 bg-white dark:border-stone-800 dark:bg-stone-900 md:block">
            <Sidebar moduleRoute={moduleRoute} menus={menus} pathname={pathname} />
          </aside>
        )}
        <main className="min-w-0 flex-1 px-4 py-6">{children}</main>
      </div>
    </div>
  )
}
