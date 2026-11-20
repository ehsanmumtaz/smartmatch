import { useEffect, useState, useCallback } from 'react'
import {
  Plus, Pencil, Trash2, Users, Briefcase,
  TrendingUp, ArrowLeft, ToggleLeft, ToggleRight, CheckCircle,
} from 'lucide-react'
import {
  LineChart, Line, XAxis, YAxis, CartesianGrid,
  Tooltip, ResponsiveContainer, PieChart, Pie,
  Cell, Legend, BarChart, Bar,
} from 'recharts'
import { AppLayout } from '@/components/common/AppLayout'
import { ScoreBadge } from '@/components/common/ScoreBadge'
import { ShapBar } from '@/components/common/ShapBar'
import { Badge } from '@/components/common/Badge'
import { LoadingSpinner } from '@/components/common/LoadingSpinner'
import { EmptyState } from '@/components/common/EmptyState'
import { JobPostingForm } from '@/components/employer/JobPostingForm'
import type { JobFormValues } from '@/components/employer/JobPostingForm'
import dashboardService from '@/services/dashboardService'
import jobService from '@/services/jobService'
import { toast } from 'sonner'
import { cn } from '@/lib/utils'

// ─────────────────────────────────────────
// Types
// ─────────────────────────────────────────

interface DashboardJob {
  id:                 number
  title:              string
  company:            string
  location:           string
  job_type:           string
  experience_level:   string
  salary_range:       string
  status:             string
  required_skills:    string[]
  applications_count: number
  shortlisted_count:  number
  created_at:         string
  embedding_status:   string
}

interface Candidate {
  id:               number
  applicant:        number
  applicant_details: {
    id:           number
    full_name:    string
    email:        string
    location:     string | null
    linkedin_url: string | null
  }
  status:           string
  match_score:      number | null
  semantic_score:   number | null
  skill_coverage:   number | null
  shap_values:      { skill: string; value: number; has_skill: boolean }[]
  shap_explanation: string | null
  applied_at:       string
}

interface TrendPoint {
  date:  string
  count: number
}

interface DashboardStats {
  total_jobs:             number
  active_jobs:            number
  paused_jobs:            number
  closed_jobs:            number
  total_applications:     number
  applications_this_week: number
  shortlisted:            number
  interviewing:           number
  offered:                number
}

// ─────────────────────────────────────────
// Constants
// ─────────────────────────────────────────

const JOB_TYPE_LABELS: Record<string, string> = {
  full_time:  'Full-Time',
  part_time:  'Part-Time',
  contract:   'Contract',
  internship: 'Internship',
  remote:     'Remote',
  hybrid:     'Hybrid',
}

const STATUS_COLORS: Record<string, string> = {
  applied:      '#3B82F6',
  shortlisted:  '#8B5CF6',
  interviewing: '#F59E0B',
  offered:      '#10B981',
  rejected:     '#EF4444',
}

const CHART_STYLE = {
  background:   'hsl(var(--card))',
  border:       '1px solid hsl(var(--border))',
  borderRadius: '8px',
  fontSize:     '12px',
}

// ─────────────────────────────────────────
// Stat Card
// ─────────────────────────────────────────

interface StatCardProps {
  icon:   React.ReactNode
  label:  string
  value:  string | number
  sub?:   string
  color?: string
}

function StatCard({ icon, label, value, sub, color }: StatCardProps) {
  const colorClass = color || 'bg-primary/10 text-primary'
  return (
    <div className="rounded-xl border border-border bg-card p-5">
      <div className="flex items-center gap-2 text-xs font-medium text-muted-foreground mb-3">
        <div className={cn('flex h-7 w-7 items-center justify-center rounded-md', colorClass)}>
          {icon}
        </div>
        {label}
      </div>
      <div className="text-2xl font-display font-bold">{value}</div>
      {sub && <div className="mt-1 text-xs text-muted-foreground">{sub}</div>}
    </div>
  )
}

// ─────────────────────────────────────────
// Skills Demand Chart
// ─────────────────────────────────────────

