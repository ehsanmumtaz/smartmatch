import { cn } from '@/lib/utils'

interface ShapValue {
  skill:     string
  value:     number
  has_skill: boolean
}

interface Props {
  values:    ShapValue[]
  max?:      number
  animated?: boolean
}

export function ShapBar({ values, max = 3, animated = true }: Props) {
  if (!values || values.length === 0) {
    return (
      <p className="text-xs text-muted-foreground italic">
        No skill breakdown available.
      </p>
    )
  }

  const displayed = values.slice(0, max)
  const maxAbs    = Math.max(...displayed.map(v => Math.abs(v.value)), 0.20)

  return (
    <div className="space-y-1.5">
      {displayed.map((item, i) => {
        const pct      = (Math.abs(item.value) / maxAbs) * 100
        const positive = item.value > 0

        return (
          <div key={item.skill} className="flex items-center gap-2 text-xs">
            {/* Skill name */}
            <span className="w-20 shrink-0 truncate text-muted-foreground">
              {item.skill}
            </span>

            {/* Bar track */}
            <div className="flex-1 h-1.5 rounded-full bg-muted overflow-hidden">
              <div
                className={cn(
                  'h-full rounded-full transition-all',
                  animated && 'animate-[slideRight_0.6s_ease-out]',
                  positive ? 'bg-green-500' : 'bg-red-400',
                )}
                style={{
                  width: `${pct}%`,
                  animationDelay: `${i * 0.1}s`,
                }}
              />
            </div>

            {/* Value */}
            <span className={cn(
              'w-10 text-right font-semibold tabular-nums',
              positive ? 'text-green-600 dark:text-green-400' : 'text-red-500 dark:text-red-400',
            )}>
              {positive ? '+' : ''}{item.value.toFixed(2)}
            </span>
          </div>
        )
      })}
    </div>
  )
}