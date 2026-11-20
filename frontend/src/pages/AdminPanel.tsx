import { useEffect, useState, useCallback } from 'react'
import {
  CheckCircle, XCircle, Eye, RefreshCw,
  Database, Briefcase, Users, Zap,
  Filter, ChevronDown,
} from 'lucide-react'
import { AppLayout } from '@/components/common/AppLayout'
import { Badge } from '@/components/common/Badge'
import { LoadingSpinner } from '@/components/common/LoadingSpinner'
import { EmptyState } from '@/components/common/EmptyState'
import { useAuth } from '@/contexts/AuthContext'
import api from '@/services/api'
import { toast } from 'sonner'
import { cn } from '@/lib/utils'

interface AdminStats {
  jobs: {
    total: number; active: number; pending: number; rejected: number
  }
  by_source: {
    employer: number; rozee: number; mustakbil: number; kaggle: number
  }
  applications: { total: number; this_week: number }
  embeddings: { pending: number; completed: number; failed: number }
}

interface PendingJob {
  id:               number
  title:            string
  company:          string
  location:         string
  job_type:         string
  experience_level: string
  source:           string
  required_skills:  string[]
  description:      string
  created_at:       string
}

const SOURCE_STYLE: Record<string, string> = {
  employer:  'bg-blue-100 text-blue-700 dark:bg-blue-950/30 dark:text-blue-400',
  rozee:     'bg-green-100 text-green-700 dark:bg-green-950/30 dark:text-green-400',
  mustakbil: 'bg-violet-100 text-violet-700 dark:bg-violet-950/30 dark:text-violet-400',
  kaggle:    'bg-orange-100 text-orange-700 dark:bg-orange-950/30 dark:text-orange-400',
}

function StatCard({ icon, label, value, sub, color }: {
  icon: React.ReactNode; label: string; value: number | string; sub?: string; color?: string
}) {
  return (
    <div className="rounded-xl border border-border bg-card p-5">
      <div className={cn('flex h-9 w-9 items-center justify-center rounded-lg mb-3', color || 'bg-primary/10 text-primary')}>
        {icon}
      </div>
      <p className="text-2xl font-display font-bold">{value}</p>
      <p className="text-xs text-muted-foreground mt-0.5">{label}</p>
      {sub && <p className="text-xs text-muted-foreground mt-0.5">{sub}</p>}
    </div>
  )
}

function PendingJobRow({
  job,
  selected,
  onSelect,
  onApprove,
  onReject,
}: {
  job:       PendingJob
  selected:  boolean
  onSelect:  (id: number) => void
  onApprove: (id: number) => void
  onReject:  (id: number) => void
}) {
  const [expanded, setExpanded] = useState(false)
  const srcStyle = SOURCE_STYLE[job.source] || SOURCE_STYLE.rozee

  return (
    <div className={cn('rounded-xl border bg-card overflow-hidden transition-colors', selected ? 'border-primary' : 'border-border')}>
      <div className="flex items-center gap-3 p-4">
        <input
          type="checkbox"
          checked={selected}
          onChange={() => onSelect(job.id)}
          className="h-4 w-4 rounded accent-primary"
        />
        <div className="flex-1 min-w-0">
          <div className="flex items-center gap-2 flex-wrap">
            <p className="font-semibold text-sm truncate">{job.title}</p>
            <span className={cn('rounded px-1.5 py-0.5 text-[10px] font-bold', srcStyle)}>
              {job.source}
            </span>
          </div>
          <p className="text-xs text-muted-foreground">{job.company} • {job.location}</p>
          <div className="flex gap-1.5 mt-1 flex-wrap">
            {job.required_skills.slice(0, 4).map(s => (
              <span key={s} className="rounded bg-muted px-1.5 py-0.5 text-[10px]">{s}</span>
            ))}
            {job.required_skills.length > 4 && (
              <span className="text-[10px] text-muted-foreground">+{job.required_skills.length - 4}</span>
            )}
          </div>
        </div>

        <div className="flex items-center gap-1.5 shrink-0">
          <button
            onClick={() => setExpanded(e => !e)}
            className="flex h-8 w-8 items-center justify-center rounded-lg hover:bg-muted text-muted-foreground"
            title="Preview"
          >
            {expanded ? <ChevronDown className="h-4 w-4 rotate-180" /> : <Eye className="h-4 w-4" />}
          </button>
          <button
            onClick={() => onApprove(job.id)}
            className="flex items-center gap-1 rounded-lg bg-green-600 px-2.5 py-1.5 text-xs font-medium text-white hover:bg-green-700"
          >
            <CheckCircle className="h-3.5 w-3.5" />
            Approve
          </button>
          <button
            onClick={() => onReject(job.id)}
            className="flex h-8 w-8 items-center justify-center rounded-lg bg-red-100 text-red-600 hover:bg-red-200 dark:bg-red-950/30"
            title="Reject"
          >
            <XCircle className="h-4 w-4" />
          </button>
        </div>
      </div>

      {expanded && (
        <div className="border-t border-border bg-muted/20 p-4">
          <p className="text-xs text-muted-foreground leading-relaxed line-clamp-4">
            {job.description}
          </p>
        </div>
      )}
    </div>
  )
}

