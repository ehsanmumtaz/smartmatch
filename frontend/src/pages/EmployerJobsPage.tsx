import { useEffect, useState, useCallback } from 'react'
import { Plus, Pencil, Trash2, Users, ToggleLeft, ToggleRight } from 'lucide-react'
import { AppLayout } from '@/components/common/AppLayout'
import { Badge } from '@/components/common/Badge'
import { LoadingSpinner } from '@/components/common/LoadingSpinner'
import { EmptyState } from '@/components/common/EmptyState'
import { JobPostingForm } from '@/components/employer/JobPostingForm'
import type { JobFormValues } from '@/components/employer/JobPostingForm'
import { useNavigate } from 'react-router-dom'
import dashboardService from '@/services/dashboardService'
import jobService from '@/services/jobService'
import { toast } from 'sonner'
import { cn } from '@/lib/utils'

interface DashboardJob {
  id: number; title: string; company: string; location: string
  job_type: string; experience_level: string; salary_range: string
  status: string; required_skills: string[]
  applications_count: number; shortlisted_count: number
  created_at: string; embedding_status: string
}

const JOB_TYPE_LABELS: Record<string, string> = {
  full_time: 'Full-Time', part_time: 'Part-Time', contract: 'Contract',
  internship: 'Internship', remote: 'Remote', hybrid: 'Hybrid',
}

function ConfirmDeleteDialog({ jobTitle, onConfirm, onCancel }: {
  jobTitle: string; onConfirm: () => void; onCancel: () => void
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
          {' '}from active listings.
        </p>
        <div className="mt-6 flex gap-3">
          <button onClick={onCancel} className="flex-1 rounded-lg border border-border py-2.5 text-sm font-medium hover:bg-accent">Cancel</button>
          <button onClick={onConfirm} className="flex-1 rounded-lg bg-destructive py-2.5 text-sm font-semibold text-destructive-foreground hover:bg-destructive/90">Yes, Close Job</button>
        </div>
      </div>
    </div>
  )
}

