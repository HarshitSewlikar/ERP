/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{ts,tsx}'],
  darkMode: 'class',
  theme: {
    extend: {
      colors: {
        primary: {
          DEFAULT: 'rgb(var(--color-primary) / <alpha-value>)',
          foreground: 'rgb(var(--color-primary-foreground) / <alpha-value>)',
          dark: 'rgb(var(--color-primary-dark) / <alpha-value>)',
        },
        surface: {
          DEFAULT: 'rgb(var(--color-surface) / <alpha-value>)',
          foreground: 'rgb(var(--color-surface-foreground) / <alpha-value>)',
          muted: 'rgb(var(--color-surface-muted) / <alpha-value>)',
        },
        background: 'rgb(var(--color-background) / <alpha-value>)',
        foreground: 'rgb(var(--color-foreground) / <alpha-value>)',
        border: 'rgb(var(--color-border) / <alpha-value>)',
        muted: {
          foreground: 'rgb(var(--color-muted-foreground) / <alpha-value>)',
        },
        accent: {
          DEFAULT: 'rgb(var(--color-accent) / <alpha-value>)',
          foreground: 'rgb(var(--color-accent-foreground) / <alpha-value>)',
        },
        destructive: {
          DEFAULT: 'rgb(var(--color-destructive) / <alpha-value>)',
          foreground: 'rgb(var(--color-destructive-foreground) / <alpha-value>)',
        },
        success: 'rgb(var(--color-success) / <alpha-value>)',
        warning: 'rgb(var(--color-warning) / <alpha-value>)',
        info: 'rgb(var(--color-primary) / <alpha-value>)',
        ink: '#101820',
        paper: '#F5F2EA',
      },
      spacing: {
        1: '4px',
        2: '8px',
        3: '12px',
        4: '16px',
        5: '20px',
        6: '24px',
        8: '32px',
        10: '40px',
        12: '48px',
      },
      borderRadius: {
        sm: '4px',
        md: '6px',
        lg: '8px',
      },
      fontFamily: {
        sans: ['"IBM Plex Sans"', 'system-ui', '-apple-system', 'BlinkMacSystemFont', 'Segoe UI', 'Roboto', 'sans-serif'],
        mono: ['"IBM Plex Mono"', 'ui-monospace', 'SF Mono', 'Consolas', 'monospace'],
      },
      fontSize: {
        overline: ['11px', { lineHeight: '1.4', letterSpacing: '0.08em', fontWeight: '600' }],
        caption: ['12px', { lineHeight: '1.5', fontWeight: '400' }],
        body: ['14px', { lineHeight: '1.5', fontWeight: '400' }],
        h3: ['14px', { lineHeight: '1.25', fontWeight: '600' }],
        h2: ['16px', { lineHeight: '1.25', fontWeight: '600' }],
        h1: ['24px', { lineHeight: '1.2', fontWeight: '600', letterSpacing: '-0.01em' }],
        numeric: ['14px', { lineHeight: '1.2', fontWeight: '500', fontVariantNumeric: 'tabular-nums' }],
        'numeric-lg': ['28px', { lineHeight: '1.1', fontWeight: '600', fontVariantNumeric: 'tabular-nums' }],
      },
      boxShadow: {
        sm: '0 1px 2px 0 rgb(16 24 32 / 0.04)',
        overlay: '0 16px 32px -8px rgb(16 24 32 / 0.18), 0 4px 8px -4px rgb(16 24 32 / 0.08)',
      },
    },
  },
  plugins: [],
}