export default function AdminPanel() {
  const { user } = useAuth()
  const [stats,       setStats]       = useState<AdminStats | null>(null)
  const [pending,     setPending]     = useState<PendingJob[]>([])
  const [loading,     setLoading]     = useState(true)
  const [selected,    setSelected]    = useState<Set<number>>(new Set())
  const [sourceFilter,setSourceFilter]= useState('all')
  const [computing,   setComputing]   = useState(false)
  const [page,        setPage]        = useState(1)
  const PAGE_SIZE = 20

  const isAdmin = user?.role === 'admin' || user?.is_staff === true

  const loadAll = useCallback(async () => {
    setLoading(true)
    try {
      const [statsRes, pendingRes] = await Promise.all([
        api.get('/jobs/admin/stats/'),
        api.get('/jobs/pending/'),
      ])
      setStats(statsRes.data)
      setPending(pendingRes.data.results || [])
    } catch {
      toast.error('Failed to load admin data.')
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => { if (isAdmin) loadAll() }, [loadAll, isAdmin])

  const handleApprove = async (jobId: number) => {
    try {
      await api.post(`/jobs/${jobId}/approve/`)
      setPending(prev => prev.filter(j => j.id !== jobId))
      setSelected(prev => { const s = new Set(prev); s.delete(jobId); return s })
      toast.success('Job approved!')
      loadAll()
    } catch { toast.error('Approval failed.') }
  }

  const handleReject = async (jobId: number) => {
    try {
      await api.post(`/jobs/${jobId}/reject/`)
      setPending(prev => prev.filter(j => j.id !== jobId))
      setSelected(prev => { const s = new Set(prev); s.delete(jobId); return s })
      toast.success('Job rejected.')
      loadAll()
    } catch { toast.error('Rejection failed.') }
  }

  const handleBulkApprove = async () => {
    if (selected.size === 0) { toast.error('Select jobs first.'); return }
    try {
      const res = await api.post('/jobs/admin/bulk-approve/', { job_ids: Array.from(selected) })
      toast.success(res.data.message)
      setSelected(new Set())
      loadAll()
    } catch { toast.error('Bulk approve failed.') }
  }

  const handleBulkReject = async () => {
    if (selected.size === 0) { toast.error('Select jobs first.'); return }
    try {
      const res = await api.post('/jobs/admin/bulk-reject/', { job_ids: Array.from(selected) })
      toast.success(res.data.message)
      setSelected(new Set())
      loadAll()
    } catch { toast.error('Bulk reject failed.') }
  }

  const handleApproveAllSource = async (source: string) => {
    try {
      const res = await api.post('/jobs/admin/bulk-approve/', { source })
      toast.success(res.data.message)
      loadAll()
    } catch { toast.error('Failed.') }
  }

  const handleComputeEmbeddings = async () => {
    setComputing(true)
    try {
      const res = await api.post('/jobs/admin/compute-embeddings/', { limit: 100 })
      toast.success(`Computed ${res.data.computed} embeddings. ${res.data.remaining} remaining.`)
      loadAll()
    } catch { toast.error('Embedding computation failed.') }
    finally { setComputing(false) }
  }

  const toggleSelect = (id: number) => {
    setSelected(prev => {
      const s = new Set(prev)
      if (s.has(id)) s.delete(id); else s.add(id)
      return s
    })
  }

  const filteredPending = pending.filter(j => sourceFilter === 'all' || j.source === sourceFilter)
  const paged           = filteredPending.slice((page - 1) * PAGE_SIZE, page * PAGE_SIZE)
  const totalPages      = Math.ceil(filteredPending.length / PAGE_SIZE)

  if (!isAdmin) {
    return (
      <AppLayout role="admin">
        <div className="flex h-full items-center justify-center">
          <p className="text-muted-foreground">Admin access required.</p>
        </div>
      </AppLayout>
    )
  }

  if (loading) {
    return (
      <AppLayout role="admin">
        <div className="flex h-full items-center justify-center"><LoadingSpinner size="lg" /></div>
      </AppLayout>
    )
  }

  return (
    <AppLayout role="admin">
      <div className="p-4 sm:p-6 max-w-7xl mx-auto space-y-6">

        <div className="flex flex-wrap items-center justify-between gap-3">
          <div>
            <h1 className="font-display text-2xl font-bold">Admin Panel</h1>
            <p className="text-sm text-muted-foreground mt-0.5">Manage scraped jobs and system health.</p>
          </div>
          <div className="flex gap-2">
            <button
              onClick={loadAll}
              className="flex items-center gap-1.5 rounded-lg border border-border px-3 py-2 text-sm hover:bg-accent"
            >
              <RefreshCw className="h-4 w-4" />
              Refresh
            </button>
            <button
              onClick={handleComputeEmbeddings}
              disabled={computing}
              className="flex items-center gap-1.5 rounded-lg bg-primary px-3 py-2 text-sm font-medium text-white hover:bg-primary/90 disabled:opacity-60"
            >
              {computing ? <LoadingSpinner size="sm" /> : <Zap className="h-4 w-4" />}
              Compute Embeddings
            </button>
          </div>
        </div>

        {/* Stats */}
        {stats && (
          <div className="space-y-4">
            <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
              <StatCard icon={<Briefcase className="h-5 w-5" />} label="Total Jobs"        value={stats.jobs.total}           color="bg-primary/10 text-primary" />
              <StatCard icon={<CheckCircle className="h-5 w-5" />} label="Active Jobs"     value={stats.jobs.active}          color="bg-green-100 text-green-600 dark:bg-green-950/30 dark:text-green-400" />
              <StatCard icon={<Filter className="h-5 w-5" />}    label="Pending Review"   value={stats.jobs.pending}         color="bg-amber-100 text-amber-600 dark:bg-amber-950/30 dark:text-amber-400" />
              <StatCard icon={<Users className="h-5 w-5" />}     label="Applications"     value={stats.applications.total}   sub={`${stats.applications.this_week} this week`} color="bg-violet-100 text-violet-600 dark:bg-violet-950/30 dark:text-violet-400" />
            </div>

            {/* Source breakdown */}
            <div className="rounded-xl border border-border bg-card p-5">
              <h3 className="font-display font-semibold mb-4 flex items-center gap-2">
                <Database className="h-4 w-4 text-primary" />
                Jobs by Source
              </h3>
              <div className="grid gap-3 sm:grid-cols-4">
                {[
                  { source: 'employer',  count: stats.by_source.employer,  label: 'Employer Posted', action: null },
                  { source: 'rozee',     count: stats.by_source.rozee,     label: 'Rozee.pk',        action: 'rozee' },
                  { source: 'mustakbil', count: stats.by_source.mustakbil, label: 'Mustakbil.com',   action: 'mustakbil' },
                  { source: 'kaggle',    count: stats.by_source.kaggle,    label: 'Kaggle Dataset',  action: 'kaggle' },
                ].map(({ source, count, label, action }) => (
                  <div key={source} className="rounded-lg border border-border p-3">
                    <div className="flex items-center justify-between mb-1">
                      <span className={cn('rounded px-1.5 py-0.5 text-[10px] font-bold', SOURCE_STYLE[source])}>{source}</span>
                      <span className="font-display font-bold">{count}</span>
                    </div>
                    <p className="text-xs text-muted-foreground">{label}</p>
                    {action && (
                      <button
                        onClick={() => handleApproveAllSource(action)}
                        className="mt-2 text-[10px] text-green-600 hover:underline"
                      >
                        Approve all pending
                      </button>
                    )}
                  </div>
                ))}
              </div>
            </div>

            {/* Embeddings status */}
            <div className="rounded-xl border border-border bg-card p-5">
              <h3 className="font-display font-semibold mb-3">SBERT Embedding Status</h3>
              <div className="flex gap-6 text-sm">
                <div className="flex items-center gap-2">
                  <div className="h-2 w-2 rounded-full bg-green-500" />
                  Completed: {stats.embeddings.completed}
                </div>
                <div className="flex items-center gap-2">
                  <div className="h-2 w-2 rounded-full bg-amber-500" />
                  Pending: {stats.embeddings.pending}
                </div>
                <div className="flex items-center gap-2">
                  <div className="h-2 w-2 rounded-full bg-red-500" />
                  Failed: {stats.embeddings.failed}
                </div>
              </div>
            </div>
          </div>
        )}

        {/* Pending jobs queue */}
        <div className="rounded-xl border border-border bg-card overflow-hidden">
          <div className="flex flex-wrap items-center justify-between gap-3 border-b border-border px-5 py-4">
            <h3 className="font-display font-semibold">
              Pending Approval Queue
              <span className="ml-2 text-sm font-normal text-muted-foreground">({filteredPending.length})</span>
            </h3>

            <div className="flex flex-wrap gap-2">
              {/* Source filter */}
              {['all', 'rozee', 'mustakbil', 'kaggle'].map(s => (
                <button
                  key={s}
                  onClick={() => { setSourceFilter(s); setPage(1) }}
                  className={cn(
                    'rounded-full px-2.5 py-0.5 text-xs font-medium capitalize transition-colors',
                    sourceFilter === s ? 'bg-primary text-primary-foreground' : 'border border-border hover:bg-accent',
                  )}
                >
                  {s}
                </button>
              ))}

              {/* Bulk actions */}
              {selected.size > 0 && (
                <>
                  <button onClick={handleBulkApprove} className="flex items-center gap-1 rounded-lg bg-green-600 px-3 py-1 text-xs font-medium text-white">
                    <CheckCircle className="h-3.5 w-3.5" />
                    Approve {selected.size}
                  </button>
                  <button onClick={handleBulkReject} className="flex items-center gap-1 rounded-lg bg-red-600 px-3 py-1 text-xs font-medium text-white">
                    <XCircle className="h-3.5 w-3.5" />
                    Reject {selected.size}
                  </button>
                </>
              )}
            </div>
          </div>

          <div className="p-4 space-y-3">
            {paged.length === 0 ? (
              <EmptyState
                icon={<CheckCircle className="h-8 w-8" />}
                title="Queue is empty"
                description="All scraped jobs have been reviewed. Run a spider to get more jobs."
              />
            ) : (
              <>
                {/* Select all */}
                <div className="flex items-center gap-2 text-sm text-muted-foreground pb-1">
                  <input
                    type="checkbox"
                    checked={selected.size === paged.length && paged.length > 0}
                    onChange={() => {
                      if (selected.size === paged.length) {
                        setSelected(new Set())
                      } else {
                        setSelected(new Set(paged.map(j => j.id)))
                      }
                    }}
                    className="h-4 w-4 rounded accent-primary"
                  />
                  <span>Select all on page</span>
                </div>

                {paged.map(job => (
                  <PendingJobRow
                    key={job.id}
                    job={job}
                    selected={selected.has(job.id)}
                    onSelect={toggleSelect}
                    onApprove={handleApprove}
                    onReject={handleReject}
                  />
                ))}

                {/* Pagination */}
                {totalPages > 1 && (
                  <div className="flex items-center justify-center gap-2 pt-3">
                    <button disabled={page === 1} onClick={() => setPage(p => p - 1)} className="rounded-lg border border-border px-3 py-1.5 text-sm disabled:opacity-40 hover:bg-accent">Prev</button>
                    <span className="text-sm text-muted-foreground">Page {page} of {totalPages}</span>
                    <button disabled={page === totalPages} onClick={() => setPage(p => p + 1)} className="rounded-lg border border-border px-3 py-1.5 text-sm disabled:opacity-40 hover:bg-accent">Next</button>
                  </div>
                )}
              </>
            )}
          </div>
        </div>

      </div>
    </AppLayout>
  )
}