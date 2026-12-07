import { useContext } from 'react'

import { ToastContext, type ToastContextType } from './Toast'

/** Access the toast notification system from any component. */
export function useToast(): ToastContextType {
  const ctx = useContext(ToastContext)
  if (!ctx) throw new Error('useToast must be used within a ToastProvider')
  return ctx
}
