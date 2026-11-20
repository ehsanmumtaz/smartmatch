import { useEffect, useState, useCallback } from 'react'
import { useNavigate, Link } from 'react-router-dom'
import {
  Search, MapPin, Briefcase, Filter,
  ChevronRight, LogIn, BrainCircuit, X,
} from 'lucide-react'
import { LoadingSpinner } from '@/components/common/LoadingSpinner'
import { EmptyState } from '@/components/common/EmptyState'
import { Badge } from '@/components/common/Badge'
import { useAuth } from '@/contexts/AuthContext'
import api from '@/services/api'
import { cn } from '@/lib/utils'

// ─────────────────────────────────────────
// Types
// ─────────────────────────────────────────

interface Job {
  id:               number
  title:            string
  company:          string
  location:         string
  job_type:         string
  experience_level: string
  salary_range:     string
  required_skills:  string[]
  description:      string
  source:           string
  created_at:       string
}

const JOB_TYPE_LABELS: Record<string, string> = {
  full_time:  'Full-Time',
  part_time:  'Part-Time',
  contract:   'Contract',
  internship: 'Internship',
  remote:     'Remote',
  hybrid:     'Hybrid',
}

const EXP_LABELS: Record<string, string> = {
  entry:  'Entry-Level',
  mid:    'Mid-Level',
  senior: 'Senior',
  lead:   'Lead',
}

// ─────────────────────────────────────────
// Job Card
// ─────────────────────────────────────────

function JobCard({ job, onApply }: { job: Job; onApply: (id: number) => void }) {
  const navigate = useNavigate()
  const typeLabel = JOB_TYPE_LABELS[job.job_type] || job.job_type
  const expLabel  = EXP_LABELS[job.experience_level] || job.experience_level
  const postedDate = new Date(job.created_at).toLocaleDateString('en-PK', {
    day: 'numeric', month: 'short', year: 'numeric',
  })

  return (
    <div className="rounded-xl border border-border bg-card p-5 hover:shadow-md hover:border-primary/30 transition-all">
      {/* Header */}
      <div className="flex items-start justify-between gap-3 mb-3">
        <div className="flex-1 min-w-0">
          <h3 className="font-display font-semibold text-base hover:text-primary transition-colors cursor-pointer truncate"
            onClick={() => navigate(`/job/${job.id}`)}>
            {job.title}
          </h3>
          <p className="text-sm text-muted-foreground mt-0.5">{job.company}</p>
        </div>
        {job.source === 'employer' && (
          <span className="text-[10px] bg-green-100 text-green-700 dark:bg-green-950/30 dark:text-green-400 px-2 py-0.5 rounded-full font-semibold shrink-0">
            Direct
          </span>
        )}
      </div>

      {/* Meta */}
      <div className="flex flex-wrap items-center gap-2 mb-3">
        <div className="flex items-center gap-1 text-xs text-muted-foreground">
          <MapPin className="h-3 w-3" />
          {job.location}
        </div>
        <Badge variant="outline" className="text-[11px]">{typeLabel}</Badge>
        <Badge variant="outline" className="text-[11px]">{expLabel}</Badge>
        {job.salary_range && (
          <span className="text-xs text-muted-foreground">{job.salary_range}</span>
        )}
      </div>

      {/* Description preview */}
      <p className="text-xs text-muted-foreground line-clamp-2 mb-3 leading-relaxed">
        {job.description}
      </p>

      {/* Skills */}
      {job.required_skills?.length > 0 && (
        <div className="flex flex-wrap gap-1 mb-4">
          {job.required_skills.slice(0, 5).map(s => (
            <span key={s} className="rounded bg-muted px-1.5 py-0.5 text-[10px] font-medium">
              {s}
            </span>
          ))}
          {job.required_skills.length > 5 && (
            <span className="text-[10px] text-muted-foreground">
              +{job.required_skills.length - 5}
            </span>
          )}
        </div>
      )}

      {/* Actions */}
      <div className="flex items-center justify-between">
        <span className="text-[10px] text-muted-foreground">{postedDate}</span>
        <div className="flex gap-2">
          <button
            onClick={() => navigate(`/job/${job.id}`)}
            className="rounded-lg border border-border px-3 py-1.5 text-xs font-medium hover:bg-accent transition-colors"
          >
            View Details
          </button>
          <button
            onClick={() => onApply(job.id)}
            className="rounded-lg bg-primary px-3 py-1.5 text-xs font-semibold text-primary-foreground hover:bg-primary/90 transition-colors"
          >
            Apply
          </button>
        </div>
      </div>
    </div>
  )
}

// ─────────────────────────────────────────
// MAIN PAGE
// ─────────────────────────────────────────

