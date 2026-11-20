import { useState, useRef, useEffect } from 'react'
import { Bell, CheckCheck, Trash2, BellOff, ExternalLink } from 'lucide-react'
import { useNavigate } from 'react-router-dom'
import api from '@/services/api'
import { cn } from '@/lib/utils'

interface Notification {
  id:                number
  notification_type: string
  title:             string
  message:           string
  is_read:           boolean
  action_url:        string | null
  created_at:        string
}

const TYPE_ICON: Record<string, string> = {
  application_received: '📬',
  status_changed:       '🔄',
  resume_processed:     '✅',
  job_match:            '🎯',
  system:               '⚡',
}

function timeAgo(dateStr: string): string {
  const diff = Date.now() - new Date(dateStr).getTime()
  const mins  = Math.floor(diff / 60000)
  const hours = Math.floor(diff / 3600000)
  const days  = Math.floor(diff / 86400000)
  if (mins  < 1)   return 'just now'
  if (mins  < 60)  return `${mins}m ago`
  if (hours < 24)  return `${hours}h ago`
  return `${days}d ago`
}

export function NotificationDropdown({ unreadCount }: { unreadCount: number }) {
  const [open,          setOpen]          = useState(false)
  const [notifications, setNotifications] = useState<Notification[]>([])
  const [loading,       setLoading]       = useState(false)
  const [localUnread,   setLocalUnread]   = useState(unreadCount)
  const dropdownRef = useRef<HTMLDivElement>(null)
  const navigate    = useNavigate()

  // Close on outside click
  useEffect(() => {
    function handle(e: MouseEvent) {
      if (dropdownRef.current && !dropdownRef.current.contains(e.target as Node)) {
        setOpen(false)
      }
    }
    document.addEventListener('mousedown', handle)
    return () => document.removeEventListener('mousedown', handle)
  }, [])

  // Sync unreadCount from parent
  useEffect(() => { setLocalUnread(unreadCount) }, [unreadCount])

  const loadNotifications = async () => {
    setLoading(true)
    try {
      const res = await api.get('/dashboard/notifications/?page_size=15')
      setNotifications(res.data.results || res.data || [])
    } catch {
      // silent
    } finally {
      setLoading(false)
    }
  }

  const toggleOpen = () => {
    if (!open) loadNotifications()
    setOpen(o => !o)
  }

  const markRead = async (id: number) => {
    try {
      await api.post(`/dashboard/notifications/${id}/read/`)
      setNotifications(prev =>
        prev.map(n => n.id === id ? { ...n, is_read: true } : n),
      )
      setLocalUnread(prev => Math.max(0, prev - 1))
    } catch { /* silent */ }
  }

  const markAllRead = async () => {
    try {
      await api.post('/dashboard/notifications/read-all/')
      setNotifications(prev => prev.map(n => ({ ...n, is_read: true })))
      setLocalUnread(0)
    } catch { /* silent */ }
  }

  const deleteNotification = async (id: number, e: React.MouseEvent) => {
    e.stopPropagation()
    try {
      await api.delete(`/dashboard/notifications/${id}/`)
      setNotifications(prev => prev.filter(n => n.id !== id))
    } catch { /* silent */ }
  }


  const handleClick = (n: Notification) => {
    if (!n.is_read) markRead(n.id)
    setOpen(false)
    if (n.action_url && n.action_url.trim() !== '') {
      // Force navigation even if already on that page
      navigate(n.action_url, { replace: false })
      window.scrollTo({ top: 0, behavior: 'smooth' })
    }
  }
  return (
    <div ref={dropdownRef} className="relative">
      {/* Bell button */}
      <button
        onClick={toggleOpen}
        className={cn(
          'relative flex h-9 w-9 items-center justify-center rounded-lg transition-colors',
          open ? 'bg-accent text-foreground' : 'text-muted-foreground hover:bg-accent hover:text-foreground',
        )}
      >
        <Bell className="h-4 w-4" />
        {localUnread > 0 && (
          <span className="absolute -top-0.5 -right-0.5 flex h-4 w-4 items-center justify-center rounded-full bg-primary text-primary-foreground text-[10px] font-bold">
            {localUnread > 9 ? '9+' : localUnread}
          </span>
        )}
      </button>

      {/* Dropdown */}
      {open && (
        <div className="absolute right-0 top-11 z-50 w-96 max-w-[calc(100vw-2rem)] rounded-2xl border border-border bg-card shadow-2xl overflow-hidden">

          {/* Header */}
          <div className="flex items-center justify-between border-b border-border px-4 py-3">
            <h3 className="font-display font-semibold text-sm">Notifications</h3>
            {localUnread > 0 && (
              <button
                onClick={markAllRead}
                className="flex items-center gap-1 text-xs text-primary hover:underline"
              >
                <CheckCheck className="h-3.5 w-3.5" />
                Mark all read
              </button>
            )}
          </div>

          {/* List */}
          <div className="max-h-96 overflow-y-auto">
            {loading ? (
              <div className="flex items-center justify-center py-8 text-sm text-muted-foreground">
                Loading...
              </div>
            ) : notifications.length === 0 ? (
              <div className="flex flex-col items-center justify-center py-10 gap-2">
                <BellOff className="h-8 w-8 text-muted-foreground/40" />
                <p className="text-sm text-muted-foreground">No notifications yet</p>
              </div>
            ) : (
              notifications.map(n => (
                <div
                  key={n.id}
                  onClick={() => handleClick(n)}
                  className={cn(
                    'flex gap-3 px-4 py-3.5 border-b border-border/50 last:border-0 transition-colors group',
                    n.action_url ? 'cursor-pointer hover:bg-accent/50' : 'cursor-default',
                    !n.is_read && 'bg-primary/5',
                  )}
                >
                  {/* Icon */}
                  <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-full bg-muted text-base">
                    {TYPE_ICON[n.notification_type] || '🔔'}
                  </div>

                  {/* Content */}
                  <div className="flex-1 min-w-0">
                    <div className="flex items-start justify-between gap-2">
                      <p className={cn('text-sm leading-tight', !n.is_read && 'font-semibold')}>
                        {n.title}
                      </p>
                      <div className="flex items-center gap-1 shrink-0">
                        {n.action_url && n.action_url.trim() !== '' && (
                          <button
                            onClick={e => {
                              e.stopPropagation()
                              window.open(window.location.origin + n.action_url, '_blank')
                            }}
                            title="Open in new tab"
                            className="text-muted-foreground hover:text-primary opacity-0 group-hover:opacity-100 transition-all"
                          >
                            <ExternalLink className="h-3.5 w-3.5" />
                          </button>
                        )}
                        <button
                          onClick={e => deleteNotification(n.id, e)}
                          title="Delete notification"
                          className="text-muted-foreground hover:text-destructive opacity-0 group-hover:opacity-100 transition-all"
                        >
                          <Trash2 className="h-3.5 w-3.5" />
                        </button>
                      </div>
                    </div>
                    <p className="text-xs text-muted-foreground mt-0.5 leading-relaxed line-clamp-2">
                      {n.message}
                    </p>
                    <div className="flex items-center gap-2 mt-1">
                      <span className="text-[10px] text-muted-foreground">{timeAgo(n.created_at)}</span>
                      {!n.is_read && (
                        <span className="h-1.5 w-1.5 rounded-full bg-primary" />
                      )}
                    </div>
                  </div>
                </div>
              ))
            )}
          </div>

        </div>
      )}
    </div>
  )
}