import {
  BarChart, Bar, XAxis, YAxis, CartesianGrid,
  Tooltip, Cell, ResponsiveContainer, ReferenceLine,
} from 'recharts'
import type { ShapValue } from '@/types'

interface Props {
  values: ShapValue[]
}

export function ShapChart({ values }: Props) {
  if (!values || values.length === 0) {
    return (
      <p className="text-sm text-muted-foreground text-center py-4">
        No SHAP data available.
      </p>
    )
  }

  // Show top 8 by absolute value
  const data = [...values]
    .sort((a, b) => Math.abs(b.value) - Math.abs(a.value))
    .slice(0, 8)
    .map(v => ({
      skill: v.skill,
      value: Number(v.value.toFixed(3)),
      positive: v.value > 0,
    }))

  const CustomTooltip = ({ active, payload }: { active?: boolean; payload?: { payload: { skill: string; value: number; positive: boolean } }[] }) => {
    if (!active || !payload?.length) return null
    const d = payload[0].payload
    return (
      <div className="rounded-lg border border-border bg-card px-3 py-2 shadow-lg text-sm">
        <p className="font-semibold">{d.skill}</p>
        <p className={d.positive ? 'text-green-600' : 'text-red-500'}>
          {d.positive ? '+' : ''}{d.value.toFixed(3)}
        </p>
        <p className="text-xs text-muted-foreground">
          {d.positive ? '✅ You have this skill' : '❌ Skill gap'}
        </p>
      </div>
    )
  }

  return (
    <ResponsiveContainer width="100%" height={280}>
      <BarChart
        data={data}
        layout="vertical"
        margin={{ top: 0, right: 40, left: 0, bottom: 0 }}
      >
        <CartesianGrid strokeDasharray="3 3" horizontal={false} stroke="hsl(var(--border))" />
        <XAxis
          type="number"
          domain={[-0.25, 0.25]}
          tickFormatter={v => v.toFixed(2)}
          tick={{ fontSize: 11, fill: 'hsl(var(--muted-foreground))' }}
          axisLine={{ stroke: 'hsl(var(--border))' }}
        />
        <YAxis
          type="category"
          dataKey="skill"
          width={90}
          tick={{ fontSize: 11, fill: 'hsl(var(--muted-foreground))' }}
          axisLine={false}
          tickLine={false}
        />
        <Tooltip content={<CustomTooltip />} />
        <ReferenceLine x={0} stroke="hsl(var(--border))" />
        <Bar dataKey="value" radius={[0, 4, 4, 0]}>
          {data.map((entry, i) => (
            <Cell
              key={i}
              fill={entry.positive ? '#16A34A' : '#DC2626'}
              opacity={0.85}
            />
          ))}
        </Bar>
      </BarChart>
    </ResponsiveContainer>
  )
}