export default function JobsBrowsePage() {
  const { isAuthenticated } = useAuth()
  const navigate = useNavigate()

  const [jobs,       setJobs]       = useState<Job[]>([])
  const [loading,    setLoading]    = useState(true)
  const [total,      setTotal]      = useState(0)
  const [page,       setPage]       = useState(1)
  const [search,     setSearch]     = useState('')
  const [searchInput,setSearchInput]= useState('')
  const [jobType,    setJobType]    = useState('')
  const [expLevel,   setExpLevel]   = useState('')
  const [showFilters,setShowFilters]= useState(false)

  const PAGE_SIZE = 12

  const load = useCallback(async () => {
    setLoading(true)
    try {
      const params = new URLSearchParams({
        page:       String(page),
        page_size:  String(PAGE_SIZE),
        status:     'active',
      })
      if (search)   params.set('search',   search)
      if (jobType)  params.set('job_type', jobType)
      if (expLevel) params.set('experience_level', expLevel)

      const res = await api.get(`/jobs/?${params.toString()}`)
      setJobs(res.data.results || [])
      setTotal(res.data.count || 0)
    } catch {
      // silent
    } finally {
      setLoading(false)
    }
  }, [page, search, jobType, expLevel])

  useEffect(() => { load() }, [load])

  const handleSearch = () => {
    setSearch(searchInput)
    setPage(1)
  }

  const handleApply = (jobId: number) => {
    if (isAuthenticated) {
      navigate(`/job/${jobId}`)
    } else {
      navigate('/register', { state: { from: `/job/${jobId}` } })
    }
  }

  const clearFilters = () => {
    setSearch(''); setSearchInput(''); setJobType(''); setExpLevel(''); setPage(1)
  }

  const hasFilters  = search || jobType || expLevel
  const totalPages  = Math.ceil(total / PAGE_SIZE)

  return (
    <div className="min-h-screen bg-background">

      {/* ── Top Nav ─────────────────────────── */}
      <nav className="border-b border-border bg-card/80 backdrop-blur-sm sticky top-0 z-40">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 h-16 flex items-center justify-between gap-4">
          <Link to="/" className="flex items-center gap-2 font-display font-bold text-lg shrink-0">
            <div className="flex h-7 w-7 items-center justify-center rounded-md bg-primary">
              <BrainCircuit className="h-4 w-4 text-white" />
            </div>
            <span className="hidden sm:inline">SmartMatch</span>
          </Link>

          <div className="flex items-center gap-2">
            {isAuthenticated ? (
              <button
                onClick={() => navigate('/dashboard/seeker')}
                className="flex items-center gap-1.5 rounded-lg bg-primary px-4 py-2 text-sm font-semibold text-white hover:bg-primary/90 transition-colors"
              >
                Dashboard
                <ChevronRight className="h-4 w-4" />
              </button>
            ) : (
              <>
                <Link to="/login"
                  className="flex items-center gap-1.5 rounded-lg border border-border px-3 py-2 text-sm font-medium hover:bg-accent transition-colors">
                  <LogIn className="h-4 w-4" />
                  Login
                </Link>
                <Link to="/register"
                  className="rounded-lg bg-primary px-4 py-2 text-sm font-semibold text-white hover:bg-primary/90 transition-colors">
                  Get Started
                </Link>
              </>
            )}
          </div>
        </div>
      </nav>

      {/* ── Hero / Search ───────────────────── */}
      <div className="bg-gradient-to-b from-primary/5 to-background border-b border-border">
        <div className="max-w-4xl mx-auto px-4 sm:px-6 py-10 sm:py-14">
          <h1 className="font-display text-3xl sm:text-4xl font-bold text-center mb-2">
            Browse IT Jobs in Pakistan
          </h1>
          <p className="text-muted-foreground text-center mb-8">
            {total > 0
              ? `${total.toLocaleString()} active jobs from employers, Rozee.pk and Kaggle LinkedIn dataset`
              : 'AI-matched jobs for Pakistan IT graduates'}
          </p>

          {/* Search bar */}
          <div className="flex gap-2">
            <div className="relative flex-1">
              <Search className="absolute left-3.5 top-1/2 -translate-y-1/2 h-4 w-4 text-muted-foreground" />
              <input
                type="text"
                value={searchInput}
                onChange={e => setSearchInput(e.target.value)}
                onKeyDown={e => e.key === 'Enter' && handleSearch()}
                placeholder="Search by title, company or skill..."
                className="w-full rounded-xl border border-input bg-background pl-10 pr-4 py-3 text-sm focus:outline-none focus:ring-2 focus:ring-ring shadow-sm"
              />
            </div>
            <button
              onClick={handleSearch}
              className="rounded-xl bg-primary px-5 py-3 text-sm font-semibold text-primary-foreground hover:bg-primary/90 transition-colors shadow-sm"
            >
              Search
            </button>
            <button
              onClick={() => setShowFilters(f => !f)}
              className={cn(
                'flex items-center gap-1.5 rounded-xl border px-4 py-3 text-sm font-medium transition-colors shadow-sm',
                showFilters ? 'border-primary bg-primary/5 text-primary' : 'border-border hover:bg-accent',
              )}
            >
              <Filter className="h-4 w-4" />
              <span className="hidden sm:inline">Filters</span>
              {hasFilters && <span className="h-2 w-2 rounded-full bg-primary" />}
            </button>
          </div>

          {/* Filters panel */}
          {showFilters && (
            <div className="mt-3 rounded-xl border border-border bg-card p-4 flex flex-wrap gap-4 items-end">
              <div className="space-y-1.5 min-w-[160px]">
                <label className="text-xs font-medium text-muted-foreground">Job Type</label>
                <select
                  value={jobType}
                  onChange={e => { setJobType(e.target.value); setPage(1) }}
                  className="w-full rounded-lg border border-input bg-background px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-ring"
                >
                  <option value="">All Types</option>
                  <option value="full_time">Full-Time</option>
                  <option value="part_time">Part-Time</option>
                  <option value="contract">Contract</option>
                  <option value="internship">Internship</option>
                  <option value="remote">Remote</option>
                  <option value="hybrid">Hybrid</option>
                </select>
              </div>

              <div className="space-y-1.5 min-w-[160px]">
                <label className="text-xs font-medium text-muted-foreground">Experience</label>
                <select
                  value={expLevel}
                  onChange={e => { setExpLevel(e.target.value); setPage(1) }}
                  className="w-full rounded-lg border border-input bg-background px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-ring"
                >
                  <option value="">All Levels</option>
                  <option value="entry">Entry-Level</option>
                  <option value="mid">Mid-Level</option>
                  <option value="senior">Senior</option>
                  <option value="lead">Lead</option>
                </select>
              </div>

              {hasFilters && (
                <button
                  onClick={clearFilters}
                  className="flex items-center gap-1.5 text-xs text-destructive hover:underline"
                >
                  <X className="h-3.5 w-3.5" />
                  Clear all
                </button>
              )}
            </div>
          )}
        </div>
      </div>

      {/* ── Jobs Grid ───────────────────────── */}
      <div className="max-w-7xl mx-auto px-4 sm:px-6 py-8">

        {/* Guest banner */}
        {!isAuthenticated && (
          <div className="mb-6 rounded-xl border border-primary/20 bg-primary/5 p-4">
            <div className="flex flex-wrap items-center justify-between gap-3">
              <div>
                <p className="text-sm font-semibold text-primary">
                  Get AI-matched job recommendations
                </p>
                <p className="text-xs text-muted-foreground mt-0.5">
                  Register and upload your resume to see jobs ranked by compatibility with your skills using SBERT + SHAP.
                </p>
              </div>
              <Link
                to="/register"
                className="rounded-lg bg-primary px-4 py-2 text-sm font-semibold text-white hover:bg-primary/90 transition-colors shrink-0"
              >
                Register Free
              </Link>
            </div>
          </div>
        )}

        {/* Results count */}
        {!loading && (
          <div className="flex items-center justify-between mb-4">
            <p className="text-sm text-muted-foreground">
              {total > 0
                ? `Showing ${((page - 1) * PAGE_SIZE) + 1}–${Math.min(page * PAGE_SIZE, total)} of ${total.toLocaleString()} jobs`
                : 'No jobs found'}
            </p>
            {hasFilters && (
              <button onClick={clearFilters} className="text-xs text-primary hover:underline">
                Clear filters
              </button>
            )}
          </div>
        )}

        {loading ? (
          <div className="flex items-center justify-center py-20">
            <LoadingSpinner size="lg" />
          </div>
        ) : jobs.length === 0 ? (
          <EmptyState
            icon={<Briefcase className="h-8 w-8" />}
            title="No jobs found"
            description="Try different search terms or clear the filters."
            action={
              <button onClick={clearFilters} className="rounded-lg bg-primary px-4 py-2 text-sm font-semibold text-white hover:bg-primary/90">
                Clear Filters
              </button>
            }
          />
        ) : (
          <>
            <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
              {jobs.map(job => (
                <JobCard key={job.id} job={job} onApply={handleApply} />
              ))}
            </div>

            {/* Pagination */}
            {totalPages > 1 && (
              <div className="flex items-center justify-center gap-2 mt-8">
                <button
                  disabled={page === 1}
                  onClick={() => setPage(p => p - 1)}
                  className="rounded-lg border border-border px-4 py-2 text-sm disabled:opacity-40 hover:bg-accent transition-colors"
                >
                  Previous
                </button>
                <div className="flex gap-1">
                  {Array.from({ length: Math.min(5, totalPages) }, (_, i) => {
                    const pageNum = Math.max(1, Math.min(page - 2, totalPages - 4)) + i
                    return (
                      <button
                        key={pageNum}
                        onClick={() => setPage(pageNum)}
                        className={cn(
                          'h-9 w-9 rounded-lg text-sm font-medium transition-colors',
                          page === pageNum
                            ? 'bg-primary text-primary-foreground'
                            : 'border border-border hover:bg-accent',
                        )}
                      >
                        {pageNum}
                      </button>
                    )
                  })}
                </div>
                <button
                  disabled={page === totalPages}
                  onClick={() => setPage(p => p + 1)}
                  className="rounded-lg border border-border px-4 py-2 text-sm disabled:opacity-40 hover:bg-accent transition-colors"
                >
                  Next
                </button>
              </div>
            )}
          </>
        )}
      </div>
    </div>
  )
}