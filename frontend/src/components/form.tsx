import {
  forwardRef,
  useId,
  type ButtonHTMLAttributes,
  type InputHTMLAttributes,
  type ReactNode,
  type SelectHTMLAttributes,
} from 'react'

const baseControl =
  'block w-full rounded-sm border border-border bg-surface px-3 py-2.5 text-sm text-foreground shadow-none outline-none transition-colors ' +
  'focus:border-primary focus:ring-2 focus:ring-primary/15 disabled:cursor-not-allowed disabled:bg-background disabled:text-muted-foreground ' +
  'aria-[invalid=true]:border-destructive aria-[invalid=true]:focus:ring-destructive/15'

const labelClass =
  'mb-1 block text-[11px] font-semibold uppercase tracking-[0.08em] text-muted-foreground'

const messageClass = (error?: boolean) =>
  error ? 'text-xs text-destructive' : 'text-xs text-muted-foreground'

type FieldProps = {
  label: string
  error?: string
  hint?: string
  required?: boolean
  children: (ids: FieldIds) => ReactNode
}
type FieldIds = { id: string; describedBy: string | undefined; invalid: boolean }

function Field({ label, error, hint, required, children }: FieldProps) {
  const id = useId()
  const messageId = `${id}-message`
  const message = error ?? hint
  return (
    <div className="space-y-1">
      <label htmlFor={id} className={labelClass}>
        {label}
        {required && <span className="text-destructive ml-0.5">*</span>}
      </label>
      {children({ id, describedBy: message ? messageId : undefined, invalid: Boolean(error) })}
      {message && (
        <p id={messageId} className={messageClass(Boolean(error))}>
          {message}
        </p>
      )}
    </div>
  )
}

type TextFieldProps = InputHTMLAttributes<HTMLInputElement> & {
  label: string
  error?: string
  hint?: string
  required?: boolean
}

export const TextField = forwardRef<HTMLInputElement, TextFieldProps>(function TextField(
  { label, error, hint, required, ...input },
  ref,
) {
  return (
    <Field label={label} error={error} hint={hint} required={required}>
      {({ id, describedBy, invalid }) => (
        <input
          ref={ref}
          id={id}
          aria-describedby={describedBy}
          aria-invalid={invalid}
          className={baseControl}
          {...input}
        />
      )}
    </Field>
  )
})

type SelectFieldProps = SelectHTMLAttributes<HTMLSelectElement> & {
  label: string
  error?: string
  hint?: string
  required?: boolean
  options: { value: string; label: string }[]
}

export const SelectField = forwardRef<HTMLSelectElement, SelectFieldProps>(function SelectField(
  { label, error, options, required, ...select },
  ref,
) {
  return (
    <Field label={label} error={error} hint={undefined} required={required}>
      {({ id, describedBy, invalid }) => (
        <select
          ref={ref}
          id={id}
          aria-describedby={describedBy}
          aria-invalid={invalid}
          className={baseControl}
          {...select}
        >
          {options.map((option) => (
            <option key={option.value} value={option.value}>
              {option.label}
            </option>
          ))}
        </select>
      )}
    </Field>
  )
})

export function ReadOnlyField({ label, value }: { label: string; value: string }) {
  return (
    <Field label={label}>
      {({ id }) => (
        <input
          id={id}
          value={value}
          readOnly
          className={`${baseControl} cursor-not-allowed bg-background`}
        />
      )}
    </Field>
  )
}

type ButtonProps = ButtonHTMLAttributes<HTMLButtonElement> & {
  variant?: 'primary' | 'secondary' | 'ghost' | 'destructive'
  size?: 'sm' | 'md' | 'lg'
  loading?: boolean
}

const variantStyles: Record<string, string> = {
  primary:
    'border border-primary bg-primary text-primary-foreground hover:bg-primary-dark disabled:bg-primary/60',
  secondary:
    'border border-border bg-surface text-foreground hover:bg-background hover:border-primary/30',
  ghost:
    'border border-transparent text-muted-foreground hover:bg-background hover:text-foreground',
  destructive:
    'border border-destructive bg-destructive text-destructive-foreground hover:bg-destructive/90 disabled:bg-destructive/60',
}

const sizeStyles: Record<string, string> = {
  sm: 'h-9 px-3 text-sm',
  md: 'h-10 px-4 text-sm font-medium',
  lg: 'h-11 px-5 text-sm font-medium',
}

export function Button({
  variant = 'primary',
  size = 'md',
  loading = false,
  className = '',
  disabled,
  children,
  ...button
}: ButtonProps) {
  const look = variantStyles[variant]
  const pad = sizeStyles[size]
  return (
    <button
      className={`inline-flex items-center justify-center gap-2 rounded-sm transition-colors focus:outline-none focus-visible:ring-2 focus-visible:ring-primary/30 focus-visible:ring-offset-2 focus-visible:ring-offset-background disabled:cursor-not-allowed disabled:opacity-50 ${pad} ${look} ${className}`}
      {...button}
      disabled={loading || disabled}
    >
      {loading && (
        <span
          className="h-4 w-4 animate-spin rounded-full border-2 border-current border-t-transparent"
          aria-hidden="true"
        />
      )}
      {children}
    </button>
  )
}

export function Busy({ children }: { children: ReactNode }) {
  return (
    <p
      className="flex min-h-10 items-center gap-2 rounded-sm border border-border bg-surface px-3 py-2 text-sm text-muted-foreground"
      role="status"
      aria-busy="true"
    >
      <span
        className="h-3.5 w-3.5 animate-spin rounded-full border-2 border-current border-t-transparent"
        aria-hidden="true"
      />
      {children}
    </p>
  )
}

export function StatusMark({ value }: { value: string }) {
  const key = value.trim().toLowerCase()
  const locked =
    key === 'locked' || key === 'inactive' || key === 'off' || key === 'n' || key === 'no'
  const on = key === 'y' || key === 'yes' || key === 'active' || key === 'on'
  const tone = locked
    ? 'border-destructive/20 bg-destructive/5 text-destructive'
    : on
      ? 'border-success/20 bg-success/10 text-success'
      : 'border-border bg-background text-muted-foreground'
  return (
    <span
      className={`inline-flex items-center rounded-sm border px-2 py-0.5 text-[11px] font-semibold uppercase tracking-[0.04em] ${tone}`}
    >
      {value}
    </span>
  )
}

export function Status({ children }: { children: ReactNode }) {
  return (
    <p
      role="status"
      className="rounded-sm border border-primary/20 bg-primary/5 px-3 py-2 text-sm text-primary"
    >
      {children}
    </p>
  )
}

export function Alert({ children }: { children: ReactNode }) {
  return (
    <div
      role="alert"
      className="rounded-sm border border-destructive/20 bg-destructive/5 px-3 py-2 text-sm text-destructive"
    >
      {children}
    </div>
  )
}