export default function EmployerJobsPage() {
  const navigate   = useNavigate()
  const [jobs,       setJobs]       = useState<DashboardJob[]>([])
  const [loading,    setLoading]    = useState(true)
  const [showForm,   setShowForm]   = useState(false)
  const [editingJob, setEditingJob] = useState<DashboardJob | null>(null)
  const [deletingJob,setDeletingJob]= useState<DashboardJob | null>(null)
  const [statusFilter, setStatusFilter] = useState('all')

  const load = useCallback(async () => {
    setLoading(true)
    try {
      const data = await dashboardService.getEmployerDashboard()
      setJobs(data.jobs || [])
    } catch { toast.error('Failed to load jobs.') }
    finally { setLoading(false) }
  }, [])

  useEffect(() => { load() }, [load])

  const handleSubmit = async (data: JobFormValues) => {
    try {
      if (editingJob) {
        await jobService.updateJob(editingJob.id, {
          title: data.title, company: data.company, location: data.location,
          job_type: data.job_type, experience_level: data.experience_level,
          salary_range: data.salary_range, description: data.description,
          required_skills: data.required_skills,
        })
        toast.success('Job updated.')
      } else {
        await jobService.postJob({
          title: data.title, company: data.company || '', location: data.location,
          job_type: data.job_type, experience_level: data.experience_level,
          salary_range: data.salary_range || '', description: data.description,
          required_skills: data.required_skills,
        })
        toast.success('Job published!')
      }
      setEditingJob(null); setShowForm(false); load()
    } catch { toast.error('Failed to save job.') }
  }

  const handleDelete = async () => {
    if (!deletingJob) return
    try {
      await jobService.deleteJob(deletingJob.id)
      toast.success('Job closed.')
      setDeletingJob(null); load()
    } catch { toast.error('Failed to close job.'); setDeletingJob(null) }
  }

  const handleToggle = async (job: DashboardJob) => {
    try {
      const res = await jobService.toggleJobStatus(job.id)
      toast.success(res.message); load()
    } catch { toast.error('Failed to toggle status.') }
  }

  const filtered = statusFilter === 'all' ? jobs : jobs.filter(j => j.status === statusFilter)

  if (loading) {
    return (
      <AppLayout role="employer">
        <div className="flex h-full items-center justify-center"><LoadingSpinner size="lg" /></div>
      </AppLayout>
    )
  }

  const initialFormValues = editingJob ? {
    title: editingJob.title, company: editingJob.company,
    location: editingJob.location,
    job_type: editingJob.job_type as JobFormValues['job_type'],
    experience_level: editingJob.experience_level as JobFormValues['experience_level'],
    salary_range: editingJob.salary_range, description: '',
    required_skills: editingJob.required_skills,
  } : undefined

  return (
    <AppLayout role="employer">
      <div className="p-4 sm:p-6 max-w-6xl mx-auto space-y-6">

        {/* Header */}
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div>
            <h1 className="font-display text-2xl font-bold">My Job Listings</h1>
            <p className="text-sm text-muted-foreground mt-0.5">
              Manage all your posted jobs. {jobs.length} total.
            </p>
          </div>
          <button
            onClick={() => { setEditingJob(null); setShowForm(true) }}
            className="flex items-center gap-2 rounded-lg bg-primary px-4 py-2.5 text-sm font-semibold text-primary-foreground hover:bg-primary/90 transition-colors"
          >
            <Plus className="h-4 w-4" />
            Post New Job
          </button>
        </div>

        {/* Status filter */}
        <div className="flex flex-wrap gap-2">
          {['all', 'active', 'paused', 'closed'].map(s => (
            <button
              key={s}
              onClick={() => setStatusFilter(s)}
              className={cn(
                'rounded-full px-3 py-1 text-xs font-medium capitalize transition-colors',
                statusFilter === s ? 'bg-primary text-primary-foreground' : 'border border-border hover:bg-accent',
              )}
            >
              {s} ({s === 'all' ? jobs.length : jobs.filter(j => j.status === s).length})
            </button>
          ))}
        </div>

        {/* Jobs */}
        {filtered.length === 0 ? (
          <EmptyState
            icon={<Briefcase className="h-8 w-8" />}
            title="No jobs found"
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
          <div className="grid gap-4">
            {filtered.map(job => {
              const canToggle = job.status === 'active' || job.status === 'paused'
              const postedDate = new Date(job.created_at).toLocaleDateString('en-PK', { day: 'numeric', month: 'short', year: 'numeric' })
              return (
                <div key={job.id} className="rounded-xl border border-border bg-card p-5">
                  <div className="flex flex-wrap items-start justify-between gap-4">
                    {/* Job info */}
                    <div className="flex-1 min-w-0">
                      <div className="flex items-center gap-2 flex-wrap mb-1">
                        <h3 className="font-display font-semibold text-base">{job.title}</h3>
                        <div className="flex items-center gap-1.5 text-xs">
                          <div className={cn(
                            'h-1.5 w-1.5 rounded-full',
                            job.status === 'active' ? 'bg-green-500' :
                            job.status === 'paused' ? 'bg-amber-500' : 'bg-muted-foreground',
                          )} />
                          <span className="capitalize text-muted-foreground">{job.status}</span>
                        </div>
                      </div>
                      <p className="text-sm text-muted-foreground">
                        {job.company}{job.location ? ` • ${job.location}` : ''}
                      </p>
                      <div className="mt-2 flex flex-wrap gap-2 items-center">
                        <Badge variant="outline" className="text-[11px]">
                          {JOB_TYPE_LABELS[job.job_type] || job.job_type}
                        </Badge>
                        <span className="text-xs text-muted-foreground capitalize">{job.experience_level}</span>
                        {job.salary_range && (
                          <span className="text-xs text-muted-foreground">{job.salary_range}</span>
                        )}
                        <span className="text-xs text-muted-foreground">Posted {postedDate}</span>
                      </div>
                      {/* Skills */}
                      {job.required_skills?.length > 0 && (
                        <div className="mt-2 flex flex-wrap gap-1">
                          {job.required_skills.slice(0, 6).map(s => (
                            <span key={s} className="rounded bg-muted px-1.5 py-0.5 text-[10px]">{s}</span>
                          ))}
                          {job.required_skills.length > 6 && (
                            <span className="text-[10px] text-muted-foreground">+{job.required_skills.length - 6}</span>
                          )}
                        </div>
                      )}
                    </div>

                    {/* Right side */}
                    <div className="flex flex-col items-end gap-3 shrink-0">
                      {/* Application count */}
                      <button
                        onClick={() => navigate('/dashboard/employer/candidates')}
                        className="flex items-center gap-1.5 rounded-full bg-primary/10 px-3 py-1.5 text-sm font-bold text-primary hover:bg-primary/20 transition-colors"
                      >
                        <Users className="h-4 w-4" />
                        {job.applications_count} applicant{job.applications_count !== 1 ? 's' : ''}
                      </button>
                      {job.shortlisted_count > 0 && (
                        <span className="text-xs text-violet-600 dark:text-violet-400">
                          {job.shortlisted_count} shortlisted
                        </span>
                      )}

                      {/* Actions */}
                      <div className="flex items-center gap-1">
                        <button
                          onClick={() => { setEditingJob(job); setShowForm(true) }}
                          className="flex h-8 w-8 items-center justify-center rounded-md text-muted-foreground hover:bg-accent hover:text-foreground transition-colors"
                          title="Edit"
                        >
                          <Pencil className="h-3.5 w-3.5" />
                        </button>
                        {canToggle && (
                          <button
                            onClick={() => handleToggle(job)}
                            className={cn(
                              'flex h-8 w-8 items-center justify-center rounded-md transition-colors',
                              job.status === 'active'
                                ? 'text-green-600 hover:bg-green-50 dark:hover:bg-green-950/30'
                                : 'text-amber-600 hover:bg-amber-50 dark:hover:bg-amber-950/30',
                            )}
                            title={job.status === 'active' ? 'Pause' : 'Activate'}
                          >
                            {job.status === 'active'
                              ? <ToggleRight className="h-4 w-4" />
                              : <ToggleLeft className="h-4 w-4" />}
                          </button>
                        )}
                        <button
                          onClick={() => setDeletingJob(job)}
                          className="flex h-8 w-8 items-center justify-center rounded-md text-muted-foreground hover:bg-destructive/10 hover:text-destructive transition-colors"
                          title="Close job"
                        >
                          <Trash2 className="h-3.5 w-3.5" />
                        </button>
                      </div>
                    </div>
                  </div>
                </div>
              )
            })}
          </div>
        )}
      </div>

      <JobPostingForm
        open={showForm}
        onClose={() => { setShowForm(false); setEditingJob(null) }}
        onSubmit={handleSubmit}
        isEditing={!!editingJob}
        initial={initialFormValues}
      />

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

// Fix: import Briefcase
import { Briefcase } from 'lucide-react'