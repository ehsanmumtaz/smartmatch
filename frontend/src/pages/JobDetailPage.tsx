import { useEffect, useState } from 'react'
import { useNavigate, useParams } from 'react-router-dom'
import {
  ArrowLeft, MapPin, Building2, Calendar,
  Sparkles, Clock, Briefcase, DollarSign,
} from 'lucide-react'
import { AppLayout } from '@/components/common/AppLayout'
import { ScoreBadge } from '@/components/common/ScoreBadge'
import { SkillTag } from '@/components/common/SkillTag'
import { ShapChart } from '@/components/seeker/ShapChart'
import { ShapBar } from '@/components/common/ShapBar'
import { Badge } from '@/components/common/Badge'
import { LoadingSpinner } from '@/components/common/LoadingSpinner'
import { useAuth } from '@/contexts/AuthContext'
import jobService from '@/services/jobService'
import matchingService from '@/services/matchingService'
import { toast } from 'sonner'
import type { Job, ShapValue, WeightsUsed } from '@/types'
import { cn } from '@/lib/utils'

const JOB_TYPE_LABELS: Record<string, string> = {
  full_time: 'Full-Time', part_time: 'Part-Time',
  contract: 'Contract', internship: 'Internship',
  remote: 'Remote', hybrid: 'Hybrid',
}

