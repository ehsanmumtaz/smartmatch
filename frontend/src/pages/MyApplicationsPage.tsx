import { useEffect, useState } from 'react'
import {
  Briefcase, Clock, CheckCircle2, XCircle,
  Trophy, Bookmark, ArrowUpRight, Filter,
} from 'lucide-react'
import { AppLayout } from '@/components/common/AppLayout'
import { ScoreBadge } from '@/components/common/ScoreBadge'
import { LoadingSpinner } from '@/components/common/LoadingSpinner'
import { EmptyState } from '@/components/common/EmptyState'
import { Badge } from '@/components/common/Badge'
import { useNavigate } from 'react-router-dom'
import dashboardService from '@/services/dashboardService'
import jobService from '@/services/jobService'
import { toast } from 'sonner'
import { cn } from '@/lib/utils'

// ─────────────────────────────────────────
// Types
// ─────────────────────────────────────────

interface ApplicationRecord {
  application_id:   number
  status:           string
  match_score:      number | null
  semantic_score:   number | null
  skill_coverage:   number | null
  shap_explanation: string | null
  applied_at:       string
  updated_at:       string
  job: {
    id:               number
    title:            string
    company:          string
    location:         string
    job_type:         string
    experience_level: string
    salary_range:     string
    required_skills:  string[]
    job_status:       string
  }
}

// ─────────────────────────────────────────
// Status config
// ─────────────────────────────────────────

const STATUS_CONFIG: Record<string, {
  label: string
  color: string
  icon:  React.ReactNode
}> = {
  applied: {
    label: 'Applied',
    color: 'bg-blue-100 text-blue-700 dark:bg-blue-950/30 dark:text-blue-400',
    icon:  <Briefcase className="h-3.5 w-3.5" />,
  },
  saved: {
    label: 'Saved',
    color: 'bg-muted text-muted-foreground',
    icon:  <Bookmark className="h-3.5 w-3.5" />,
  },
  shortlisted: {
    label: 'Shortlisted',
    color: 'bg-violet-100 text-violet-700 dark:bg-violet-950/30 dark:text-violet-400',
    icon:  <CheckCircle2 className="h-3.5 w-3.5" />,
  },
  interviewing: {
    label: 'Interviewing',
    color: 'bg-amber-100 text-amber-700 dark:bg-amber-950/30 dark:text-amber-400',
    icon:  <Clock className="h-3.5 w-3.5" />,
  },
  offered: {
    label: 'Offered',
    color: 'bg-green-100 text-green-700 dark:bg-green-950/30 dark:text-green-400',
    icon:  <Trophy className="h-3.5 w-3.5" />,
  },
  rejected: {
    label: 'Rejected',
    color: 'bg-red-100 text-red-700 dark:bg-red-950/30 dark:text-red-400',
    icon:  <XCircle className="h-3.5 w-3.5" />,
  },
  withdrawn: {
    label: 'Withdrawn',
    color: 'bg-muted text-muted-foreground',
    icon:  <XCircle className="h-3.5 w-3.5" />,
  },
}

const JOB_TYPE_LABELS: Record<string, string> = {
  full_time: 'Full-Time', part_time: 'Part-Time',
  contract: 'Contract', internship: 'Internship',
  remote: 'Remote', hybrid: 'Hybrid',
}

// ─────────────────────────────────────────
// Stats row
// ─────────────────────────────────────────

function StatsRow({ applications }: { applications: ApplicationRecord[] }) {
  const counts = {
    applied:      applications.filter(a => a.status === 'applied').length,
    shortlisted:  applications.filter(a => a.status === 'shortlisted').length,
    interviewing: applications.filter(a => a.status === 'interviewing').length,
    offered:      applications.filter(a => a.status === 'offered').length,
    rejected:     applications.filter(a => a.status === 'rejected').length,
  }

  const items = [
    { label: 'Applied',      value: counts.applied,      color: 'text-blue-600' },
    { label: 'Shortlisted',  value: counts.shortlisted,  color: 'text-violet-600' },
    { label: 'Interviewing', value: counts.interviewing, color: 'text-amber-600' },
    { label: 'Offered',      value: counts.offered,      color: 'text-green-600' },
    { label: 'Rejected',     value: counts.rejected,     color: 'text-red-500' },
  ]

  return (
    <div className="grid grid-cols-2 sm:grid-cols-5 gap-3">
      {items.map(({ label, value, color }) => (
        <div key={label} className="rounded-xl border border-border bg-card p-4 text-center">
          <p className={cn('text-2xl font-display font-bold', color)}>{value}</p>
          <p className="text-xs text-muted-foreground mt-0.5">{label}</p>
        </div>
      ))}
    </div>
  )
}

