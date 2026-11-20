import { useEffect, useState, useCallback } from 'react'
import { useNavigate } from 'react-router-dom'
import { Users, ChevronDown, ChevronUp, MessageSquare, Download } from 'lucide-react'
import { AppLayout } from '@/components/common/AppLayout'
import { ScoreBadge } from '@/components/common/ScoreBadge'
import { ShapBar } from '@/components/common/ShapBar'
import { LoadingSpinner } from '@/components/common/LoadingSpinner'
import { EmptyState } from '@/components/common/EmptyState'
import dashboardService from '@/services/dashboardService'
import jobService from '@/services/jobService'
import api from '@/services/api'
import { toast } from 'sonner'
import { cn } from '@/lib/utils'

interface Job {
  id: number; title: string; company: string; applications_count: number
}
interface Candidate {
  id: number
  applicant_details: {
    id: number          // seeker's user ID — needed for messaging
    full_name: string
    email: string
    linkedin_url: string | null
  }
  status: string
  match_score: number | null
  semantic_score: number | null
  skill_coverage: number | null
  shap_values: { skill: string; value: number; has_skill: boolean }[]
  shap_explanation: string | null
  applied_at: string
}

const STATUS_COLORS: Record<string, string> = {
  applied:      'border-blue-300 bg-blue-50 text-blue-700 dark:bg-blue-950/30 dark:text-blue-400',
  shortlisted:  'border-violet-300 bg-violet-50 text-violet-700 dark:bg-violet-950/30 dark:text-violet-400',
  interviewing: 'border-amber-300 bg-amber-50 text-amber-700 dark:bg-amber-950/30 dark:text-amber-400',
  offered:      'border-green-300 bg-green-50 text-green-700 dark:bg-green-950/30 dark:text-green-400',
  rejected:     'border-red-300 bg-red-50 text-red-700 dark:bg-red-950/30 dark:text-red-400',
}

interface CandidateRowProps {
  c: Candidate
  jobId: number
  onStatus:   (id: number, s: string) => void
  onMessage:  (applicantUserId: number, jobId: number) => void
  onDownload: (applicationId: number, name: string) => void
}

function CandidateRow({ c, jobId, onStatus, onMessage, onDownload }: CandidateRowProps) {
  const [expanded, setExpanded] = useState(false)
  const initial = (c.applicant_details.full_name?.[0] || 'U').toUpperCase()
  const appliedDate = new Date(c.applied_at).toLocaleDateString('en-PK', { day: 'numeric', month: 'short' })

  return (
    <div className="rounded-xl border border-border bg-card overflow-hidden">
      <div
        className="flex flex-wrap items-center gap-4 p-4 cursor-pointer hover:bg-accent/30 transition-colors"
        onClick={() => setExpanded(e => !e)}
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
          <span className="hidden sm:block text-xs text-muted-foreground">
            {Math.round(c.skill_coverage)}% skill match
          </span>
        )}
        <span className="hidden md:block text-xs text-muted-foreground">{appliedDate}</span>
        <div onClick={e => e.stopPropagation()}>
          <select
            value={c.status}
            onChange={e => onStatus(c.id, e.target.value)}
            className={cn('rounded-lg border px-2.5 py-1 text-xs font-medium focus:outline-none', STATUS_COLORS[c.status] || '')}
          >
            <option value="applied">Applied</option>
            <option value="shortlisted">Shortlisted</option>
            <option value="interviewing">Interviewing</option>
            <option value="offered">Offered</option>
            <option value="rejected">Rejected</option>
          </select>
        </div>
        <button className="flex h-7 w-7 items-center justify-center rounded-md hover:bg-muted text-muted-foreground">
          {expanded ? <ChevronUp className="h-4 w-4" /> : <ChevronDown className="h-4 w-4" />}
        </button>
      </div>

      {expanded && (
        <div className="border-t border-border bg-muted/20 p-4 space-y-4">
          <div className="grid grid-cols-3 gap-3">
            {[
              { label: 'Match Score',    value: c.match_score    !== null ? `${Math.round(c.match_score)}%`    : 'N/A' },
              { label: 'Semantic Score', value: c.semantic_score !== null ? `${Math.round(c.semantic_score)}%` : 'N/A' },
              { label: 'Skill Coverage', value: c.skill_coverage !== null ? `${Math.round(c.skill_coverage)}%` : 'N/A' },
            ].map(({ label, value }) => (
              <div key={label} className="rounded-lg border border-border bg-card p-3 text-center">
                <p className="text-xs text-muted-foreground">{label}</p>
                <p className="text-lg font-display font-bold mt-1">{value}</p>
              </div>
            ))}
          </div>

          {c.shap_explanation && (
            <div className="rounded-lg border border-border bg-card p-3">
              <p className="text-xs font-semibold text-primary mb-1">AI Explanation</p>
              <p className="text-xs text-muted-foreground italic">{c.shap_explanation}</p>
            </div>
          )}

          {c.shap_values && c.shap_values.length > 0 && (
            <div>
              <p className="text-xs font-semibold text-muted-foreground uppercase mb-2">Skill Contributions</p>
              <ShapBar values={c.shap_values} max={6} />
            </div>
          )}

          {/* Action buttons */}
          <div className="flex flex-wrap items-center gap-2 pt-1">
            {/* Message button */}
            <button
              onClick={() => onMessage(c.applicant_details.id, jobId)}
              className="flex items-center gap-1.5 rounded-lg border border-border bg-card px-3 py-1.5 text-xs font-medium hover:bg-accent transition-colors"
            >
              <MessageSquare className="h-3.5 w-3.5" />
              Message
            </button>

            {/* Download CV button */}
            <button
              onClick={() => onDownload(c.id, c.applicant_details.full_name)}
              className="flex items-center gap-1.5 rounded-lg border border-primary/30 bg-primary/5 text-primary px-3 py-1.5 text-xs font-medium hover:bg-primary/10 transition-colors"
            >
              <Download className="h-3.5 w-3.5" />
              Download CV
            </button>

            {/* LinkedIn link */}
            {c.applicant_details.linkedin_url && (
              <a
                href={c.applicant_details.linkedin_url}
                target="_blank"
                rel="noopener noreferrer"
                className="text-xs text-primary hover:underline px-1"
              >
                View LinkedIn →
              </a>
            )}
          </div>
        </div>
      )}
    </div>
  )
}

