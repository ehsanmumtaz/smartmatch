import { X } from 'lucide-react'
import { cn } from '@/lib/utils'

interface Props {
  label:     string
  variant?:  'default' | 'success' | 'outline'
  onRemove?: () => void
  className?: string
}

export function SkillTag({ label, variant = 'default', onRemove, className }: Props) {
  const variants = {
    default: 'bg-primary/10 text-primary border-primary/20',
    success: 'bg-green-100 text-green-700 border-green-200 dark:bg-green-950/40 dark:text-green-400 dark:border-green-800',
    outline: 'bg-transparent text-foreground border-border',
  }

  return (
    <span className={cn(
      'inline-flex items-center gap-1 rounded-full border px-2.5 py-0.5 text-xs font-medium',
      variants[variant],
      className,
    )}>
      {label}
      {onRemove && (
        <button
          type="button"
          onClick={onRemove}
          className="ml-0.5 hover:opacity-70 transition-opacity"
        >
          <X className="h-3 w-3" />
        </button>
      )}
    </span>
  )
}