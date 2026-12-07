import { CloseIcon } from '../icons'
import { createContext, useCallback, useRef, useState, type ReactNode } from 'react'

type ToastVariant = 'default' | 'destructive' | 'success'

type Toast = {
  id: string
  variant: ToastVariant
  message: string
  duration?: number
}

export type ToastContextType = {
  toast: (message: string, variant?: ToastVariant, duration?: number) => void
  dismiss: (id: string) => void
}

const ToastContext = createContext<ToastContextType | null>(null)

export function ToastProvider({ children }: { children: ReactNode }) {
  const [toasts, setToasts] = useState<Toast[]>([])
  const idRef = useRef(0)

  const toast = useCallback(
    (message: string, variant: ToastVariant = 'default', duration = 4000) => {
      const toastId = String(++idRef.current)
      const newToast: Toast = { id: toastId, variant, message, duration }
      setToasts((prev) => [...prev, newToast])
      if (duration > 0) {
        setTimeout(() => {
          setToasts((prev) => prev.filter((t) => t.id !== toastId))
        }, duration)
      }
      return toastId
    },
    [],
  )

  const dismiss = useCallback((toastId: string) => {
    setToasts((prev) => prev.filter((t) => t.id !== toastId))
  }, [])

  return (
    <ToastContext.Provider value={{ toast, dismiss }}>
      {children}
      <ToastList toasts={toasts} onDismiss={dismiss} />
    </ToastContext.Provider>
  )
}

function ToastList({ toasts, onDismiss }: { toasts: Toast[]; onDismiss: (id: string) => void }) {
  if (toasts.length === 0) return null
  return (
    <div className="fixed top-4 right-4 z-50 flex flex-col gap-2 pointer-events-none">
      {toasts.map((t) => (
        <ToastItem key={t.id} toast={t} onDismiss={onDismiss} />
      ))}
    </div>
  )
}

function ToastItem({ toast, onDismiss }: { toast: Toast; onDismiss: (id: string) => void }) {
  const variants: Record<ToastVariant, string> = {
    default: 'border-border bg-surface text-foreground',
    destructive: 'border-destructive/20 bg-destructive/5 text-destructive',
    success: 'border-success/20 bg-success/10 text-success',
  }
  return (
    <div
      role="status"
      aria-live="polite"
      className={`pointer-events-auto flex items-center gap-2 rounded-md border px-3 py-2 text-sm shadow-overlay transition-all duration-200 ${variants[toast.variant]}`}
    >
      <span className="font-medium">{toast.message}</span>
      <button
        type="button"
        onClick={() => onDismiss(toast.id)}
        className="ml-auto inline-flex h-5 w-5 items-center justify-center rounded-sm text-muted-foreground hover:text-foreground focus:outline-none focus-visible:ring-2 focus-visible:ring-accent"
        aria-label="Dismiss"
      >
        <CloseIcon />
      </button>
    </div>
  )
}

export { ToastContext }