// ─────────────────────────────────────────
// Application Card
// ─────────────────────────────────────────

function ApplicationCard({
  app,
  onWithdraw,
}: {
  app:        ApplicationRecord
  onWithdraw: (id: number) => void
}) {
  const navigate  = useNavigate()
  const cfg       = STATUS_CONFIG[app.status] ?? STATUS_CONFIG.applied
  const canWithdraw = ['applied', 'saved'].includes(app.status)

  const jobTypeLabel = JOB_TYPE_LABELS[app.job.job_type] ?? app.job.job_type

  return (
    <div className="rounded-xl border border-border bg-card p-5 hover:shadow-md transition-shadow">
      <div className="flex items-start justify-between gap-4">
        {/* Left — job info */}
        <div className="flex-1 min-w-0">
          <div className="flex items-center gap-2 flex-wrap">
            <h3 className="font-display font-semibold text-base truncate">
              {app.job.title}
            </h3>
            {app.job.job_status !== 'active' && (
              <span className="text-[10px] bg-destructive/10 text-destructive px-1.5 py-0.5 rounded">
                Job Closed
              </span>
            )}
          </div>

          <div className="mt-1 flex flex-wrap items-center gap-x-3 gap-y-1 text-sm text-muted-foreground">
            <span>{app.job.company}</span>
            <span className="hidden sm:inline">•</span>
            <span>{app.job.location}</span>
          </div>

          <div className="mt-2 flex flex-wrap items-center gap-2">
            <span className={cn('flex items-center gap-1 rounded-full px-2.5 py-0.5 text-xs font-semibold', cfg.color)}>
              {cfg.icon}
              {cfg.label}
            </span>
            <Badge variant="outline" className="text-[11px]">
              {jobTypeLabel}
            </Badge>
            {app.job.salary_range && app.job.salary_range !== 'Competitive' && (
              <span className="text-xs text-muted-foreground">{app.job.salary_range}</span>
            )}
          </div>

          {/* SHAP explanation */}
          {app.shap_explanation && (
            <p className="mt-2 text-xs text-muted-foreground italic leading-relaxed line-clamp-2">
              {app.shap_explanation}
            </p>
          )}

          {/* Dates */}
          <div className="mt-3 flex gap-4 text-xs text-muted-foreground">
            <span>Applied: {new Date(app.applied_at).toLocaleDateString('en-PK', { day: 'numeric', month: 'short', year: 'numeric' })}</span>
            {app.updated_at !== app.applied_at && (
              <span>Updated: {new Date(app.updated_at).toLocaleDateString('en-PK', { day: 'numeric', month: 'short' })}</span>
            )}
          </div>
        </div>

        {/* Right — score + actions */}
        <div className="flex flex-col items-end gap-3 shrink-0">
          <ScoreBadge score={app.match_score} size="md" />

          {app.skill_coverage !== null && (
            <span className="text-xs text-muted-foreground">
              {Math.round(app.skill_coverage)}% skill match
            </span>
          )}

          <div className="flex gap-2">
            <button
              onClick={() => navigate(`/job/${app.job.id}`)}
              className="flex items-center gap-1 rounded-lg border border-border px-2.5 py-1.5 text-xs font-medium hover:bg-accent transition-colors"
            >
              <ArrowUpRight className="h-3.5 w-3.5" />
              View Job
            </button>
            {canWithdraw && (
              <button
                onClick={() => onWithdraw(app.application_id)}
                className="rounded-lg border border-destructive/30 px-2.5 py-1.5 text-xs font-medium text-destructive hover:bg-destructive/10 transition-colors"
              >
                Withdraw
              </button>
            )}
          </div>
        </div>
      </div>
    </div>
  )
}

// ─────────────────────────────────────────
// MAIN PAGE
// ─────────────────────────────────────────

