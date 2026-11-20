import { useEffect, useState, useRef, useCallback } from 'react'
import { Send, MessageSquare, ArrowLeft } from 'lucide-react'
import { AppLayout } from '@/components/common/AppLayout'
import { LoadingSpinner } from '@/components/common/LoadingSpinner'
import { useAuth } from '@/contexts/AuthContext'
import api from '@/services/api'
import { toast } from 'sonner'
import { cn } from '@/lib/utils'
import { formatDistanceToNow } from 'date-fns'

interface Conversation {
  id:           number
  other_user:   { id: number; name: string }
  job_title:    string | null
  last_message: string
  last_time:    string | null
  unread_count: number
}

interface Message {
  id:          number
  sender_name: string
  content:     string
  created_at:  string
  is_mine:     boolean
}

export default function MessagesPage() {
  const { user } = useAuth()
  const [conversations, setConversations]   = useState<Conversation[]>([])
  const [activeConv,    setActiveConv]      = useState<Conversation | null>(null)
  const [messages,      setMessages]        = useState<Message[]>([])
  const [input,         setInput]           = useState('')
  const [sending,       setSending]         = useState(false)
  const [loading,       setLoading]         = useState(true)
  const [loadingMsgs,   setLoadingMsgs]     = useState(false)
  const bottomRef = useRef<HTMLDivElement>(null)

  const loadConversations = useCallback(async () => {
    try {
      const res = await api.get('/messaging/')
      setConversations(res.data)
    } catch { /* silent */ }
    finally { setLoading(false) }
  }, [])

  const loadMessages = useCallback(async (convId: number) => {
    setLoadingMsgs(true)
    try {
      const res = await api.get(`/messaging/${convId}/`)
      setMessages(res.data)
      // Reset unread count in list
      setConversations(prev =>
        prev.map(c => c.id === convId ? { ...c, unread_count: 0 } : c)
      )
    } catch { toast.error('Failed to load messages.') }
    finally { setLoadingMsgs(false) }
  }, [])

  useEffect(() => { loadConversations() }, [loadConversations])

  useEffect(() => {
    if (activeConv) loadMessages(activeConv.id)
  }, [activeConv, loadMessages])

  // Auto-scroll to bottom
  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages])

  // Poll for new messages every 5 seconds when a conversation is open
  useEffect(() => {
    if (!activeConv) return
    const interval = setInterval(() => loadMessages(activeConv.id), 5000)
    return () => clearInterval(interval)
  }, [activeConv, loadMessages])

  const sendMessage = async () => {
    if (!input.trim() || !activeConv || sending) return
    setSending(true)
    try {
      const res = await api.post(`/messaging/${activeConv.id}/`, { content: input.trim() })
      setMessages(prev => [...prev, res.data])
      setInput('')
      // Update conversation list
      setConversations(prev =>
        prev.map(c => c.id === activeConv.id
          ? { ...c, last_message: res.data.content, last_time: res.data.created_at }
          : c
        )
      )
    } catch { toast.error('Failed to send message.') }
    finally { setSending(false) }
  }

  const role = user?.role === 'employer' ? 'employer' : 'job_seeker'

  return (
    <AppLayout role={role}>
      <div className="flex h-[calc(100vh-4rem)] overflow-hidden">

        {/* Conversation list */}
        <div className={cn(
          'w-full sm:w-80 border-r border-border flex flex-col shrink-0',
          activeConv ? 'hidden sm:flex' : 'flex',
        )}>
          <div className="p-4 border-b border-border">
            <h2 className="font-display font-bold text-lg flex items-center gap-2">
              <MessageSquare className="h-5 w-5 text-primary" />
              Messages
            </h2>
          </div>

          {loading ? (
            <div className="flex flex-1 items-center justify-center">
              <LoadingSpinner />
            </div>
          ) : conversations.length === 0 ? (
            <div className="flex flex-1 items-center justify-center text-center px-4">
              <div>
                <MessageSquare className="h-10 w-10 text-muted-foreground/30 mx-auto mb-2" />
                <p className="text-sm text-muted-foreground">No conversations yet.</p>
              </div>
            </div>
          ) : (
            <div className="flex-1 overflow-y-auto">
              {conversations.map(c => (
                <button
                  key={c.id}
                  onClick={() => setActiveConv(c)}
                  className={cn(
                    'w-full text-left p-4 border-b border-border hover:bg-accent transition-colors',
                    activeConv?.id === c.id && 'bg-primary/5 border-l-2 border-l-primary',
                  )}
                >
                  <div className="flex items-center justify-between mb-0.5">
                    <span className="font-semibold text-sm truncate">{c.other_user.name}</span>
                    {c.unread_count > 0 && (
                      <span className="ml-2 shrink-0 flex h-5 w-5 items-center justify-center rounded-full bg-primary text-[10px] font-bold text-white">
                        {c.unread_count}
                      </span>
                    )}
                  </div>
                  {c.job_title && (
                    <p className="text-[10px] text-primary font-medium mb-0.5">Re: {c.job_title}</p>
                  )}
                  <p className="text-xs text-muted-foreground truncate">{c.last_message || 'No messages yet'}</p>
                  {c.last_time && (
                    <p className="text-[10px] text-muted-foreground/60 mt-0.5">
                      {formatDistanceToNow(new Date(c.last_time), { addSuffix: true })}
                    </p>
                  )}
                </button>
              ))}
            </div>
          )}
        </div>

        {/* Chat window */}
        {activeConv ? (
          <div className="flex flex-col flex-1 min-w-0">
            {/* Chat header */}
            <div className="flex items-center gap-3 px-4 py-3 border-b border-border bg-card">
              <button
                onClick={() => setActiveConv(null)}
                className="sm:hidden text-muted-foreground hover:text-foreground"
              >
                <ArrowLeft className="h-5 w-5" />
              </button>
              <div>
                <p className="font-semibold text-sm">{activeConv.other_user.name}</p>
                {activeConv.job_title && (
                  <p className="text-xs text-muted-foreground">{activeConv.job_title}</p>
                )}
              </div>
            </div>

            {/* Messages */}
            <div className="flex-1 overflow-y-auto p-4 space-y-3">
              {loadingMsgs ? (
                <div className="flex h-full items-center justify-center">
                  <LoadingSpinner />
                </div>
              ) : messages.length === 0 ? (
                <div className="flex h-full items-center justify-center text-sm text-muted-foreground">
                  No messages yet. Say hello!
                </div>
              ) : (
                messages.map(m => (
                  <div key={m.id} className={cn('flex', m.is_mine ? 'justify-end' : 'justify-start')}>
                    <div className={cn(
                      'max-w-[70%] rounded-2xl px-4 py-2.5',
                      m.is_mine
                        ? 'bg-primary text-white rounded-br-sm'
                        : 'bg-muted rounded-bl-sm',
                    )}>
                      <p className="text-sm leading-relaxed">{m.content}</p>
                      <p className={cn('text-[10px] mt-1',
                        m.is_mine ? 'text-white/60' : 'text-muted-foreground')}>
                        {formatDistanceToNow(new Date(m.created_at), { addSuffix: true })}
                      </p>
                    </div>
                  </div>
                ))
              )}
              <div ref={bottomRef} />
            </div>

            {/* Input */}
            <div className="p-4 border-t border-border bg-card">
              <div className="flex items-end gap-2">
                <textarea
                  value={input}
                  onChange={e => setInput(e.target.value)}
                  onKeyDown={e => { if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); sendMessage() } }}
                  placeholder="Type a message… (Enter to send)"
                  rows={1}
                  className="flex-1 resize-none rounded-xl border border-input bg-background px-3.5 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-ring"
                />
                <button
                  onClick={sendMessage}
                  disabled={!input.trim() || sending}
                  className="flex h-10 w-10 items-center justify-center rounded-xl bg-primary text-white hover:bg-primary/90 disabled:opacity-50 transition-colors shrink-0"
                >
                  {sending ? <LoadingSpinner size="sm" /> : <Send className="h-4 w-4" />}
                </button>
              </div>
            </div>
          </div>
        ) : (
          <div className="hidden sm:flex flex-1 items-center justify-center text-muted-foreground">
            <div className="text-center">
              <MessageSquare className="h-12 w-12 mx-auto mb-3 opacity-20" />
              <p className="text-sm">Select a conversation to start messaging</p>
            </div>
          </div>
        )}
      </div>
    </AppLayout>
  )
}