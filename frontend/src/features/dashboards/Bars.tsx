import { useMemo } from 'react'
import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'

function shortLabel(label: string): string {
  const dated = /^(\d{4})-(\d{2})-(\d{2})/.exec(label)
  if (dated) return `${dated[3]}/${dated[2]}`
  return label.length > 14 ? `${label.slice(0, 12)}…` : label
}

const axis = { fontSize: 11, fill: 'rgb(var(--color-muted-foreground))' }
const tooltip = {
  background: 'rgb(var(--color-surface))',
  border: '1px solid rgb(var(--color-border))',
  borderRadius: 6,
  color: 'rgb(var(--color-foreground))',
  fontSize: 12,
  boxShadow: '0 16px 32px -8px rgb(16 24 32 / 0.18)',
}

export function Bars({
  label,
  series,
}: {
  label: string
  series: { label: string; value: number }[]
}) {
  const data = useMemo(
    () =>
      series.map((point) => ({
        name: shortLabel(point.label),
        full: point.label,
        value: point.value,
      })),
    [series],
  )
  if (data.length === 0) {
    return (
      <div className="w-full min-w-0 rounded-md border border-border bg-surface p-4">
        <p className="text-sm text-muted-foreground">No data available.</p>
      </div>
    )
  }
  return (
    <div className="w-full min-w-0 space-y-3 text-foreground">
      <div className="h-64" role="img" aria-label={label}>
        <ResponsiveContainer width="100%" height="100%">
          <BarChart data={data} margin={{ top: 8, right: 4, bottom: 0, left: 0 }}>
            <CartesianGrid vertical={false} stroke="rgb(var(--color-border))" strokeOpacity={0.6} />
            <XAxis
              dataKey="name"
              tick={axis}
              tickLine={false}
              axisLine={false}
              interval="preserveStartEnd"
              height={32}
            />
            <YAxis tick={axis} tickLine={false} axisLine={false} width={48} />
            <Tooltip
              cursor={{ fill: 'rgb(var(--color-primary) / 0.05)' }}
              contentStyle={tooltip}
              labelStyle={{ color: 'rgb(var(--color-muted-foreground))', marginBottom: 4 }}
              labelFormatter={(_label, payload) => String(payload?.[0]?.payload?.full ?? _label)}
            />
            <Bar
              dataKey="value"
              fill="rgb(var(--color-accent))"
              radius={[2, 2, 0, 0]}
              maxBarSize={36}
            />
          </BarChart>
        </ResponsiveContainer>
      </div>
    </div>
  )
}