function SkillsDemandChart({ jobs }: { jobs: DashboardJob[] }) {
  const skillFreq: Record<string, number> = {}
  jobs.forEach(j =>
    j.required_skills?.forEach(s => {
      skillFreq[s] = (skillFreq[s] || 0) + 1
    }),
  )

  const skillData = Object.entries(skillFreq)
    .sort((a, b) => b[1] - a[1])
    .slice(0, 8)
    .map(([skill, count]) => ({ skill, count }))

  if (skillData.length === 0) return null

  return (
    <div className="rounded-xl border border-border bg-card p-5">
      <h3 className="font-display font-semibold mb-4">Top Skills You Are Hiring For</h3>
      <ResponsiveContainer width="100%" height={260}>
        <BarChart
          data={skillData}
          layout="vertical"
          margin={{ top: 4, right: 20, left: 10, bottom: 4 }}
        >
          <CartesianGrid strokeDasharray="3 3" horizontal={false} stroke="hsl(var(--border))" />
          <XAxis
            type="number"
            allowDecimals={false}
            tick={{ fontSize: 11, fill: 'hsl(var(--muted-foreground))' }}
            axisLine={false}
            tickLine={false}
          />
          <YAxis
            type="category"
            dataKey="skill"
            width={130}
            tick={{ fontSize: 12, fill: 'hsl(var(--muted-foreground))' }}
            axisLine={false}
            tickLine={false}
            dx={-4}
          />
          <Tooltip contentStyle={CHART_STYLE} />
          <Bar
            dataKey="count"
            fill="hsl(var(--primary))"
            radius={[0, 4, 4, 0]}
            opacity={0.85}
            label={{ position: 'right', fontSize: 11, fill: 'hsl(var(--muted-foreground))' }}
          />
        </BarChart>
      </ResponsiveContainer>
    </div>
  )
}

// ─────────────────────────────────────────
// Confirm Delete Dialog
// ─────────────────────────────────────────

function ConfirmDeleteDialog({
  jobTitle,
  onConfirm,
  onCancel,
}: {
  jobTitle:  string
  onConfirm: () => void
  onCancel:  () => void
}) {
  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4">
      <div className="absolute inset-0 bg-black/60" onClick={onCancel} />
      <div className="relative w-full max-w-md rounded-2xl border border-border bg-card p-6 shadow-2xl animate-slide-up">
        <div className="flex h-12 w-12 items-center justify-center rounded-full bg-destructive/10 text-destructive mb-4">
          <Trash2 className="h-6 w-6" />
        </div>
        <h3 className="font-display text-xl font-bold">Close this job?</h3>
        <p className="mt-2 text-sm text-muted-foreground">
          This will remove{' '}
          <span className="font-semibold text-foreground">{jobTitle}</span>
          {' '}from active listings. Existing applications will be preserved.
        </p>
        <div className="mt-6 flex gap-3">
          <button
            onClick={onCancel}
            className="flex-1 rounded-lg border border-border py-2.5 text-sm font-medium hover:bg-accent transition-colors"
          >
            Cancel
          </button>
          <button
            onClick={onConfirm}
            className="flex-1 rounded-lg bg-destructive py-2.5 text-sm font-semibold text-destructive-foreground hover:bg-destructive/90 transition-colors"
          >
            Yes, Close Job
          </button>
        </div>
      </div>
    </div>
  )
}

// ─────────────────────────────────────────
// Candidate Row
// ─────────────────────────────────────────

interface CandidateRowProps {
  candidate:  Candidate
  expanded:   boolean
  onToggle:   () => void
  onStatus:   (id: number, status: string) => void
}

