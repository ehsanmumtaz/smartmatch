import { useEffect, useState, useCallback } from 'react'
import {
  Users, Briefcase, FileText, Brain,
  RefreshCw, TrendingUp, Database, Zap,
} from 'lucide-react'
import { AppLayout } from '@/components/common/AppLayout'
import { LoadingSpinner } from '@/components/common/LoadingSpinner'
import api from '@/services/api'
import { toast } from 'sonner'
import { cn } from '@/lib/utils'

// ─────────────────────────────────────────
// Types
// ─────────────────────────────────────────

interface SystemStats {
  users: {
    total:         number
    seekers:       number
    employers:     number
    new_this_week: number
  }
  jobs: {
    total:   number
    active:  number
    pending: number
    by_source: {
      employer:  number
      rozee:     number
      mustakbil: number
      kaggle:    number
    }
  }
  applications: {
    total:      number
    this_week:  number
    this_month: number
  }
  resumes: {
    total:      number
    completed:  number
    processing: number
    failed:     number
  }
  matching: {
    total_cached:        number
    embeddings_pending:  number
    embeddings_completed:number
  }
}

// ─────────────────────────────────────────
// Stat Card
// ─────────────────────────────────────────

function StatCard({
  icon, label, value, sub, color, bgColor,
}: {
  icon:     React.ReactNode
  label:    string
  value:    number | string
  sub?:     string
  color:    string
  bgColor:  string
}) {
  return (
    <div className="rounded-xl border border-border bg-card p-5">
      <div className={cn('flex h-10 w-10 items-center justify-center rounded-lg mb-3', bgColor)}>
        <div className={color}>{icon}</div>
      </div>
      <p className="text-2xl font-display font-bold">{value.toLocaleString()}</p>
      <p className="text-sm text-muted-foreground mt-0.5">{label}</p>
      {sub && <p className="text-xs text-muted-foreground mt-1">{sub}</p>}
    </div>
  )
}

// ─────────────────────────────────────────
// Progress Bar Row
// ─────────────────────────────────────────

function ProgressRow({ label, value, total, color }: {
  label: string; value: number; total: number; color: string
}) {
  const pct = total > 0 ? Math.round((value / total) * 100) : 0
  return (
    <div className="space-y-1">
      <div className="flex items-center justify-between text-sm">
        <span className="text-muted-foreground">{label}</span>
        <span className="font-semibold">{value.toLocaleString()} <span className="text-xs text-muted-foreground">({pct}%)</span></span>
      </div>
      <div className="h-2 w-full rounded-full bg-muted overflow-hidden">
        <div className={cn('h-full rounded-full transition-all', color)} style={{ width: `${pct}%` }} />
      </div>
    </div>
  )
}

// ─────────────────────────────────────────
// MAIN PAGE
// ─────────────────────────────────────────

