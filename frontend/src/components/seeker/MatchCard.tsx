import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { MapPin, Building2, Sparkles, Bookmark, Clock } from 'lucide-react'
import { ScoreBadge } from '@/components/common/ScoreBadge'
import { ShapBar } from '@/components/common/ShapBar'
import { Badge } from '@/components/common/Badge'
import { cn } from '@/lib/utils'
import jobService from '@/services/jobService'
import { toast } from 'sonner'
import type { MatchResult } from '@/types'

interface Props {
  match:         MatchResult
  onApplied?:   (jobId: number) => void
  onSaved?:     (jobId: number, saved: boolean) => void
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

export function MatchCard({ match, onApplied, onSaved }: Props) {
  const navigate  = useNavigate()
  const [applied, setApplied] = useState(match.is_applied)
  const [saved,   setSaved]   = useState(match.is_saved)
  const [loading, setLoading] = useState<'apply' | 'save' | null>(null)

  const handleApply = async (e: React.MouseEvent) => {
    e.stopPropagation()
    if (applied || loading) return

    setLoading('apply')
    try {
      await jobService.applyToJob(match.job_id)
      setApplied(true)
      toast.success('Application sent!')
      onApplied?.(match.job_id)
    } catch (err: unknown) {
      const error = err as { response?: { data?: { error?: string } } }
      toast.error(error?.response?.data?.error || 'Could not apply.')
    } finally {
      setLoading(null)
    }
  }

  const handleSave = async (e: React.MouseEvent) => {
    e.stopPropagation()
    if (loading) return

    setLoading('save')
    try {
      await jobService.saveJob(match.job_id)
      setSaved(prev => !prev)
      toast.success(saved ? 'Job removed from saved.' : 'Job saved!')
      onSaved?.(match.job_id, !saved)
    } catch {
      toast.error('Could not save job.')
    } finally {
      setLoading(null)
    }
  }

  return (
    <div
      className="group rounded-xl border border-border bg-card p-5 transition-all hover:shadow-md hover:border-primary/20 cursor-pointer"
      onClick={() => navigate(`/job/${match.job_id}`)}
    >
      {/* Header: title + score */}
      <div className="flex items-start justify-between gap-3">
        <div className="min-w-0 flex-1">
          <h3 className="font-display font-semibold text-base leading-snug truncate group-hover:text-primary transition-colors">
            {match.title}
          </h3>

          <div className="mt-1.5 flex items-center gap-1.5 text-sm text-muted-foreground">
            <Building2 className="h-3.5 w-3.5 shrink-0" />
            <span className="truncate">{match.company}</span>
          </div>

          <div className="mt-1 flex flex-wrap items-center gap-2">
            <div className="flex items-center gap-1 text-xs text-muted-foreground">
              <MapPin className="h-3 w-3" />
              {match.location}
            </div>
            <Badge variant="outline" className="text-[11px] py-0">
              {JOB_TYPE_LABELS[match.job_type] || match.job_type}
            </Badge>
            <span className="text-xs text-muted-foreground">
              {EXP_LABELS[match.experience_level] || match.experience_level}
            </span>
          </div>
        </div>

        {/* Score ring */}
        <div className="shrink-0">
          <ScoreBadge score={match.match_score} size="md" />
        </div>
      </div>

      {/* Salary */}
      {match.salary_range && match.salary_range !== 'Competitive' && (
        <div className="mt-2 text-xs text-muted-foreground">
          💰 {match.salary_range}
        </div>
      )}

      <div className="my-4 h-px bg-border" />

      {/* SHAP Explanation */}
      <div>
        <div className="mb-2 flex items-center gap-1.5">
          <Sparkles className="h-3.5 w-3.5 text-primary" />
          <span className="text-xs font-semibold text-primary">Why this score?</span>
        </div>

        {match.shap_values && match.shap_values.length > 0 ? (
          <>
            <ShapBar values={match.shap_values} max={3} />
            {match.explanation && (
              <p className="text-xs text-muted-foreground mt-1.5 italic leading-relaxed">
                {match.explanation}
              </p>
            )}
          </>
        ) : (
          <div className="space-y-1">
            <div className="flex items-center gap-2 text-xs text-muted-foreground">
              <span className="h-1.5 w-1.5 rounded-full bg-amber-400 shrink-0" />
              No required skills listed for this job
          </div>
          <p className="text-xs text-muted-foreground italic">
            {match.explanation || `${Math.round(match.match_score)}% semantic match based on job description.`}
          </p>
        </div>
      )}
      </div>

      {/* Skill coverage */}
      <div className="mt-3 flex items-center gap-3 text-xs text-muted-foreground">
        <div className="flex items-center gap-1">
          <Clock className="h-3 w-3" />
          {match.posted_at}
        </div>
        <div className="h-3 w-px bg-border" />
        <span>
          {Math.round(match.skill_coverage)}% skill coverage
        </span>
      </div>

      {/* Actions */}
      <div
        className="mt-4 flex items-center gap-2"
        onClick={e => e.stopPropagation()}
      >
        <button
          onClick={() => navigate(`/job/${match.job_id}`)}
          className="flex-1 rounded-lg border border-border py-2 text-sm font-medium hover:bg-accent transition-colors"
        >
          View Details
        </button>

        <button
          onClick={handleApply}
          disabled={applied || loading === 'apply'}
          className={cn(
            'flex-1 rounded-lg py-2 text-sm font-semibold transition-colors',
            applied
              ? 'bg-green-600 text-white cursor-default'
              : 'bg-primary text-primary-foreground hover:bg-primary/90',
            loading === 'apply' && 'opacity-70 cursor-wait',
          )}
        >
          {applied ? 'Applied ✓' : loading === 'apply' ? 'Applying...' : 'Apply'}
        </button>

        <button
          onClick={handleSave}
          disabled={loading === 'save'}
          className={cn(
            'flex h-9 w-9 items-center justify-center rounded-lg border border-border transition-colors',
            saved
              ? 'border-primary bg-primary/10 text-primary'
              : 'hover:bg-accent text-muted-foreground hover:text-foreground',
          )}
        >
          <Bookmark className={cn('h-4 w-4', saved && 'fill-primary')} />
        </button>
      </div>
    </div>
  )
}