function CandidateRow({ candidate, expanded, onToggle, onStatus }: CandidateRowProps) {
  const c = candidate
  const initial = (c.applicant_details.full_name?.[0] || 'U').toUpperCase()

  const statusClass = cn(
    'rounded-lg border px-2.5 py-1 text-xs font-medium focus:outline-none focus:ring-1 focus:ring-ring',
    c.status === 'shortlisted'  && 'border-violet-300 bg-violet-50 text-violet-700 dark:bg-violet-950/30 dark:text-violet-400',
    c.status === 'interviewing' && 'border-amber-300 bg-amber-50 text-amber-700 dark:bg-amber-950/30 dark:text-amber-400',
    c.status === 'offered'      && 'border-green-300 bg-green-50 text-green-700 dark:bg-green-950/30 dark:text-green-400',
    c.status === 'rejected'     && 'border-red-300 bg-red-50 text-red-700 dark:bg-red-950/30 dark:text-red-400',
    c.status === 'applied'      && 'border-blue-300 bg-blue-50 text-blue-700 dark:bg-blue-950/30 dark:text-blue-400',
  )

  const matchVal    = c.match_score    !== null ? `${Math.round(c.match_score)}%`    : 'N/A'
  const semanticVal = c.semantic_score !== null ? `${Math.round(c.semantic_score)}%` : 'N/A'
  const coverageVal = c.skill_coverage !== null ? `${Math.round(c.skill_coverage)}%` : 'N/A'

  const appliedDate = new Date(c.applied_at).toLocaleDateString('en-PK', {
    day: 'numeric', month: 'short',
  })

  return (
    <div className="rounded-xl border border-border bg-card overflow-hidden">
      <div
        className="flex flex-wrap items-center gap-4 p-4 cursor-pointer hover:bg-accent/30 transition-colors"
        onClick={onToggle}
      >
        <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-full bg-primary/10 text-primary font-bold text-sm">
          {initial}
        </div>
        <div className="flex-1 min-w-0">
          <p className="font-semibold text-sm">{c.applicant_details.full_name}</p>
          <p className="text-xs text-muted-foreground">{c.applicant_details.email}</p>
        </div>
        <ScoreBadge score={c.match_score} size="sm" />
        {c.skill_coverage !== null && (
          <div className="hidden sm:block text-xs text-muted-foreground">
            {Math.round(c.skill_coverage)}% skill match
          </div>
        )}
        <div className="hidden md:block text-xs text-muted-foreground">
          {appliedDate}
        </div>
        <div onClick={e => e.stopPropagation()}>
          <select
            value={c.status}
            onChange={e => onStatus(c.id, e.target.value)}
            className={statusClass}
          >
            <option value="applied">Applied</option>
            <option value="shortlisted">Shortlisted</option>
            <option value="interviewing">Interviewing</option>
            <option value="offered">Offered</option>
            <option value="rejected">Rejected</option>
          </select>
        </div>
      </div>

      {expanded && (
        <div className="border-t border-border bg-muted/20 p-4 space-y-4">
          <div className="grid grid-cols-3 gap-3">
            {[
              { label: 'Match Score',    value: matchVal },
              { label: 'Semantic Score', value: semanticVal },
              { label: 'Skill Coverage', value: coverageVal },
            ].map(item => (
              <div key={item.label} className="rounded-lg border border-border bg-card p-3 text-center">
                <p className="text-xs text-muted-foreground">{item.label}</p>
                <p className="text-lg font-display font-bold mt-1">{item.value}</p>
              </div>
            ))}
          </div>
          {c.shap_explanation && (
            <div className="rounded-lg border border-border bg-card p-3">
              <p className="text-xs font-semibold text-primary mb-1">AI Explanation</p>
              <p className="text-xs text-muted-foreground leading-relaxed italic">
                {c.shap_explanation}
              </p>
            </div>
          )}
          {c.shap_values && c.shap_values.length > 0 && (
            <div>
              <p className="text-xs font-semibold text-muted-foreground uppercase mb-2">
                Skill Contributions
              </p>
              <ShapBar values={c.shap_values} max={6} />
            </div>
          )}
          {c.applicant_details.linkedin_url && (
            <div>
              <a
                href={c.applicant_details.linkedin_url}
                target="_blank"
                rel="noopener noreferrer"
                className="text-xs text-primary hover:underline"
              >
                View LinkedIn Profile
              </a>
            </div>
          )}
        </div>
      )}
    </div>
  )
}

// ─────────────────────────────────────────
// Candidates View
// ─────────────────────────────────────────