export default function EmployerCandidatesPage() {
  const navigate = useNavigate()
  const [jobs,         setJobs]         = useState<Job[]>([])
  const [selectedJob,  setSelectedJob]  = useState<Job | null>(null)
  const [candidates,   setCandidates]   = useState<Candidate[]>([])
  const [loading,      setLoading]      = useState(true)
  const [candLoading,  setCandLoading]  = useState(false)
  const [statusFilter, setStatusFilter] = useState('all')

  const loadJobs = useCallback(async () => {
    setLoading(true)
    try {
      const data = await dashboardService.getEmployerDashboard()
      const jobList = (data.jobs || []) as Job[]
      setJobs(jobList)
      if (jobList.length > 0) {
        setSelectedJob(jobList[0])
        loadCandidates(jobList[0].id)
      }
    } catch { toast.error('Failed to load jobs.') }
    finally { setLoading(false) }
  }, [])

  useEffect(() => { loadJobs() }, [loadJobs])

  const loadCandidates = async (jobId: number) => {
    setCandLoading(true)
    try {
      const data = await jobService.getCandidates(jobId)
      setCandidates(data.results || [])
    } catch { toast.error('Failed to load candidates.') }
    finally { setCandLoading(false) }
  }

  const handleJobSelect = (job: Job) => {
    setSelectedJob(job)
    setStatusFilter('all')
    loadCandidates(job.id)
  }

  const handleStatusChange = async (appId: number, newStatus: string) => {
    try {
      await jobService.updateApplicationStatus(appId, newStatus)
      setCandidates(prev => prev.map(c => c.id === appId ? { ...c, status: newStatus } : c))
      toast.success(`Candidate marked as ${newStatus}.`)
    } catch { toast.error('Failed to update status.') }
  }

  // Start or open a conversation with a candidate
  const handleMessage = async (applicantUserId: number, jobId: number) => {
    try {
      const res = await api.post('/messaging/start/', {
        other_user_id: applicantUserId,
        job_id:        jobId,
      })
      navigate(`/messages/${res.data.conversation_id}`)
    } catch {
      toast.error('Could not start conversation.')
    }
  }

  // Download the candidate's resume PDF
  const handleDownload = async (applicationId: number, name: string) => {
    try {
      const res = await api.get(`/jobs/applications/${applicationId}/resume/`, {
        responseType: 'blob',
      })
      const url  = URL.createObjectURL(res.data)
      const link = document.createElement('a')
      link.href     = url
      link.download = `Resume_${name.replace(/\s+/g, '_')}.pdf`
      document.body.appendChild(link)
      link.click()
      document.body.removeChild(link)
      URL.revokeObjectURL(url)
      toast.success('Resume downloaded.')
    } catch {
      toast.error('Resume not available for this candidate.')
    }
  }

  const filtered = statusFilter === 'all'
    ? candidates
    : candidates.filter(c => c.status === statusFilter)

  if (loading) {
    return (
      <AppLayout role="employer">
        <div className="flex h-full items-center justify-center"><LoadingSpinner size="lg" /></div>
      </AppLayout>
    )
  }

  return (
    <AppLayout role="employer">
      <div className="p-4 sm:p-6 max-w-6xl mx-auto space-y-6">
        <div>
          <h1 className="font-display text-2xl font-bold">Candidates</h1>
          <p className="text-sm text-muted-foreground mt-0.5">
            Review AI-matched candidates for each of your job listings.
          </p>
        </div>

        {jobs.length === 0 ? (
          <EmptyState
            icon={<Users className="h-8 w-8" />}
            title="No jobs posted yet"
            description="Post a job listing first to start receiving candidates."
          />
        ) : (
          <div className="grid gap-6 lg:grid-cols-[280px_1fr]">
            {/* Job selector sidebar */}
            <div className="space-y-2">
              <p className="text-xs font-semibold text-muted-foreground uppercase mb-3">Your Jobs</p>
              {jobs.map(job => (
                <button
                  key={job.id}
                  onClick={() => handleJobSelect(job)}
                  className={cn(
                    'w-full rounded-xl border p-3 text-left transition-all',
                    selectedJob?.id === job.id
                      ? 'border-primary bg-primary/5'
                      : 'border-border hover:border-primary/30 hover:bg-accent/30',
                  )}
                >
                  <p className="font-semibold text-sm truncate">{job.title}</p>
                  <p className="text-xs text-muted-foreground mt-0.5">{job.company}</p>
                  <div className="mt-1.5 flex items-center gap-1 text-xs text-primary font-medium">
                    <Users className="h-3 w-3" />
                    {job.applications_count} applicant{job.applications_count !== 1 ? 's' : ''}
                  </div>
                </button>
              ))}
            </div>

            {/* Candidates panel */}
            <div className="space-y-4">
              {selectedJob && (
                <div className="flex flex-wrap items-center justify-between gap-3">
                  <h2 className="font-display font-semibold">
                    {selectedJob.title}
                    <span className="text-sm font-normal text-muted-foreground ml-2">
                      — {candidates.length} application{candidates.length !== 1 ? 's' : ''}
                    </span>
                  </h2>
                  <div className="flex flex-wrap gap-1.5">
                    {['all', 'applied', 'shortlisted', 'interviewing', 'offered', 'rejected'].map(s => (
                      <button
                        key={s}
                        onClick={() => setStatusFilter(s)}
                        className={cn(
                          'rounded-full px-2.5 py-0.5 text-xs font-medium capitalize transition-colors',
                          statusFilter === s ? 'bg-primary text-primary-foreground' : 'border border-border hover:bg-accent',
                        )}
                      >
                        {s}
                      </button>
                    ))}
                  </div>
                </div>
              )}

              {candLoading ? (
                <div className="flex items-center justify-center py-12"><LoadingSpinner size="lg" /></div>
              ) : filtered.length === 0 ? (
                <EmptyState
                  icon={<Users className="h-8 w-8" />}
                  title="No candidates"
                  description="Candidates who apply will appear here with their AI match scores."
                />
              ) : (
                <div className="space-y-3">
                  {filtered.map(c => (
                    <CandidateRow
                      key={c.id}
                      c={c}
                      jobId={selectedJob!.id}
                      onStatus={handleStatusChange}
                      onMessage={handleMessage}
                      onDownload={handleDownload}
                    />
                  ))}
                </div>
              )}
            </div>
          </div>
        )}
      </div>
    </AppLayout>
  )
}