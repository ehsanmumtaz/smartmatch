import { CircularProgressbar, buildStyles } from 'react-circular-progressbar'
import 'react-circular-progressbar/dist/styles.css'
import { cn } from '@/lib/utils'

interface Props {
  score:     number | null
  size?:     'sm' | 'md' | 'lg'
  className?: string
}

export function ScoreBadge({ score, size = 'md', className }: Props) {
  const sizes = { sm: 'h-12 w-12', md: 'h-16 w-16', lg: 'h-24 w-24' }

  if (!score && score !== 0) {
    return (
      <div className={cn(
        'flex items-center justify-center rounded-full border-2 border-border bg-muted',
        sizes[size], className,
      )}>
        <span className="text-xs text-muted-foreground font-medium">N/A</span>
      </div>
    )
  }

  const color = score >= 70 ? '#16A34A' : score >= 40 ? '#D97706' : '#DC2626'
  const trail = score >= 70 ? '#DCFCE7' : score >= 40 ? '#FEF3C7' : '#FEE2E2'
  const darkTrail = score >= 70
    ? 'rgba(34,197,94,0.15)'
    : score >= 40
    ? 'rgba(245,158,11,0.15)'
    : 'rgba(239,68,68,0.15)'

  return (
    <div className={cn(sizes[size], className)}>
      <CircularProgressbar
        value={score}
        text={`${Math.round(score)}%`}
        styles={buildStyles({
          textSize:  size === 'lg' ? '18px' : '22px',
          textColor: color,
          pathColor: color,
          trailColor: trail,
        })}
      />
    </div>
  )
}