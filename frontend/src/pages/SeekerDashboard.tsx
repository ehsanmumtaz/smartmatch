import { useEffect, useState, useCallback } from 'react'
import { Upload, Sparkles, RefreshCw, Tag, X } from 'lucide-react'
import { AppLayout } from '@/components/common/AppLayout'
import { LoadingSpinner } from '@/components/common/LoadingSpinner'
import { EmptyState } from '@/components/common/EmptyState'
import { MatchCard } from '@/components/seeker/MatchCard'
import { ResumeUploadZone } from '@/components/seeker/ResumeUploadZone'
import { SkillTag } from '@/components/common/SkillTag'
import { useAuth } from '@/contexts/AuthContext'
import resumeService from '@/services/resumeService'
import dashboardService from '@/services/dashboardService'
import api from '@/services/api'
import { toast } from 'sonner'
import { cn } from '@/lib/utils'
import type { ShapValue, WeightsUsed } from '@/types'

// ─────────────────────────────────────────
// Types
// ─────────────────────────────────────────

interface MatchResult {
  job_id:           number
  title:            string
  company:          string
  location:         string
  job_type:         string
  experience_level: string
  salary_range:     string
  required_skills:  string[]
  description:      string
  posted_at:        string
  is_applied:       boolean
  is_saved:         boolean
  match_score:      number
  semantic_score:   number
  skill_coverage:   number
  score_color:      'green' | 'amber' | 'red'
  weights_used:     WeightsUsed
  shap_values:      ShapValue[]
  explanation:      string
}

interface SeekerStats {
  total_applied:      number
  total_saved:        number
  total_shortlisted:  number
  total_interviewing: number
  total_offered:      number
}

interface DashboardData {
  resume: { has_resume: boolean; status: string; skills: string[]; skills_count: number } | null
  resume_status:        string
  processing_status:    string
  unread_notifications: number
  stats:                SeekerStats
}

type ResumeState  = 'none' | 'processing' | 'ready' | 'error'
// tab: 'all' | 'applied' | 'saved' | 'not_applied'
type TabFilter    = 'all' | 'applied' | 'saved'

// ─────────────────────────────────────────
// Cold-start popular IT skills
// ─────────────────────────────────────────

const POPULAR_SKILLS = [
  'Python', 'Django', 'JavaScript', 'React', 'Node.js',
  'Java', 'Spring Boot', 'C++', 'PHP', 'Laravel',
  'MySQL', 'PostgreSQL', 'MongoDB', 'Docker', 'AWS',
  'Machine Learning', 'Deep Learning', 'TensorFlow',
  'Data Science', 'Flutter', 'Kotlin', 'Android',
  'TypeScript', 'Vue.js', 'Angular', 'Git', 'Linux',
]

// ─────────────────────────────────────────
// Stat Card
// ─────────────────────────────────────────

function StatCard({ label, value, color }: { label: string; value: number; color: string }) {
  return (
    <div className="rounded-xl border border-border bg-card p-4 text-center">
      <p className={cn('text-2xl font-display font-bold', color)}>{value}</p>
      <p className="text-xs text-muted-foreground mt-0.5">{label}</p>
    </div>
  )
}

// ─────────────────────────────────────────
// MAIN PAGE
// ─────────────────────────────────────────