export default function MyApplicationsPage() {
  const [applications, setApplications] = useState<ApplicationRecord[]>([])
  const [loading,      setLoading]      = useState(true)
  const [statusFilter, setStatusFilter] = useState('all')
  const [sortBy,       setSortBy]       = useState('-applied_at')

  useEffect(() => {
    loadApplications()
  }, [sortBy])

  const loadApplications = async () => {
    setLoading(true)
    try {
      const data = await dashboardService.getApplications(undefined, sortBy)
      setApplications(data.results || [])
    } catch {
      toast.error('Failed to load applications.')
    } finally {
      setLoading(false)
    }
  }

  const handleWithdraw = async (appId: number) => {
    try {
      await jobService.withdrawApplication(appId)
      setApplications(prev =>
        prev.map(a => a.application_id === appId ? { ...a, status: 'withdrawn' } : a),
      )
      toast.success('Application withdrawn.')
    } catch {
      toast.error('Could not withdraw application.')
    }
  }

  const filtered = statusFilter === 'all'
    ? applications
    : applications.filter(a => a.status === statusFilter)

  const activeApps = applications.filter(a => !['saved', 'withdrawn'].includes(a.status))

  if (loading) {
    return (
      <AppLayout role="job_seeker">
        <div className="flex h-full items-center justify-center">
          <LoadingSpinner size="lg" />
        </div>
      </AppLayout>
    )
  }

  return (
    <AppLayout role="job_seeker">
      <div className="p-4 sm:p-6 max-w-5xl mx-auto space-y-6">

        {/* Header */}
        <div>
          <h1 className="font-display text-2xl font-bold">My Applications</h1>
          <p className="text-sm text-muted-foreground mt-0.5">
            Track all your job applications and their statuses.
          </p>
        </div>

        {/* Stats */}
        {activeApps.length > 0 && <StatsRow applications={activeApps} />}

        {/* Filters */}
        <div className="flex flex-wrap items-center gap-3">
          <div className="flex flex-wrap gap-1.5">
            {['all', 'applied', 'shortlisted', 'interviewing', 'offered', 'rejected', 'saved', 'withdrawn'].map(s => {
              const cfg = STATUS_CONFIG[s]
              return (
                <button
                  key={s}
                  onClick={() => setStatusFilter(s)}
                  className={cn(
                    'rounded-full px-3 py-1 text-xs font-medium transition-colors capitalize',
                    statusFilter === s
                      ? 'bg-primary text-primary-foreground'
                      : 'border border-border hover:bg-accent',
                  )}
                >
                  {cfg?.label ?? 'All'}
                  {s !== 'all' && (
                    <span className="ml-1.5 opacity-70">
                      ({applications.filter(a => a.status === s).length})
                    </span>
                  )}
                </button>
              )
            })}
          </div>

          <div className="ml-auto">
            <select
              value={sortBy}
              onChange={e => setSortBy(e.target.value)}
              className="rounded-lg border border-input bg-background px-3 py-1.5 text-sm focus:outline-none focus:ring-2 focus:ring-ring"
            >
              <option value="-applied_at">Newest First</option>
              <option value="applied_at">Oldest First</option>
              <option value="-match_score">Best Match First</option>
            </select>
          </div>
        </div>

        {/* Applications list */}
        {filtered.length === 0 ? (
          <EmptyState
            icon={<Briefcase className="h-8 w-8" />}
            title={statusFilter === 'all' ? 'No applications yet' : `No ${statusFilter} applications`}
            description={
              statusFilter === 'all'
                ? 'Browse jobs on your dashboard and apply to start tracking your applications here.'
                : `You have no applications with "${statusFilter}" status.`
            }
            action={
              statusFilter !== 'all' ? (
                <button
                  onClick={() => setStatusFilter('all')}
                  className="rounded-lg bg-primary px-4 py-2 text-sm font-medium text-white hover:bg-primary/90"
                >
                  Show All
                </button>
              ) : undefined
            }
          />
        ) : (
          <div className="space-y-4">
            <p className="text-xs text-muted-foreground">
              Showing {filtered.length} application{filtered.length !== 1 ? 's' : ''}
            </p>
            {filtered.map(app => (
              <ApplicationCard
                key={app.application_id}
                app={app}
                onWithdraw={handleWithdraw}
              />
            ))}
          </div>
        )}

      </div>
    </AppLayout>
  )
}