function CandidatesView({ job, onBack }: { job: DashboardJob; onBack: () => void }) {
  const [candidates,   setCandidates]   = useState<Candidate[]>([])
  const [loading,      setLoading]      = useState(true)
  const [expandedId,   setExpandedId]   = useState<number | null>(null)
  const [statusFilter, setStatusFilter] = useState('all')

  useEffect(() => { loadCandidates() }, [job.id])

  const loadCandidates = async () => {
    setLoading(true)
    try {
      const data = await jobService.getCandidates(job.id)
      setCandidates(data.results || [])
    } catch {
      toast.error('Failed to load candidates.')
    } finally {
      setLoading(false)
    }
  }

  const updateStatus = async (appId: number, newStatus: string) => {
    try {
      await jobService.updateApplicationStatus(appId, newStatus)
      setCandidates(prev => prev.map(c => c.id === appId ? { ...c, status: newStatus } : c))
      toast.success(`Candidate marked as ${newStatus}.`)
    } catch {
      toast.error('Failed to update status.')
    }
  }

  const filterOptions = ['all', 'applied', 'shortlisted', 'interviewing', 'offered', 'rejected']
  const filtered = statusFilter === 'all' ? candidates : candidates.filter(c => c.status === statusFilter)
  const countText = `${candidates.length} application${candidates.length !== 1 ? 's' : ''}`
  const companyText = job.company ? ` - ${job.company}` : ''

  return (
    <div className="space-y-5">
      <button
        onClick={onBack}
        className="flex items-center gap-1.5 text-sm text-muted-foreground hover:text-foreground transition-colors"
      >
        <ArrowLeft className="h-4 w-4" />
        Back to Dashboard
      </button>

      <div>
        <h2 className="font-display text-xl font-bold">
          Candidates for {job.title}
        </h2>
        <p className="text-sm text-muted-foreground mt-0.5">
          {countText}{companyText}
        </p>
      </div>

      <div className="flex flex-wrap gap-2">
        {filterOptions.map(s => (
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
            {s === 'all' ? 'All' : s}
          </button>
        ))}
      </div>

      {loading ? (
        <div className="flex items-center justify-center py-12">
          <LoadingSpinner size="lg" />
        </div>
      ) : filtered.length === 0 ? (
        <EmptyState
          icon={<Users className="h-8 w-8" />}
          title="No candidates yet"
          description="Candidates who apply to this job will appear here with their AI match scores."
        />
      ) : (
        <div className="space-y-3">
          {filtered.map(c => (
            <CandidateRow
              key={c.id}
              candidate={c}
              expanded={expandedId === c.id}
              onToggle={() => setExpandedId(expandedId === c.id ? null : c.id)}
              onStatus={updateStatus}
            />
          ))}
        </div>
      )}
    </div>
  )
}

// ─────────────────────────────────────────
// Job Table Row
// ─────────────────────────────────────────

interface JobRowProps {
  job:       DashboardJob
  onEdit:    (job: DashboardJob) => void
  onToggle:  (job: DashboardJob) => void
  onDelete:  (job: DashboardJob) => void
  onView:    (job: DashboardJob) => void
}

function JobTableRow({ job, onEdit, onToggle, onDelete, onView }: JobRowProps) {
  const canToggle = job.status === 'active' || job.status === 'paused'
  const statusDot = cn(
    'h-1.5 w-1.5 rounded-full',
    job.status === 'active' ? 'bg-green-500' :
    job.status === 'paused' ? 'bg-amber-500' :
    'bg-muted-foreground',
  )
  const postedDate = new Date(job.created_at).toLocaleDateString('en-PK', {
    day: 'numeric', month: 'short',
  })
  const companyLine = job.company + (job.location ? ` - ${job.location}` : '')
  const toggleTitle = job.status === 'active' ? 'Pause job' : 'Activate job'
  const toggleIcon = job.status === 'active'
    ? <ToggleRight className="h-4 w-4" />
    : <ToggleLeft className="h-4 w-4" />
  const toggleColor = job.status === 'active'
    ? 'text-green-600 hover:bg-green-50 dark:hover:bg-green-950/30'
    : 'text-amber-600 hover:bg-amber-50 dark:hover:bg-amber-950/30'

  return (
    <tr className="hover:bg-muted/20 transition-colors">
      <td className="px-4 py-3">
        <div>
          <p className="font-medium truncate max-w-[200px]">{job.title}</p>
          <p className="text-xs text-muted-foreground">{companyLine}</p>
        </div>
      </td>
      <td className="px-4 py-3">
        <Badge variant="outline" className="text-[11px] whitespace-nowrap">
          {JOB_TYPE_LABELS[job.job_type] || job.job_type}
        </Badge>
      </td>
      <td className="px-4 py-3 text-xs capitalize text-muted-foreground">
        {job.experience_level}
      </td>
      <td className="px-4 py-3">
        <button
          onClick={() => onView(job)}
          className="flex items-center gap-1.5 rounded-full bg-primary/10 px-2.5 py-1 text-xs font-bold text-primary hover:bg-primary/20 transition-colors"
        >
          <Users className="h-3 w-3" />
          {job.applications_count}
        </button>
      </td>
      <td className="px-4 py-3">
        <div className="flex items-center gap-1.5 text-xs">
          <div className={statusDot} />
          <span className="capitalize">{job.status}</span>
        </div>
      </td>
      <td className="px-4 py-3 text-xs text-muted-foreground whitespace-nowrap">
        {postedDate}
      </td>
      <td className="px-4 py-3">
        <div className="flex items-center gap-1">
          <button
            onClick={() => onEdit(job)}
            className="flex h-7 w-7 items-center justify-center rounded-md text-muted-foreground hover:bg-accent hover:text-foreground transition-colors"
            title="Edit job"
          >
            <Pencil className="h-3.5 w-3.5" />
          </button>
          {canToggle && (
            <button
              onClick={() => onToggle(job)}
              className={cn('flex h-7 w-7 items-center justify-center rounded-md transition-colors', toggleColor)}
              title={toggleTitle}
            >
              {toggleIcon}
            </button>
          )}
          <button
            onClick={() => onDelete(job)}
            className="flex h-7 w-7 items-center justify-center rounded-md text-muted-foreground hover:bg-destructive/10 hover:text-destructive transition-colors"
            title="Close job"
          >
            <Trash2 className="h-3.5 w-3.5" />
          </button>
        </div>
      </td>
    </tr>
  )
}

