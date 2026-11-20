import { cn } from '@/lib/utils'

interface Props {
  icon:        React.ReactNode
  title:       string
  description: string
  action?:     React.ReactNode
  className?:  string
}

export function EmptyState({ icon, title, description, action, className }: Props) {
  return (
    <div className={cn(
      'flex flex-col items-center justify-center py-16 text-center',
      className,
    )}>
      <div className="mb-4 flex h-16 w-16 items-center justify-center rounded-2xl bg-muted text-muted-foreground">
        {icon}
      </div>
      <h3 className="font-display text-lg font-semibold">{title}</h3>
      <p className="mt-2 text-sm text-muted-foreground max-w-xs">{description}</p>
      {action && <div className="mt-6">{action}</div>}
    </div>
  )
}