export default function AdminSystemStatsPage() {
  const [stats,   setStats]   = useState<SystemStats | null>(null)
  const [loading, setLoading] = useState(true)
  const [lastRefreshed, setLastRefreshed] = useState<Date | null>(null)

  const loadStats = useCallback(async () => {
    setLoading(true)
    try {
      const res = await api.get('/dashboard/admin/system-stats/')
      setStats(res.data)
      setLastRefreshed(new Date())
    } catch (err: unknown) {
      const error = err as { response?: { status?: number } }
      if (error?.response?.status === 404) {
        toast.error('System stats endpoint not yet configured. Add it to dashboard/urls.py.')
      } else {
        toast.error('Failed to load system stats.')
      }
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => { loadStats() }, [loadStats])

  if (loading) {
    return (
      <AppLayout role="admin">
        <div className="flex h-full items-center justify-center">
          <LoadingSpinner size="lg" />
        </div>
      </AppLayout>
    )
  }

  return (
    <AppLayout role="admin">
      <div className="p-4 sm:p-6 max-w-7xl mx-auto space-y-6">

        {/* Header */}
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div>
            <h1 className="font-display text-2xl font-bold">System Statistics</h1>
            <p className="text-sm text-muted-foreground mt-0.5">
              Real-time overview of SmartMatch platform health.
              {lastRefreshed && (
                <span className="ml-2 text-xs">
                  Last updated: {lastRefreshed.toLocaleTimeString()}
                </span>
              )}
            </p>
          </div>
          <button
            onClick={loadStats}
            disabled={loading}
            className="flex items-center gap-1.5 rounded-lg border border-border px-3 py-2 text-sm hover:bg-accent transition-colors disabled:opacity-50"
          >
            <RefreshCw className={cn('h-4 w-4', loading && 'animate-spin')} />
            Refresh
          </button>
        </div>

        {!stats ? (
          <div className="rounded-xl border border-amber-200 dark:border-amber-800/30 bg-amber-50 dark:bg-amber-950/20 p-6">
            <p className="text-sm font-semibold text-amber-700 dark:text-amber-400 mb-1">
              Backend Endpoint Missing
            </p>
            <p className="text-xs text-amber-600 dark:text-amber-500 mb-3">
              Add the system stats endpoint to your backend:
            </p>
            <pre className="text-xs bg-amber-100 dark:bg-amber-900/20 p-3 rounded overflow-x-auto whitespace-pre-wrap">
{`# backend/dashboard/urls.py — add:
path('admin/system-stats/', views.admin_system_stats),

# backend/dashboard/views.py — add the view
# (see Phase 16 instructions)`}
            </pre>
          </div>
        ) : (
          <>
            {/* Users */}
            <div>
              <h2 className="font-display font-semibold mb-4 flex items-center gap-2">
                <Users className="h-4 w-4 text-primary" />
                Users
              </h2>
              <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
                <StatCard
                  icon={<Users className="h-5 w-5" />}
                  label="Total Users"
                  value={stats.users.total}
                  color="text-primary"
                  bgColor="bg-primary/10"
                />
                <StatCard
                  icon={<Users className="h-5 w-5" />}
                  label="Job Seekers"
                  value={stats.users.seekers}
                  color="text-blue-600"
                  bgColor="bg-blue-100 dark:bg-blue-950/30"
                />
                <StatCard
                  icon={<Briefcase className="h-5 w-5" />}
                  label="Employers"
                  value={stats.users.employers}
                  color="text-violet-600"
                  bgColor="bg-violet-100 dark:bg-violet-950/30"
                />
                <StatCard
                  icon={<TrendingUp className="h-5 w-5" />}
                  label="New This Week"
                  value={stats.users.new_this_week}
                  color="text-green-600"
                  bgColor="bg-green-100 dark:bg-green-950/30"
                />
              </div>
            </div>

            {/* Jobs */}
            <div>
              <h2 className="font-display font-semibold mb-4 flex items-center gap-2">
                <Briefcase className="h-4 w-4 text-primary" />
                Job Listings
              </h2>
              <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
                <StatCard
                  icon={<Briefcase className="h-5 w-5" />}
                  label="Total Jobs"
                  value={stats.jobs.total}
                  color="text-foreground"
                  bgColor="bg-muted"
                />
                <StatCard
                  icon={<Briefcase className="h-5 w-5" />}
                  label="Active Jobs"
                  value={stats.jobs.active}
                  color="text-green-600"
                  bgColor="bg-green-100 dark:bg-green-950/30"
                />
                <StatCard
                  icon={<Briefcase className="h-5 w-5" />}
                  label="Pending Review"
                  value={stats.jobs.pending}
                  color="text-amber-600"
                  bgColor="bg-amber-100 dark:bg-amber-950/30"
                />
              </div>

              {/* Jobs by source */}
              <div className="mt-4 rounded-xl border border-border bg-card p-5 space-y-4">
                <h3 className="font-display font-semibold text-sm flex items-center gap-2">
                  <Database className="h-4 w-4 text-muted-foreground" />
                  Jobs by Source
                </h3>
                <ProgressRow label="Employer Posted" value={stats.jobs.by_source.employer}  total={stats.jobs.total} color="bg-blue-500" />
                <ProgressRow label="Kaggle Dataset"  value={stats.jobs.by_source.kaggle}    total={stats.jobs.total} color="bg-orange-500" />
                <ProgressRow label="Rozee.pk"        value={stats.jobs.by_source.rozee}     total={stats.jobs.total} color="bg-green-500" />
                <ProgressRow label="Mustakbil.com"   value={stats.jobs.by_source.mustakbil} total={stats.jobs.total} color="bg-violet-500" />
              </div>
            </div>

            {/* Applications */}
            <div>
              <h2 className="font-display font-semibold mb-4 flex items-center gap-2">
                <TrendingUp className="h-4 w-4 text-primary" />
                Applications
              </h2>
              <div className="grid gap-4 sm:grid-cols-3">
                <StatCard
                  icon={<TrendingUp className="h-5 w-5" />}
                  label="Total Applications"
                  value={stats.applications.total}
                  color="text-foreground"
                  bgColor="bg-muted"
                />
                <StatCard
                  icon={<TrendingUp className="h-5 w-5" />}
                  label="This Week"
                  value={stats.applications.this_week}
                  color="text-green-600"
                  bgColor="bg-green-100 dark:bg-green-950/30"
                />
                <StatCard
                  icon={<TrendingUp className="h-5 w-5" />}
                  label="This Month"
                  value={stats.applications.this_month}
                  color="text-blue-600"
                  bgColor="bg-blue-100 dark:bg-blue-950/30"
                />
              </div>
            </div>

            {/* Resumes */}
            <div>
              <h2 className="font-display font-semibold mb-4 flex items-center gap-2">
                <FileText className="h-4 w-4 text-primary" />
                Resume Processing
              </h2>
              <div className="rounded-xl border border-border bg-card p-5 space-y-4">
                <div className="grid grid-cols-2 sm:grid-cols-4 gap-4 pb-4 border-b border-border">
                  {[
                    { label: 'Total',      value: stats.resumes.total,      color: 'text-foreground' },
                    { label: 'Completed',  value: stats.resumes.completed,  color: 'text-green-600' },
                    { label: 'Processing', value: stats.resumes.processing, color: 'text-amber-600' },
                    { label: 'Failed',     value: stats.resumes.failed,     color: 'text-red-600' },
                  ].map(({ label, value, color }) => (
                    <div key={label} className="text-center">
                      <p className={cn('text-2xl font-display font-bold', color)}>{value}</p>
                      <p className="text-xs text-muted-foreground mt-0.5">{label}</p>
                    </div>
                  ))}
                </div>
                <ProgressRow label="Completed"  value={stats.resumes.completed}  total={stats.resumes.total} color="bg-green-500" />
                <ProgressRow label="Failed"     value={stats.resumes.failed}     total={stats.resumes.total} color="bg-red-500" />
              </div>
            </div>

            {/* SBERT / AI Engine */}
            <div>
              <h2 className="font-display font-semibold mb-4 flex items-center gap-2">
                <Brain className="h-4 w-4 text-primary" />
                AI Engine (SBERT)
              </h2>
              <div className="grid gap-4 sm:grid-cols-3">
                <StatCard
                  icon={<Zap className="h-5 w-5" />}
                  label="Cached Match Results"
                  value={stats.matching.total_cached}
                  sub="Stored in DB for instant recall"
                  color="text-primary"
                  bgColor="bg-primary/10"
                />
                <StatCard
                  icon={<Brain className="h-5 w-5" />}
                  label="Embeddings Completed"
                  value={stats.matching.embeddings_completed}
                  color="text-green-600"
                  bgColor="bg-green-100 dark:bg-green-950/30"
                />
                <StatCard
                  icon={<Brain className="h-5 w-5" />}
                  label="Embeddings Pending"
                  value={stats.matching.embeddings_pending}
                  sub="Celery Beat processes these every 30 min"
                  color="text-amber-600"
                  bgColor="bg-amber-100 dark:bg-amber-950/30"
                />
              </div>
            </div>

          </>
        )}
      </div>
    </AppLayout>
  )
}