// ─────────────────────────────────────────
// Main Employer Dashboard
// ─────────────────────────────────────────

export default function EmployerDashboard() {
  const [jobs,           setJobs]           = useState<DashboardJob[]>([])
  const [stats,          setStats]          = useState<DashboardStats | null>(null)
  const [trend,          setTrend]          = useState<TrendPoint[]>([])
  const [unread,         setUnread]         = useState(0)
  const [loading,        setLoading]        = useState(true)
  const [showForm,       setShowForm]       = useState(false)
  const [editingJob,     setEditingJob]     = useState<DashboardJob | null>(null)
  const [deletingJob,    setDeletingJob]    = useState<DashboardJob | null>(null)
  const [viewCandidates, setViewCandidates] = useState<DashboardJob | null>(null)

  const loadDashboard = useCallback(async () => {
    setLoading(true)
    try {
      const data = await dashboardService.getEmployerDashboard()
      setJobs(data.jobs || [])
      setStats(data.stats || null)
      setTrend(data.weekly_trend || [])
      setUnread(data.unread_notifications || 0)
    } catch {
      toast.error('Failed to load dashboard.')
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => { loadDashboard() }, [loadDashboard])

  const handleFormSubmit = async (data: JobFormValues) => {
    try {
      if (editingJob) {
        await jobService.updateJob(editingJob.id, {
          title:            data.title,
          company:          data.company,
          location:         data.location,
          job_type:         data.job_type,
          experience_level: data.experience_level,
          salary_range:     data.salary_range,
          description:      data.description,
          required_skills:  data.required_skills,
        })
        toast.success('Job updated successfully.')
      } else {
        await jobService.postJob({
          title:            data.title,
          company:          data.company || '',
          location:         data.location,
          job_type:         data.job_type,
          experience_level: data.experience_level,
          salary_range:     data.salary_range || '',
          description:      data.description,
          required_skills:  data.required_skills,
        })
        toast.success('Job published! AI matching will begin shortly.')
      }
      setEditingJob(null)
      setShowForm(false)
      loadDashboard()
    } catch {
      toast.error('Failed to save job. Please try again.')
    }
  }

  const handleDelete = async () => {
    if (!deletingJob) return
    try {
      await jobService.deleteJob(deletingJob.id)
      toast.success('Job closed successfully.')
      setDeletingJob(null)
      loadDashboard()
    } catch {
      toast.error('Failed to close job.')
      setDeletingJob(null)
    }
  }

  const handleToggle = async (job: DashboardJob) => {
    try {
      const res = await jobService.toggleJobStatus(job.id)
      toast.success(res.message)
      loadDashboard()
    } catch {
      toast.error('Failed to toggle job status.')
    }
  }

  const pieData = stats ? [
    {
      name:  'Applied',
      value: Math.max(0, stats.total_applications - stats.shortlisted - stats.interviewing - stats.offered),
      color: STATUS_COLORS.applied,
    },
    { name: 'Shortlisted',  value: stats.shortlisted,  color: STATUS_COLORS.shortlisted  },
    { name: 'Interviewing', value: stats.interviewing, color: STATUS_COLORS.interviewing },
    { name: 'Offered',      value: stats.offered,      color: STATUS_COLORS.offered      },
  ].filter(d => d.value > 0) : []

  const showCharts = stats !== null && stats.total_applications > 0

  // ── Loading ─────────────────────────────
  if (loading) {
    return (
      <AppLayout role="employer" unreadCount={unread}>
        <div className="flex h-full items-center justify-center">
          <div className="flex flex-col items-center gap-3">
            <LoadingSpinner size="lg" />
            <p className="text-sm text-muted-foreground">Loading employer dashboard...</p>
          </div>
        </div>
      </AppLayout>
    )
  }

  // ── Candidates view ──────────────────────
  if (viewCandidates) {
    return (
      <AppLayout role="employer" unreadCount={unread}>
        <div className="p-4 sm:p-6 max-w-5xl mx-auto">
          <CandidatesView job={viewCandidates} onBack={() => setViewCandidates(null)} />
        </div>
      </AppLayout>
    )
  }

  // ── Main dashboard ───────────────────────
  const initialFormValues = editingJob ? {
    title:            editingJob.title,
    company:          editingJob.company,
    location:         editingJob.location,
    job_type:         editingJob.job_type         as JobFormValues['job_type'],
    experience_level: editingJob.experience_level as JobFormValues['experience_level'],
    salary_range:     editingJob.salary_range,
    description:      '',
    required_skills:  editingJob.required_skills,
  } : undefined

  return (
    <AppLayout role="employer" unreadCount={unread}>
      <div className="p-4 sm:p-6 space-y-6 max-w-7xl mx-auto">

        {/* Header */}
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div>
            <h1 className="font-display text-2xl font-bold">Employer Dashboard</h1>
            <p className="text-sm text-muted-foreground mt-0.5">
              Manage job postings and review AI-matched candidates.
            </p>
          </div>
          <button
            onClick={() => { setEditingJob(null); setShowForm(true) }}
            className="flex items-center gap-2 rounded-lg bg-primary px-4 py-2.5 text-sm font-semibold text-primary-foreground hover:bg-primary/90 transition-colors"
          >
            <Plus className="h-4 w-4" />
            Post a New Job
          </button>
        </div>

        {/* Stats */}
        {stats && (
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
            <StatCard
              icon={<Briefcase className="h-4 w-4" />}
              label="Active Jobs"
              value={stats.active_jobs}
              sub={`${stats.paused_jobs} paused, ${stats.closed_jobs} closed`}
              color="bg-primary/10 text-primary"
            />
            <StatCard
              icon={<Users className="h-4 w-4" />}
              label="Total Applications"
              value={stats.total_applications}
              sub={`${stats.applications_this_week} this week`}
              color="bg-violet-100 text-violet-600 dark:bg-violet-950/40 dark:text-violet-400"
            />
            <StatCard
              icon={<CheckCircle className="h-4 w-4" />}
              label="Shortlisted"
              value={stats.shortlisted}
              sub={`${stats.interviewing} interviewing`}
              color="bg-amber-100 text-amber-600 dark:bg-amber-950/40 dark:text-amber-400"
            />
            <StatCard
              icon={<TrendingUp className="h-4 w-4" />}
              label="Offers Extended"
              value={stats.offered}
              sub="Total job offers"
              color="bg-green-100 text-green-600 dark:bg-green-950/40 dark:text-green-400"
            />
          </div>
        )}

        {/* Charts */}
        {showCharts && (
          <div className="grid gap-4 lg:grid-cols-[1fr_340px]">
            <div className="rounded-xl border border-border bg-card p-5">
              <h3 className="font-display font-semibold mb-4">Applications This Week</h3>
              <ResponsiveContainer width="100%" height={180}>
                <LineChart data={trend}>
                  <CartesianGrid strokeDasharray="3 3" stroke="hsl(var(--border))" />
                  <XAxis
                    dataKey="date"
                    tick={{ fontSize: 11, fill: 'hsl(var(--muted-foreground))' }}
                    axisLine={false}
                    tickLine={false}
                  />
                  <YAxis
                    tick={{ fontSize: 11, fill: 'hsl(var(--muted-foreground))' }}
                    axisLine={false}
                    tickLine={false}
                    allowDecimals={false}
                  />
                  <Tooltip contentStyle={CHART_STYLE} />
                  <Line
                    type="monotone"
                    dataKey="count"
                    stroke="hsl(var(--primary))"
                    strokeWidth={2.5}
                    dot={{ fill: 'hsl(var(--primary))', r: 4 }}
                    name="Applications"
                  />
                </LineChart>
              </ResponsiveContainer>
            </div>

            <div className="rounded-xl border border-border bg-card p-5">
              <h3 className="font-display font-semibold mb-4">Status Breakdown</h3>
              {pieData.length > 0 ? (
                <ResponsiveContainer width="100%" height={180}>
                  <PieChart>
                    <Pie
                      data={pieData}
                      cx="50%"
                      cy="50%"
                      innerRadius={50}
                      outerRadius={75}
                      paddingAngle={3}
                      dataKey="value"
                    >
                      {pieData.map((entry, i) => (
                        <Cell key={i} fill={entry.color} />
                      ))}
                    </Pie>
                    <Tooltip contentStyle={CHART_STYLE} />
                    <Legend iconSize={8} iconType="circle" wrapperStyle={{ fontSize: '11px' }} />
                  </PieChart>
                </ResponsiveContainer>
              ) : (
                <div className="flex h-44 items-center justify-center text-sm text-muted-foreground">
                  No application data yet
                </div>
              )}
            </div>
          </div>
        )}

        {/* Jobs Table */}
        <div className="rounded-xl border border-border bg-card overflow-hidden">
          <div className="flex items-center justify-between border-b border-border px-5 py-4">
            <h3 className="font-display font-semibold">My Job Listings</h3>
            <span className="text-xs text-muted-foreground">{jobs.length} total</span>
          </div>

          {jobs.length === 0 ? (
            <EmptyState
              icon={<Briefcase className="h-8 w-8" />}
              title="No jobs posted yet"
              description="Post your first job listing to start receiving AI-matched applications."
              action={
                <button
                  onClick={() => { setEditingJob(null); setShowForm(true) }}
                  className="flex items-center gap-2 rounded-lg bg-primary px-4 py-2 text-sm font-semibold text-primary-foreground hover:bg-primary/90"
                >
                  <Plus className="h-4 w-4" />
                  Post a Job
                </button>
              }
            />
          ) : (
            <div className="overflow-x-auto">
              <table className="w-full text-sm">
                <thead>
                  <tr className="border-b border-border bg-muted/30">
                    {['Job Title', 'Type', 'Level', 'Applications', 'Status', 'Posted', 'Actions'].map(h => (
                      <th
                        key={h}
                        className="whitespace-nowrap px-4 py-3 text-left text-xs font-semibold text-muted-foreground"
                      >
                        {h}
                      </th>
                    ))}
                  </tr>
                </thead>
                <tbody className="divide-y divide-border">
                  {jobs.map(job => (
                    <JobTableRow
                      key={job.id}
                      job={job}
                      onEdit={j => { setEditingJob(j); setShowForm(true) }}
                      onToggle={handleToggle}
                      onDelete={setDeletingJob}
                      onView={setViewCandidates}
                    />
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>

        {/* Skills demand chart */}
        {jobs.length > 0 && <SkillsDemandChart jobs={jobs} />}

      </div>

      {/* Job posting form */}
      <JobPostingForm
        open={showForm}
        onClose={() => { setShowForm(false); setEditingJob(null) }}
        onSubmit={handleFormSubmit}
        isEditing={!!editingJob}
        initial={initialFormValues}
      />

      {/* Confirm delete */}
      {deletingJob && (
        <ConfirmDeleteDialog
          jobTitle={deletingJob.title}
          onConfirm={handleDelete}
          onCancel={() => setDeletingJob(null)}
        />
      )}

    </AppLayout>
  )
}