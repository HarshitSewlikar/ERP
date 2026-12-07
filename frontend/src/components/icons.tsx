import type { ReactNode } from 'react'

type IconProps = { className?: string }

function Svg({ className, children }: IconProps & { children: ReactNode }) {
  return (
    <svg
      viewBox="0 0 24 24"
      className={className ?? 'h-4 w-4'}
      fill="none"
      stroke="currentColor"
      strokeWidth="1.75"
      strokeLinecap="round"
      strokeLinejoin="round"
      aria-hidden="true"
    >
      {children}
    </svg>
  )
}

export function ChevronIcon({ className, open }: IconProps & { open?: boolean }) {
  return (
    <Svg className={`${className ?? 'h-4 w-4'} ${open ? 'rotate-180' : ''}`}>
      <path d="M9 6l6 6-6 6" />
    </Svg>
  )
}

export function MenuIcon({ className }: IconProps) {
  return (
    <Svg className={className}>
      <path d="M4 7h16M4 12h16M4 17h16" />
    </Svg>
  )
}

export function SunIcon({ className }: IconProps) {
  return (
    <Svg className={className}>
      <circle cx="12" cy="12" r="3.5" />
      <path d="M12 3v2M12 19v2M3 12h2M19 12h2M5.6 5.6l1.4 1.4M17 17l1.4 1.4M18.4 5.6 17 7M7 17l-1.4 1.4" />
    </Svg>
  )
}

export function MoonIcon({ className }: IconProps) {
  return (
    <Svg className={className}>
      <path d="M16 3.5A8 8 0 1 0 20.5 14 6.5 6.5 0 0 1 16 3.5z" />
    </Svg>
  )
}

export function CloseIcon({ className }: IconProps) {
  return (
    <Svg className={className}>
      <path d="M6 6l12 12M18 6 6 18" />
    </Svg>
  )
}

function Box({ className, children }: IconProps & { children: ReactNode }) {
  return (
    <svg
      viewBox="0 0 24 24"
      className={className ?? 'h-5 w-5'}
      fill="none"
      stroke="currentColor"
      strokeWidth="1.75"
      strokeLinecap="round"
      strokeLinejoin="round"
      aria-hidden="true"
    >
      {children}
    </svg>
  )
}

const GLYPHS: Record<string, (className?: string) => ReactNode> = {
  materials: (className) => (
    <Box className={className}>
      <path d="M4 8h16v10H4zM8 8V6h8v2" />
    </Box>
  ),
  sales: (className) => (
    <Box className={className}>
      <path d="M5 7h14l-1 12H6L5 7zM9 7a3 3 0 0 1 6 0" />
    </Box>
  ),
  admin: (className) => (
    <Box className={className}>
      <circle cx="12" cy="9" r="3" />
      <path d="M6 19c1.2-2.5 3.2-3.5 6-3.5s4.8 1 6 3.5" />
    </Box>
  ),
  mis: (className) => (
    <Box className={className}>
      <path d="M5 19V9M10 19V5M15 19v-7M20 19V8" />
    </Box>
  ),
  dashboard: (className) => (
    <Box className={className}>
      <rect x="4" y="4" width="7" height="7" rx="1" />
      <rect x="13" y="4" width="7" height="4" rx="1" />
      <rect x="13" y="10" width="7" height="10" rx="1" />
      <rect x="4" y="13" width="7" height="7" rx="1" />
    </Box>
  ),
  payroll: (className) => (
    <Box className={className}>
      <rect x="5" y="6" width="14" height="12" rx="1" />
      <path d="M8 6V5h8v1M8 12h8" />
    </Box>
  ),
  ppc: (className) => (
    <Box className={className}>
      <rect x="5" y="5" width="14" height="14" rx="1" />
      <path d="M8 9h8M8 12h5M8 15h6" />
    </Box>
  ),
  finance: (className) => (
    <Box className={className}>
      <circle cx="12" cy="12" r="7" />
      <path d="M12 8v8M9.5 10.5c.6-.8 1.4-1.2 2.5-1.2 1.4 0 2.2.7 2.2 1.7S13.4 13 12 13s-2.7.6-2.7 1.7.9 1.8 2.5 1.8c1 0 1.8-.3 2.4-1" />
    </Box>
  ),
  'finance management': (className) => GLYPHS.finance(className),
  security: (className) => (
    <Box className={className}>
      <path d="M12 4l7 3v5c0 4-3 6.5-7 8-4-1.5-7-4-7-8V7l7-3z" />
    </Box>
  ),
  tpm: (className) => (
    <Box className={className}>
      <circle cx="12" cy="12" r="3" />
      <path d="M12 4v2M12 18v2M4 12h2M18 12h2M6.3 6.3l1.4 1.4M16.3 16.3l1.4 1.4M17.7 6.3l-1.4 1.4M7.7 16.3l-1.4 1.4" />
    </Box>
  ),
  calibration: (className) => (
    <Box className={className}>
      <circle cx="12" cy="13" r="6" />
      <path d="M12 13l3-3M10 4h4" />
    </Box>
  ),
}

export function ModuleIcon({ module, className }: { module: string; className?: string }) {
  const draw = GLYPHS[module.toLowerCase()]
  if (draw) return draw(className)
  return (
    <Box className={className}>
      <rect x="5" y="5" width="14" height="14" rx="2" />
    </Box>
  )
}