export default function SeekerDashboard() {
  const { user } = useAuth()

  const [dashData,        setDashData]        = useState<DashboardData | null>(null)
  const [loadingDash,     setLoadingDash]     = useState(true)
  const [resumeState,     setResumeState]     = useState<ResumeState>('none')
  const [uploadPct,       setUploadPct]       = useState(0)
  const [uploadStage,     setUploadStage]     = useState<'uploading' | 'analysing'>('uploading')
  const [skills,          setSkills]          = useState<string[]>([])
  const [matches,         setMatches]         = useState<MatchResult[]>([])
  const [loadingMatch,    setLoadingMatch]    = useState(false)
  const [matchError,      setMatchError]      = useState('')
  const [newComputed,     setNewComputed]     = useState(0)

  // Filters
  const [scoreFilter,     setScoreFilter]     = useState('all')
  const [typeFilter,      setTypeFilter]      = useState('all')
  const [tabFilter,       setTabFilter]       = useState<TabFilter>('all')

  // Cold-start — manual skill selection
  const [selectedSkills,  setSelectedSkills]  = useState<string[]>([])
  const [coldMatches,     setColdMatches]     = useState<MatchResult[]>([])
  const [loadingCold,     setLoadingCold]     = useState(false)

  // ── NEW: controls whether all extracted resume skills are shown ──
  const [showAllResumeSkills, setShowAllResumeSkills] = useState(false)

  // ── Load skills from profile ─────────────────────────────────
  const loadSkillsFromProfile = useCallback(async () => {
    try {
      const profileRes = await resumeService.getProfile()
      const names = (profileRes?.skills ?? []).map(
        (s: { canonical_name: string }) => s.canonical_name,
      )
      if (names.length > 0) {
        setSkills(names)
        setResumeState('ready')
      }
    } catch { /* silent */ }
  }, [])

  // ── Load dashboard stats ──────────────────────────────────────
  const loadDashboard = useCallback(async () => {
    setLoadingDash(true)
    try {
      const data: DashboardData = await dashboardService.getSeekerDashboard()
      setDashData(data)

      const status = data.resume?.status ?? data.resume_status ?? data.processing_status ?? 'none'
      if (status === 'completed') {
        const dashSkills = data.resume?.skills ?? []
        if (dashSkills.length > 0) {
          setSkills(dashSkills)
          setResumeState('ready')
        } else {
          await loadSkillsFromProfile()
        }
      } else if (status === 'processing') {
        setResumeState('processing')
      }
    } catch { /* non-critical */ }
    finally { setLoadingDash(false) }
  }, [loadSkillsFromProfile])

  // ── Load matches ──────────────────────────────────────────────
  const loadMatches = useCallback(async (forceRefresh = false) => {
    setLoadingMatch(true)
    setMatchError('')
    try {
      const url  = forceRefresh ? '/matching/results/?refresh=true' : '/matching/results/'
      const res  = await api.get(url)
      const data = res.data

      if (data.error && !data.matches?.length) {
        setMatchError(data.error)
        setMatches([])
      } else {
        setMatches(data.matches ?? [])
        setNewComputed(data.new_computed ?? 0)
      }
    } catch {
      setMatchError('Failed to load matches. Please try again.')
    } finally {
      setLoadingMatch(false)
    }
  }, [])

  // ── Cold-start: compute keyword matches from selected skills ──
  const computeColdMatches = useCallback(async (skillList: string[]) => {
    if (skillList.length === 0) { setColdMatches([]); return }
    setLoadingCold(true)
    try {
      const res = await api.post('/matching/cold-start/', { skills: skillList })
      setColdMatches(res.data.matches ?? [])
    } catch {
      toast.error('Could not compute matches. Please try again.')
    } finally {
      setLoadingCold(false)
    }
  }, [])

  // ── Initial load ──────────────────────────────────────────────
  useEffect(() => {
    loadDashboard()
    loadMatches(false)
  }, [loadDashboard, loadMatches])

  // ── Poll for async resume processing ─────────────────────────
  const pollResumeStatus = useCallback(() => {
    let attempts = 0
    const MAX = 20
    const interval = setInterval(async () => {
      attempts++
      try {
        const res = await api.get('/resume/status/')
        if (res.data.status === 'completed') {
          clearInterval(interval)
          await loadSkillsFromProfile()
          setResumeState('ready')
          toast.success(`Resume analysed! ${res.data.skills_count} skills extracted.`)
          await loadMatches(true)
          await loadDashboard()
        } else if (res.data.status === 'failed') {
          clearInterval(interval)
          setResumeState('error')
          toast.error(res.data.error || 'Processing failed.')
        } else if (attempts >= MAX) {
          clearInterval(interval)
          setResumeState('error')
          toast.error('Processing timed out. Please try again.')
        }
      } catch { clearInterval(interval); setResumeState('error') }
    }, 3000)
  }, [loadDashboard, loadMatches, loadSkillsFromProfile])

  // ── Resume upload ─────────────────────────────────────────────
  const handleResumeUpload = async (file: File) => {
    setResumeState('processing')
    setUploadPct(0)
    setUploadStage('uploading')
    setShowAllResumeSkills(false)   // reset expand state on new upload
    try {
      const res = await resumeService.uploadResume(file, (pct: number) => {
        setUploadPct(pct)
        if (pct >= 100) setUploadStage('analysing')
      })
      setUploadPct(100)
      setUploadStage('analysing')
      if (res.status === 'completed' || res.processing_status === 'completed') {
        const uploaded = (res.profile?.skills || []).map(
          (s: { canonical_name: string }) => s.canonical_name,
        )
        if (uploaded.length > 0) setSkills(uploaded)
        else await loadSkillsFromProfile()
        setResumeState('ready')
        setSelectedSkills([])
        setColdMatches([])
        toast.success(`Resume analysed! ${res.total_skills ?? uploaded.length} skills extracted.`)
        await loadMatches(true)
        await loadDashboard()
      } else if (res.status === 'processing') {
        toast.info('Resume uploaded! Processing in background...')
        pollResumeStatus()
      } else {
        setResumeState('error')
        toast.error(res.error || 'Upload failed.')
      }
    } catch (err: unknown) {
      const error = err as { response?: { data?: { error?: string } } }
      setResumeState('error')
      toast.error(error?.response?.data?.error || 'Upload failed.')
    }
  }

  // ── Cold-start skill toggle ───────────────────────────────────
  const toggleSkill = (skill: string) => {
    setSelectedSkills(prev => {
      const next = prev.includes(skill) ? prev.filter(s => s !== skill) : [...prev, skill]
      computeColdMatches(next)
      return next
    })
  }

  // ── Applied/Saved status sync ─────────────────────────────────
  const handleApplied = (jobId: number) => {
    setMatches(prev => prev.map(m => m.job_id === jobId ? { ...m, is_applied: true } : m))
  }
  const handleSaved = (jobId: number, saved: boolean) => {
    setMatches(prev => prev.map(m => m.job_id === jobId ? { ...m, is_saved: saved } : m))
  }

  // ── Filter logic ──────────────────────────────────────────────
  const activeMatches = resumeState === 'ready' ? matches : coldMatches

  const filtered = activeMatches.filter(m => {
    // Tab filter
    const byTab =
      tabFilter === 'applied' ? m.is_applied :
      tabFilter === 'saved'   ? m.is_saved   :
      true

    // Score filter
    const byScore =
      scoreFilter === 'high'   ? m.match_score >= 70 :
      scoreFilter === 'medium' ? m.match_score >= 40 && m.match_score < 70 :
      scoreFilter === 'low'    ? m.match_score < 40  :
      true

    // Type filter
    const byType = typeFilter === 'all' || m.job_type === typeFilter

    return byTab && byScore && byType
  })

  const isLoadingMain = resumeState === 'ready' ? loadingMatch : loadingCold
  const stats = dashData?.stats
  const isUploading = uploadStage === 'uploading'
  const isAnalysing = uploadStage === 'analysing'

  // ── Skill display helpers ─────────────────────────────────────
  const SKILL_PREVIEW    = 20
  const hiddenSkillCount = skills.length - SKILL_PREVIEW
  const hasHiddenSkills  = !showAllResumeSkills && hiddenSkillCount > 0

  // ─────────────────────────────────────────
  return (
    <AppLayout role="job_seeker" unreadCount={dashData?.unread_notifications}>
      <div className="p-4 sm:p-6 max-w-7xl mx-auto space-y-6">

        {/* Header */}
        <div className="flex flex-wrap items-start justify-between gap-3">
          <div>
            <h1 className="font-display text-2xl font-bold">
              Welcome back, {user?.first_name}!
            </h1>
            <p className="text-sm text-muted-foreground mt-0.5">
              {resumeState === 'ready'
                ? `${skills.length} skills extracted · AI matching active`
                : selectedSkills.length > 0
                ? `${selectedSkills.length} skills selected · showing keyword matches`
                : 'Upload your resume or select skills to find matching jobs'}
            </p>
          </div>

          {activeMatches.length > 0 && resumeState === 'ready' && (
            <button
              onClick={() => loadMatches(true)}
              disabled={loadingMatch}
              className="flex items-center gap-1.5 rounded-lg border border-border px-3 py-1.5 text-sm hover:bg-accent disabled:opacity-50 transition-colors"
            >
              <RefreshCw className={cn('h-3.5 w-3.5', loadingMatch && 'animate-spin')} />
              Refresh
            </button>
          )}
        </div>

        {/* Stats: placeholders with the same size while loading, so nothing jumps (CLS) */}
        {loadingDash && (
          <div className="grid grid-cols-2 sm:grid-cols-5 gap-3" aria-hidden="true">
            {[1, 2, 3, 4, 5].map(i => (
              <div key={i} className="h-[74px] rounded-xl border border-border bg-muted/40 animate-pulse" />
            ))}
          </div>
        )}
        {!loadingDash && stats && (
          <div className="grid grid-cols-2 sm:grid-cols-5 gap-3">
            <StatCard label="Applied"      value={stats.total_applied}      color="text-blue-600" />
            <StatCard label="Saved"        value={stats.total_saved}        color="text-muted-foreground" />
            <StatCard label="Shortlisted"  value={stats.total_shortlisted}  color="text-violet-600" />
            <StatCard label="Interviewing" value={stats.total_interviewing} color="text-amber-600" />
            <StatCard label="Offered"      value={stats.total_offered}      color="text-green-600" />
          </div>
        )}

        {/* Resume card */}
        <div className="rounded-2xl border border-border bg-card p-5">
          <div className="flex items-center gap-2 mb-4">
            <Upload className="h-4 w-4 text-primary" />
            <h2 className="font-display font-semibold">Your Resume</h2>
          </div>

          {/* Checking for a saved resume: keep a steady placeholder instead of
              flashing the upload box and then swapping it out (CLS) */}
          {loadingDash && resumeState === 'none' && (
            <div className="space-y-3" aria-hidden="true">
              <div className="h-8 w-48 rounded-lg bg-muted/50 animate-pulse" />
              <div className="flex flex-wrap gap-1.5">
                {Array.from({ length: 12 }).map((_, i) => (
                  <div key={i} className="h-6 w-20 rounded-full bg-muted/50 animate-pulse" />
                ))}
              </div>
            </div>
          )}

          {/* No resume / error */}
          {!loadingDash && (resumeState === 'none' || resumeState === 'error') && (
            <div className="space-y-5">
              {resumeState === 'error' && (
                <p className="text-sm text-destructive">Upload failed. Please try again.</p>
              )}
              <ResumeUploadZone onFile={handleResumeUpload} />

              {/* ── FR-25 Cold-Start ── */}
              <div className="border-t border-border pt-4">
                <div className="flex items-center gap-2 mb-2">
                  <Tag className="h-4 w-4 text-primary" />
                  <p className="text-sm font-semibold">
                    No resume? Select your skills for quick matches
                  </p>
                </div>
                <p className="text-xs text-muted-foreground mb-3">
                  Keyword-overlap matching only — upload your resume for full SBERT semantic scoring.
                </p>

                {/* Selected chips */}
                {selectedSkills.length > 0 && (
                  <div className="flex flex-wrap gap-1.5 mb-3">
                    {selectedSkills.map(s => (
                      <button
                        key={s}
                        onClick={() => toggleSkill(s)}
                        className="flex items-center gap-1 rounded-full bg-primary/10 text-primary px-2.5 py-0.5 text-xs font-medium hover:bg-primary/20 transition-colors"
                      >
                        {s}
                        <X className="h-3 w-3" />
                      </button>
                    ))}
                    <button
                      onClick={() => { setSelectedSkills([]); setColdMatches([]) }}
                      className="text-xs text-muted-foreground hover:text-destructive transition-colors"
                    >
                      Clear all
                    </button>
                  </div>
                )}

                {/* Popular skill pills */}
                <div className="flex flex-wrap gap-1.5">
                  {POPULAR_SKILLS.filter(s => !selectedSkills.includes(s)).map(s => (
                    <button
                      key={s}
                      onClick={() => toggleSkill(s)}
                      className="rounded-full border border-border px-2.5 py-0.5 text-xs hover:border-primary/50 hover:bg-primary/5 transition-colors"
                    >
                      + {s}
                    </button>
                  ))}
                </div>
              </div>
            </div>
          )}

          {/* Processing */}
          {resumeState === 'processing' && (
            <div className="space-y-5 py-4 max-w-xl mx-auto">
              <div className="space-y-1.5">
                <div className="flex items-center justify-between text-xs">
                  <span className="font-medium">
                    {isUploading ? 'Step 1 of 2: Uploading your PDF...' : 'Step 1 of 2: PDF uploaded'}
                  </span>
                  <span className="text-muted-foreground">{uploadPct}%</span>
                </div>
                <div className="h-2 w-full rounded-full bg-muted overflow-hidden">
                  <div
                    className="h-full rounded-full bg-primary transition-all duration-300"
                    style={{ width: `${uploadPct}%` }}
                  />
                </div>
              </div>

              <div className="space-y-1.5">
                <div className="flex items-center justify-between text-xs">
                  <span className="font-medium">
                    {isAnalysing ? 'Step 2 of 2: Extracting skills with AI...' : 'Step 2 of 2: Waiting for upload'}
                  </span>
                  {isAnalysing && <span className="text-muted-foreground">usually 10-20 seconds</span>}
                </div>
                <div className="h-2 w-full rounded-full bg-muted overflow-hidden">
                  {isAnalysing && (
                    <div className="h-full w-full rounded-full bg-primary/60 animate-pulse" />
                  )}
                </div>
              </div>

              <p className="text-xs text-muted-foreground text-center">
                SpaCy and NLTK read your PDF, then SBERT ranks jobs against your skills.
              </p>
            </div>
          )}

          {/* Ready — expandable skill tags */}
          {resumeState === 'ready' && (
            <div className="space-y-3">
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-2">
                  <div className="flex h-8 w-8 items-center justify-center rounded-full bg-green-100 text-green-600 dark:bg-green-950/30 dark:text-green-400">
                    <Sparkles className="h-4 w-4" />
                  </div>
                  <div>
                    <p className="text-sm font-semibold">Resume analysed</p>
                    <p className="text-xs text-muted-foreground">{skills.length} skills extracted</p>
                  </div>
                </div>
                <label className="cursor-pointer text-xs text-primary hover:underline">
                  <input type="file" accept=".pdf" className="hidden"
                    onChange={e => e.target.files?.[0] && handleResumeUpload(e.target.files[0])} />
                  Re-upload
                </label>
              </div>

              {skills.length > 0 && (
                <div className="flex flex-wrap gap-1.5">
                  {/* Show first 20, or all if expanded */}
                  {(showAllResumeSkills ? skills : skills.slice(0, SKILL_PREVIEW)).map(s => (
                    <SkillTag key={s} label={s} />
                  ))}

                  {/* "+N more" clickable button */}
                  {hasHiddenSkills && (
                    <button
                      onClick={() => setShowAllResumeSkills(true)}
                      className="rounded-full border border-primary/30 bg-primary/5 px-2.5 py-0.5 text-xs font-medium text-primary hover:bg-primary/10 transition-colors"
                    >
                      +{hiddenSkillCount} more
                    </button>
                  )}

                  {/* Show fewer button */}
                  {showAllResumeSkills && skills.length > SKILL_PREVIEW && (
                    <button
                      onClick={() => setShowAllResumeSkills(false)}
                      className="rounded-full border border-border px-2.5 py-0.5 text-xs text-muted-foreground hover:text-foreground hover:border-primary/30 transition-colors"
                    >
                      Show fewer
                    </button>
                  )}
                </div>
              )}
            </div>
          )}
        </div>

        {/* Match results */}
        <div>
          {/* ── Tabs + Filters ─────────────────────── */}
          <div className="flex flex-wrap items-center gap-3 mb-4">
            {/* Tabs: All | Applied | Saved */}
            <div className="flex gap-1 border-b border-border w-full sm:w-auto">
              {([
                { value: 'all',     label: 'All Matches' },
                { value: 'applied', label: `Applied (${matches.filter(m => m.is_applied).length})` },
                { value: 'saved',   label: `Saved (${matches.filter(m => m.is_saved).length})` },
              ] as const).map(tab => (
                <button
                  key={tab.value}
                  onClick={() => setTabFilter(tab.value)}
                  className={cn(
                    'px-3 py-2 text-sm font-medium border-b-2 -mb-px transition-colors whitespace-nowrap',
                    tabFilter === tab.value
                      ? 'border-primary text-primary'
                      : 'border-transparent text-muted-foreground hover:text-foreground',
                  )}
                >
                  {tab.label}
                </button>
              ))}
            </div>

            {/* Score + Type filters */}
            <div className="flex flex-wrap gap-1.5 ml-auto">
              {[
                { value: 'all',    label: 'All' },
                { value: 'high',   label: '70%+' },
                { value: 'medium', label: '40-70%' },
                { value: 'low',    label: '<40%' },
              ].map(f => (
                <button
                  key={f.value}
                  onClick={() => setScoreFilter(f.value)}
                  className={cn(
                    'rounded-full px-2.5 py-0.5 text-xs font-medium transition-colors',
                    scoreFilter === f.value ? 'bg-primary text-primary-foreground' : 'border border-border hover:bg-accent',
                  )}
                >
                  {f.label}
                </button>
              ))}
              <select
                value={typeFilter}
                onChange={e => setTypeFilter(e.target.value)}
                className="rounded-full border border-input bg-background px-2.5 py-0.5 text-xs focus:outline-none focus:ring-1 focus:ring-ring"
              >
                <option value="all">Any Type</option>
                <option value="full_time">Full-Time</option>
                <option value="remote">Remote</option>
                <option value="internship">Internship</option>
                <option value="contract">Contract</option>
              </select>
            </div>
          </div>

          {/* Section header */}
          <div className="flex items-center justify-between mb-3">
            <h2 className="font-display text-lg font-bold">
              {resumeState === 'ready' ? 'AI-Matched Jobs' :
               selectedSkills.length > 0 ? 'Keyword Matches' : 'AI-Matched Jobs'}
            </h2>
            {!isLoadingMain && activeMatches.length > 0 && (
              <p className="text-xs text-muted-foreground">
                {filtered.length} of {activeMatches.length}
                {resumeState === 'ready' && newComputed > 0 && ` · ${newComputed} newly computed`}
              </p>
            )}
          </div>

          {/* Cold-start disclaimer */}
          {resumeState !== 'ready' && selectedSkills.length > 0 && (
            <div className="mb-4 rounded-xl border border-amber-200 dark:border-amber-800/30 bg-amber-50 dark:bg-amber-950/20 p-3">
              <p className="text-xs text-amber-700 dark:text-amber-400">
                ⚠️ Showing keyword-overlap matches only. Upload your resume for full SBERT semantic scoring with SHAP explanations and significantly better results.
              </p>
            </div>
          )}

          {/* Loading skeleton */}
          {isLoadingMain && (
            <div className="flex flex-col items-center justify-center py-12 gap-4">
              <LoadingSpinner size="lg" />
              <div className="text-center">
                <p className="text-sm font-medium">
                  {resumeState === 'ready' ? 'Finding your best matches...' : 'Computing keyword matches...'}
                </p>
                <p className="text-xs text-muted-foreground mt-1 max-w-sm">
                  {resumeState === 'ready'
                    ? 'SBERT AI ranking jobs by compatibility. Cached results load in ~1 second.'
                    : 'Matching against active job listings...'}
                </p>
              </div>
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 w-full max-w-4xl">
                {[1, 2, 3, 4].map(i => (
                  <div key={i} className="h-56 rounded-xl bg-muted/50 animate-pulse" />
                ))}
              </div>
            </div>
          )}

          {/* Error */}
          {!isLoadingMain && matchError && resumeState === 'ready' && (
            <EmptyState
              icon={<Upload className="h-8 w-8" />}
              title="No Matches Yet"
              description={matchError}
              action={
                <button onClick={() => loadMatches(true)}
                  className="flex items-center gap-2 rounded-lg bg-primary px-4 py-2 text-sm font-medium text-white">
                  <RefreshCw className="h-4 w-4" /> Try Again
                </button>
              }
            />
          )}

          {/* Empty — no resume and no skills selected */}
          {!loadingDash && !isLoadingMain && resumeState !== 'ready' && selectedSkills.length === 0 && (
            <div className="rounded-xl border border-dashed border-border bg-muted/10 p-10 text-center">
              <p className="text-sm text-muted-foreground">
                Upload your resume above or select skills to see matching jobs.
              </p>
            </div>
          )}

          {/* Match cards */}
          {!isLoadingMain && filtered.length > 0 && (
            <div className="grid gap-4 sm:grid-cols-2">
              {filtered.map(match => (
                <MatchCard
                  key={match.job_id}
                  match={match}
                  onApplied={handleApplied}
                  onSaved={handleSaved}
                />
              ))}
            </div>
          )}

          {/* No results after filter */}
          {!isLoadingMain && activeMatches.length > 0 && filtered.length === 0 && (
            <div className="rounded-xl border border-border bg-card p-8 text-center">
              <p className="text-sm text-muted-foreground">No matches for this filter.</p>
              <button
                onClick={() => { setScoreFilter('all'); setTypeFilter('all'); setTabFilter('all') }}
                className="mt-3 text-xs text-primary hover:underline"
              >
                Clear filters
              </button>
            </div>
          )}
        </div>

      </div>
    </AppLayout>
  )
}