export default function JobDetailPage() {
  const { id }   = useParams<{ id: string }>()
  const navigate = useNavigate()
  const { user } = useAuth()

  const [job,        setJob]        = useState<Job | null>(null)
  const [score,      setScore]      = useState<number | null>(null)
  const [shap,       setShap]       = useState<ShapValue[]>([])
  const [explanation,setExplanation]= useState('')
  const [weights,    setWeights]    = useState<WeightsUsed | null>(null)
  const [loading,    setLoading]    = useState(true)
  const [applying,   setApplying]   = useState(false)
  const [applied,    setApplied]    = useState(false)

  useEffect(() => {
    if (!id) return

    const load = async () => {
      setLoading(true)
      try {
        const jobData = await jobService.getJobById(Number(id))
        setJob(jobData)
        setApplied(jobData.is_applied)

        // Get match data if user is a seeker
        if (user?.role === 'job_seeker') {
          try {
            const matchData = await matchingService.getJobMatch(Number(id))
            setScore(matchData.match_score)
            setShap(matchData.shap_values || [])
            setExplanation(matchData.explanation || '')
            setWeights(matchData.weights_used)
          } catch {
            // No resume uploaded — match data not available
          }
        }
      } catch {
        toast.error('Could not load job details.')
        navigate(-1)
      } finally {
        setLoading(false)
      }
    }

    load()
  }, [id, user])

  const handleApply = async () => {
    if (!job || applied) return
    setApplying(true)
    try {
      await jobService.applyToJob(job.id)
      setApplied(true)
      toast.success('Application submitted!')
    } catch (err: unknown) {
      const error = err as { response?: { data?: { error?: string } } }
      toast.error(error?.response?.data?.error || 'Could not apply.')
    } finally {
      setApplying(false)
    }
  }

  if (loading) {
    return (
      <AppLayout role={user?.role === 'employer' ? 'employer' : 'job_seeker'}>
        <div className="flex h-full items-center justify-center">
          <LoadingSpinner size="lg" />
        </div>
      </AppLayout>
    )
  }

  if (!job) return null

  return (
    <AppLayout role={user?.role === 'employer' ? 'employer' : 'job_seeker'}>
      <div className="p-4 sm:p-6 max-w-4xl mx-auto space-y-6">

        {/* Back button */}
        <button
          onClick={() => navigate(-1)}
          className="flex items-center gap-1.5 text-sm text-muted-foreground hover:text-foreground transition-colors"
        >
          <ArrowLeft className="h-4 w-4" />
          Back
        </button>

        {/* Job Header */}
        <div className="rounded-xl border border-border bg-card p-6">
          <div className="flex flex-wrap items-start justify-between gap-4">
            <div className="flex-1 min-w-0">
              <h1 className="font-display text-2xl font-bold sm:text-3xl">{job.title}</h1>

              <div className="mt-3 flex flex-wrap items-center gap-x-4 gap-y-2 text-sm text-muted-foreground">
                <span className="flex items-center gap-1.5">
                  <Building2 className="h-4 w-4" /> {job.company}
                </span>
                <span className="flex items-center gap-1.5">
                  <MapPin className="h-4 w-4" /> {job.location}
                </span>
                <span className="flex items-center gap-1.5">
                  <Calendar className="h-4 w-4" />
                  Posted {new Date(job.created_at).toLocaleDateString('en-PK', { day: 'numeric', month: 'short', year: 'numeric' })}
                </span>
              </div>

              <div className="mt-3 flex flex-wrap gap-2">
                <Badge variant="outline">
                  <Briefcase className="h-3 w-3 mr-1" />
                  {JOB_TYPE_LABELS[job.job_type] || job.job_type}
                </Badge>
                <Badge variant="outline" className="capitalize">
                  {job.experience_level}-Level
                </Badge>
                {job.salary_range && (
                  <Badge variant="secondary">
                    <DollarSign className="h-3 w-3 mr-1" />
                    {job.salary_range}
                  </Badge>
                )}
              </div>
            </div>

            {/* Score ring */}
            {score !== null && user?.role === 'job_seeker' && (
              <ScoreBadge score={score} size="lg" />
            )}
          </div>

          {/* Apply button */}
          {user?.role === 'job_seeker' && (
            <button
              onClick={handleApply}
              disabled={applied || applying}
              className={cn(
                'mt-5 w-full rounded-lg py-3 text-sm font-semibold transition-colors',
                applied
                  ? 'bg-green-600 text-white cursor-default'
                  : 'bg-primary text-primary-foreground hover:bg-primary/90',
                applying && 'opacity-70 cursor-wait',
              )}
            >
              {applying ? 'Submitting...' : applied ? '✓ Application Submitted' : 'Apply for This Job'}
            </button>
          )}
        </div>

        {/* Match Analysis — Seeker only */}
        {user?.role === 'job_seeker' && score !== null && (
          <div className="rounded-xl border border-primary/30 bg-primary/5 p-6">
            <div className="flex items-center gap-2 mb-4">
              <Sparkles className="h-5 w-5 text-primary" />
              <h2 className="font-display text-lg font-bold">Your Match Analysis</h2>
            </div>

            <div className="grid gap-6 sm:grid-cols-3 mb-5">
              <div className="rounded-lg border border-border bg-card p-4 text-center">
                <p className="text-xs text-muted-foreground mb-1">Final Score</p>
                <p className={cn(
                  'text-2xl font-display font-bold',
                  score >= 70 ? 'text-green-600' : score >= 40 ? 'text-amber-600' : 'text-red-600',
                )}>
                  {Math.round(score)}%
                </p>
              </div>
              <div className="rounded-lg border border-border bg-card p-4 text-center">
                <p className="text-xs text-muted-foreground mb-1">Skill Coverage</p>
                <p className="text-2xl font-display font-bold text-primary">
                  {shap.filter(s => s.has_skill).length}/{job.required_skills?.length || 0}
                </p>
              </div>
              <div className="rounded-lg border border-border bg-card p-4 text-center">
                <p className="text-xs text-muted-foreground mb-1">AI Method</p>
                <p className="text-sm font-semibold">Context-Based SBERT</p>
              </div>
            </div>

            {/* Context weights */}
            {weights && (
              <div className="mb-5 rounded-lg border border-border bg-card p-4">
                <p className="text-xs font-semibold text-muted-foreground uppercase mb-3">
                  Dynamic Section Weights (Context-Based)
                </p>
                <div className="space-y-2">
                  {[
                    { label: 'Skills',     value: weights.skills },
                    { label: 'Experience', value: weights.experience },
                    { label: 'Education',  value: weights.education },
                  ].map(w => (
                    <div key={w.label} className="flex items-center gap-3 text-sm">
                      <span className="w-20 text-muted-foreground">{w.label}</span>
                      <div className="flex-1 h-2 rounded-full bg-muted overflow-hidden">
                        <div
                          className="h-full bg-primary rounded-full"
                          style={{ width: `${(w.value * 100).toFixed(0)}%` }}
                        />
                      </div>
                      <span className="w-10 text-right font-medium">
                        {(w.value * 100).toFixed(0)}%
                      </span>
                    </div>
                  ))}
                </div>
                <p className="mt-2 text-xs text-muted-foreground">
                  ✨ Weights computed from job description context — not hardcoded
                </p>
              </div>
            )}

            {/* Explanation text */}
            {explanation && (
              <p className="text-sm text-foreground/80 leading-relaxed mb-5 italic">
                "{explanation}"
              </p>
            )}

            {/* SHAP Chart */}
            {shap.length > 0 && (
              <div>
                <p className="text-xs font-semibold text-muted-foreground uppercase mb-3">
                  Skill Contribution Chart
                </p>
                <ShapChart values={shap} />
              </div>
            )}
          </div>
        )}

        {/* Job Description */}
        <div className="rounded-xl border border-border bg-card p-6">
          <h2 className="font-display text-lg font-bold mb-4">Job Description</h2>
          <div className="prose prose-sm dark:prose-invert max-w-none">
            <p className="text-sm text-foreground/85 leading-relaxed whitespace-pre-line">
              {job.description}
            </p>
          </div>
        </div>

        {/* Required Skills */}
        {job.required_skills?.length > 0 && (
          <div className="rounded-xl border border-border bg-card p-6">
            <h2 className="font-display text-lg font-bold mb-4">Required Skills</h2>
            <div className="flex flex-wrap gap-2">
              {job.required_skills.map(skill => {
                const covered = shap.find(
                  s => s.skill.toLowerCase() === skill.toLowerCase()
                )?.has_skill
                return (
                  <SkillTag
                    key={skill}
                    label={skill}
                    variant={covered === true ? 'success' : covered === false ? 'outline' : 'default'}
                  />
                )
              })}
            </div>
            {user?.role === 'job_seeker' && shap.length > 0 && (
              <p className="mt-3 text-xs text-muted-foreground">
                <span className="inline-block w-3 h-3 rounded-full bg-green-500 mr-1" />
                Green = you have it
                <span className="ml-3 inline-block w-3 h-3 rounded-full border border-border mr-1" />
                Outline = skill gap
              </p>
            )}
          </div>
        )}

        {/* Apply button at bottom */}
        {user?.role === 'job_seeker' && (
          <button
            onClick={handleApply}
            disabled={applied || applying}
            className={cn(
              'w-full rounded-xl py-4 text-sm font-semibold transition-colors',
              applied
                ? 'bg-green-600 text-white cursor-default'
                : 'bg-primary text-primary-foreground hover:bg-primary/90',
            )}
          >
            {applying ? 'Submitting...' : applied ? '✓ Application Submitted' : 'Apply for This Job'}
          </button>
        )}

      </div>
    </AppLayout>
  )
}