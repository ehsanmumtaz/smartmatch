import { useEffect, useState, useCallback } from 'react'
import {
  Radar, RadarChart, PolarGrid, PolarAngleAxis,
  PolarRadiusAxis, ResponsiveContainer, Tooltip,
} from 'recharts'
import {
  BookOpen, CheckCircle2, Circle, Clock,
  ChevronDown, ChevronUp, ExternalLink, Target,
  Search, Star, DollarSign, Lightbulb, Wrench,
  Code2, Calculator, Map, Sparkles, Trophy,
} from 'lucide-react'
import { AppLayout } from '@/components/common/AppLayout'
import { LoadingSpinner } from '@/components/common/LoadingSpinner'
import { EmptyState } from '@/components/common/EmptyState'
import { Badge } from '@/components/common/Badge'
import api from '@/services/api'
import { toast } from 'sonner'
import { cn } from '@/lib/utils'

interface ITRole {
  id: number; name: string; slug: string; description: string
  category: string; icon: string; display_order: number; skills_count: number
}
interface Resource {
  id: number; title: string; platform: string; url: string
  duration_estimate: string; is_free: boolean; rating: number | null
  price_usd: string; instructor: string
}
interface SkillDetail {
  why_important?: string; key_concepts?: string[]; tools_to_install?: string[]
  mini_project?: string
  books?: { title: string; author: string; is_free: boolean; url?: string }[]
  pro_tips?: string[]
}
interface SkillGap {
  role_skill_id: number; skill_name: string; canonical_name: string
  skill_level: string; learning_phase: number; phase_name: string
  importance_score: number; estimated_hours: number; coverage_score: number
  priority_score: number; status: string; search_terms: string[]
  skill_detail: SkillDetail; resources: Resource[]
}
interface RoadmapPhase {
  phase: number; name: string; weeks: string; goal: string
  skills: string[]; projects: string[]; milestone: string; estimated_weeks: number
}
interface GapData {
  role: ITRole; user_skills: string[]
  summary: { total: number; covered: number; partial: number; missing: number; coverage_percent: number }
  timeline: { total_hours_remaining: number; phase_hours: Record<string, number> }
  radar_data: Record<string, number | null>
  skill_gaps: SkillGap[]; roadmap_phases: RoadmapPhase[]; roadmap_overview: string
}

// ─────────────────────────────────────────
// FR-33 Thresholds (SRS: Covered >= 0.80, Partial 0.50-0.80, Absent < 0.50)
// ─────────────────────────────────────────
const COVERED_THRESHOLD = 0.80
const PARTIAL_THRESHOLD  = 0.50

const PLATFORM_CONFIG: Record<string, { label: string; color: string }> = {
  youtube:  { label: 'YouTube',  color: 'text-red-600 bg-red-50 dark:bg-red-950/30 dark:text-red-400' },
  coursera: { label: 'Coursera', color: 'text-blue-600 bg-blue-50 dark:bg-blue-950/30 dark:text-blue-400' },
  udemy:    { label: 'Udemy',    color: 'text-orange-600 bg-orange-50 dark:bg-orange-950/30 dark:text-orange-400' },
  edx:      { label: 'edX',     color: 'text-purple-600 bg-purple-50 dark:bg-purple-950/30 dark:text-purple-400' },
  docs:     { label: 'Docs',    color: 'text-green-600 bg-green-50 dark:bg-green-950/30 dark:text-green-400' },
  github:   { label: 'GitHub',  color: 'text-gray-700 bg-gray-100 dark:bg-gray-800 dark:text-gray-300' },
  book:     { label: 'Book',    color: 'text-amber-700 bg-amber-50 dark:bg-amber-950/30 dark:text-amber-400' },
  udacity:  { label: 'Udacity', color: 'text-blue-800 bg-blue-50 dark:bg-blue-950/30 dark:text-blue-300' },
  other:    { label: 'Resource',color: 'text-muted-foreground bg-muted' },
}
function platformStyle(platform: string) {
  return PLATFORM_CONFIG[platform] ?? PLATFORM_CONFIG.other
}

// ─────────────────────────────────────────
// Timeline Calculator
// ─────────────────────────────────────────
function TimelineCalculator({ timeline, phases }: { timeline: GapData['timeline']; phases: RoadmapPhase[] }) {
  const [hoursPerDay, setHoursPerDay] = useState(2)
  const totalHours = timeline.total_hours_remaining
  const days   = totalHours / hoursPerDay
  const months = days / 30
  const weeks  = days / 7
  const phaseEntries = Object.entries(timeline.phase_hours)

  return (
    <div className="rounded-2xl border border-primary/30 bg-gradient-to-br from-primary/5 to-violet-500/5 p-5 space-y-4">
      <div className="flex items-center gap-2">
        <Calculator className="h-5 w-5 text-primary" />
        <h3 className="font-display font-semibold">Timeline Calculator</h3>
      </div>
      <p className="text-sm text-muted-foreground">
        You have approximately{' '}
        <span className="font-bold text-foreground">{Math.round(totalHours)} hours</span>
        {' '}of learning remaining. How much time can you dedicate daily?
      </p>
      <div className="space-y-2">
        <div className="flex items-center justify-between text-sm">
          <label className="font-medium">Hours per day</label>
          <span className="font-bold text-primary text-lg">{hoursPerDay}h</span>
        </div>
        <input type="range" min={0.5} max={8} step={0.5} value={hoursPerDay}
          onChange={e => setHoursPerDay(Number(e.target.value))}
          className="w-full accent-primary" />
        <div className="flex justify-between text-xs text-muted-foreground">
          <span>0.5h</span><span>2h</span><span>4h</span><span>8h</span>
        </div>
      </div>
      <div className="grid grid-cols-3 gap-3">
        <div className="rounded-xl border border-border bg-card p-3 text-center">
          <p className="text-2xl font-display font-bold text-primary">{Math.ceil(months)}</p>
          <p className="text-xs text-muted-foreground mt-0.5">months</p>
        </div>
        <div className="rounded-xl border border-border bg-card p-3 text-center">
          <p className="text-2xl font-display font-bold">{Math.ceil(weeks)}</p>
          <p className="text-xs text-muted-foreground mt-0.5">weeks</p>
        </div>
        <div className="rounded-xl border border-border bg-card p-3 text-center">
          <p className="text-2xl font-display font-bold">{Math.ceil(days)}</p>
          <p className="text-xs text-muted-foreground mt-0.5">days</p>
        </div>
      </div>
      {phaseEntries.length > 0 && (
        <div className="space-y-2">
          <p className="text-xs font-semibold text-muted-foreground uppercase">Breakdown by Phase</p>
          {phaseEntries.map(([phase, hours]) => {
            const phaseData  = phases.find(p => String(p.phase) === phase)
            const phaseDays  = hours / hoursPerDay
            const phaseWeeks = Math.ceil(phaseDays / 7)
            return (
              <div key={phase} className="flex items-center justify-between text-sm">
                <div className="flex items-center gap-2">
                  <div className="h-2 w-2 rounded-full bg-primary" />
                  <span className="text-muted-foreground">
                    Phase {phase}{phaseData ? `: ${phaseData.name}` : ''}
                  </span>
                </div>
                <span className="font-medium">{phaseWeeks} weeks ({Math.round(hours)}h)</span>
              </div>
            )
          })}
        </div>
      )}
      <p className="text-xs text-muted-foreground italic">
        * Consistent daily practice is more effective than weekend marathons.
      </p>
    </div>
  )
}

// ─────────────────────────────────────────
// Roadmap Phases Section
// ─────────────────────────────────────────
function RoadmapPhasesSection({ phases, overview }: { phases: RoadmapPhase[]; overview: string }) {
  if (!phases || phases.length === 0) return null
  return (
    <div className="rounded-2xl border border-border bg-card p-5 space-y-4">
      <div className="flex items-center gap-2">
        <Map className="h-5 w-5 text-primary" />
        <h3 className="font-display font-semibold">Your Learning Roadmap</h3>
      </div>
      {overview && <p className="text-sm text-muted-foreground leading-relaxed">{overview}</p>}
      <div className="space-y-4">
        {phases.map((phase, i) => (
          <div key={phase.phase} className="relative">
            {i < phases.length - 1 && (
              <div className="absolute left-5 top-12 bottom-0 w-0.5 bg-border" />
            )}
            <div className="flex gap-4">
              <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-full bg-primary/10 text-primary font-bold text-sm border border-primary/20">
                {phase.phase}
              </div>
              <div className="flex-1 min-w-0 pb-4">
                <div className="flex flex-wrap items-center gap-2 mb-1">
                  <h4 className="font-display font-semibold">{phase.name}</h4>
                  <span className="text-xs text-muted-foreground bg-muted px-2 py-0.5 rounded-full">
                    ~{phase.estimated_weeks} weeks
                  </span>
                </div>
                <p className="text-sm text-muted-foreground mb-3">{phase.goal}</p>
                {phase.skills && phase.skills.length > 0 && (
                  <div className="mb-3">
                    <p className="text-xs font-semibold text-muted-foreground uppercase mb-1.5">Focus Skills</p>
                    <div className="flex flex-wrap gap-1.5">
                      {phase.skills.map(s => (
                        <span key={s} className="rounded-full bg-primary/10 text-primary px-2.5 py-0.5 text-xs font-medium">{s}</span>
                      ))}
                    </div>
                  </div>
                )}
                {phase.projects && phase.projects.length > 0 && (
                  <div className="mb-2">
                    <p className="text-xs font-semibold text-muted-foreground uppercase mb-1.5">Projects to Build</p>
                    <ul className="space-y-1">
                      {phase.projects.map((proj, pi) => (
                        <li key={pi} className="flex items-start gap-1.5 text-xs text-foreground">
                          <Code2 className="h-3 w-3 text-primary shrink-0 mt-0.5" />
                          {proj}
                        </li>
                      ))}
                    </ul>
                  </div>
                )}
                <div className="flex items-start gap-1.5 rounded-lg bg-green-50 dark:bg-green-950/20 border border-green-200 dark:border-green-800/30 px-3 py-2">
                  <Trophy className="h-3.5 w-3.5 text-green-600 shrink-0 mt-0.5" />
                  <p className="text-xs text-green-700 dark:text-green-400 font-medium">{phase.milestone}</p>
                </div>
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}

// ─────────────────────────────────────────
// Skill Detail Panel
// ─────────────────────────────────────────
function SkillDetailPanel({ gap }: { gap: SkillGap }) {
  const detail  = gap.skill_detail || {}
  const freeRes = gap.resources.filter(r => r.is_free)
  const paidRes = gap.resources.filter(r => !r.is_free)
  const [resTab, setResTab] = useState<'free' | 'paid'>('free')

  return (
    <div className="border-t border-border bg-muted/10 p-4 space-y-5">
      {detail.why_important && (
        <div className="flex gap-2">
          <Lightbulb className="h-4 w-4 text-amber-500 shrink-0 mt-0.5" />
          <p className="text-sm text-muted-foreground leading-relaxed">{detail.why_important}</p>
        </div>
      )}
      <div className="grid gap-4 sm:grid-cols-2">
        {detail.key_concepts && detail.key_concepts.length > 0 && (
          <div className="rounded-xl border border-border bg-card p-4">
            <p className="text-xs font-bold uppercase text-muted-foreground mb-2 flex items-center gap-1.5">
              <BookOpen className="h-3.5 w-3.5" />Key Concepts to Learn
            </p>
            <ul className="space-y-1.5">
              {detail.key_concepts.map((concept, i) => (
                <li key={i} className="flex items-start gap-1.5 text-xs">
                  <span className="text-primary font-bold shrink-0">{i + 1}.</span>
                  <span>{concept}</span>
                </li>
              ))}
            </ul>
          </div>
        )}
        {detail.tools_to_install && detail.tools_to_install.length > 0 && (
          <div className="rounded-xl border border-border bg-card p-4">
            <p className="text-xs font-bold uppercase text-muted-foreground mb-2 flex items-center gap-1.5">
              <Wrench className="h-3.5 w-3.5" />Tools to Install
            </p>
            <ul className="space-y-1.5">
              {detail.tools_to_install.map((tool, i) => (
                <li key={i} className="flex items-start gap-1.5 text-xs">
                  <span className="text-green-500 font-bold shrink-0">+</span>
                  <span className="font-mono text-xs">{tool}</span>
                </li>
              ))}
            </ul>
          </div>
        )}
      </div>
      {detail.mini_project && (
        <div className="rounded-xl border border-primary/20 bg-primary/5 p-4">
          <p className="text-xs font-bold uppercase text-primary mb-1.5 flex items-center gap-1.5">
            <Code2 className="h-3.5 w-3.5" />Practice Project
          </p>
          <p className="text-sm">{detail.mini_project}</p>
        </div>
      )}
      {detail.pro_tips && detail.pro_tips.length > 0 && (
        <div className="rounded-xl border border-amber-200 dark:border-amber-800/30 bg-amber-50 dark:bg-amber-950/20 p-4">
          <p className="text-xs font-bold uppercase text-amber-700 dark:text-amber-400 mb-2 flex items-center gap-1.5">
            <Sparkles className="h-3.5 w-3.5" />Pro Tips
          </p>
          <ul className="space-y-1.5">
            {detail.pro_tips.map((tip, i) => (
              <li key={i} className="text-xs text-amber-800 dark:text-amber-300 flex items-start gap-1.5">
                <span className="shrink-0">✦</span>{tip}
              </li>
            ))}
          </ul>
        </div>
      )}
      {detail.books && detail.books.length > 0 && (
        <div>
          <p className="text-xs font-bold uppercase text-muted-foreground mb-2 flex items-center gap-1.5">
            <BookOpen className="h-3.5 w-3.5" />Recommended Books
          </p>
          <div className="space-y-2">
            {detail.books.map((book, i) => (
              <div key={i} className="flex items-center gap-2 text-xs">
                {book.is_free ? (
                  <span className="rounded px-1.5 py-0.5 bg-green-100 text-green-700 dark:bg-green-950/30 dark:text-green-400 font-bold shrink-0">FREE</span>
                ) : (
                  <span className="rounded px-1.5 py-0.5 bg-muted text-muted-foreground font-bold shrink-0">PAID</span>
                )}
                {book.url ? (
                  <a href={book.url} target="_blank" rel="noopener noreferrer"
                    className="font-medium hover:text-primary hover:underline transition-colors">{book.title}</a>
                ) : (
                  <span className="font-medium">{book.title}</span>
                )}
                <span className="text-muted-foreground">by {book.author}</span>
              </div>
            ))}
          </div>
        </div>
      )}
      {gap.search_terms && gap.search_terms.length > 0 && (
        <div>
          <p className="text-xs font-bold uppercase text-muted-foreground mb-2 flex items-center gap-1.5">
            <Search className="h-3.5 w-3.5" />Search These on YouTube / Google
          </p>
          <div className="flex flex-wrap gap-2">
            {gap.search_terms.map((term, i) => (
              <a key={i}
                href={`https://www.youtube.com/results?search_query=${encodeURIComponent(term)}`}
                target="_blank" rel="noopener noreferrer"
                className="flex items-center gap-1.5 rounded-full border border-border bg-background px-3 py-1 text-xs hover:border-primary/40 hover:bg-accent transition-colors">
                <Search className="h-3 w-3 text-muted-foreground" />
                {term}
                <ExternalLink className="h-3 w-3 text-muted-foreground" />
              </a>
            ))}
          </div>
        </div>
      )}
      {(freeRes.length > 0 || paidRes.length > 0) && (
        <div>
          <div className="flex items-center gap-2 mb-3">
            <button onClick={() => setResTab('free')}
              className={cn('rounded-full px-3 py-1 text-xs font-medium transition-colors',
                resTab === 'free' ? 'bg-green-600 text-white' : 'border border-border hover:bg-accent')}>
              Free Resources ({freeRes.length})
            </button>
            {paidRes.length > 0 && (
              <button onClick={() => setResTab('paid')}
                className={cn('flex items-center gap-1 rounded-full px-3 py-1 text-xs font-medium transition-colors',
                  resTab === 'paid' ? 'bg-amber-600 text-white' : 'border border-border hover:bg-accent')}>
                <DollarSign className="h-3 w-3" />
                Paid Courses ({paidRes.length})
              </button>
            )}
          </div>
          <div className="space-y-2">
            {(resTab === 'free' ? freeRes : paidRes).map(r => {
              const pStyle = platformStyle(r.platform)
              return (
                <a key={r.id} href={r.url} target="_blank" rel="noopener noreferrer"
                  className="flex items-start gap-3 rounded-xl border border-border bg-card p-3 hover:border-primary/30 hover:bg-accent transition-colors group">
                  <span className={cn('shrink-0 rounded px-2 py-1 text-[10px] font-bold mt-0.5', pStyle.color)}>
                    {pStyle.label}
                  </span>
                  <div className="flex-1 min-w-0">
                    <p className="text-sm font-medium truncate group-hover:text-primary transition-colors">{r.title}</p>
                    <div className="flex items-center gap-3 mt-0.5">
                      {r.instructor && <span className="text-xs text-muted-foreground truncate">{r.instructor}</span>}
                      {r.duration_estimate && <span className="text-xs text-muted-foreground shrink-0">{r.duration_estimate}</span>}
                      {r.rating && (
                        <span className="flex items-center gap-0.5 text-xs text-amber-600 shrink-0">
                          <Star className="h-3 w-3 fill-amber-500 text-amber-500" />{r.rating}
                        </span>
                      )}
                      {!r.is_free && r.price_usd && (
                        <span className="text-xs font-semibold text-amber-700 dark:text-amber-400 shrink-0">{r.price_usd}</span>
                      )}
                    </div>
                  </div>
                  <ExternalLink className="h-4 w-4 text-muted-foreground shrink-0 group-hover:text-primary mt-0.5" />
                </a>
              )
            })}
          </div>
        </div>
      )}
    </div>
  )
}

// ─────────────────────────────────────────
// Skill Gap Row  — FR-33 thresholds applied
// ─────────────────────────────────────────
function SkillGapRow({ gap, onStatusChange }: {
  gap: SkillGap; onStatusChange: (id: number, status: string) => void
}) {
  const [expanded, setExpanded] = useState(false)

  const coveragePct = Math.round(gap.coverage_score * 100)

  // FR-33: Covered >= 0.80, Partial 0.50-0.80, Absent < 0.50
  const coverageBg =
    gap.coverage_score >= COVERED_THRESHOLD ? 'bg-green-500' :
    gap.coverage_score >= PARTIAL_THRESHOLD  ? 'bg-amber-400' :
    'bg-red-400'

  const priorityLabel =
    gap.priority_score >= 0.60 ? 'Critical' :
    gap.priority_score >= 0.30 ? 'Important' : 'Nice to have'
  const priorityColor =
    gap.priority_score >= 0.60 ? 'text-red-500' :
    gap.priority_score >= 0.30 ? 'text-amber-500' : 'text-green-500'

  const estHours = Math.round(gap.estimated_hours)

  const statusBtns = [
    { value: 'not_started', icon: <Circle className="h-3.5 w-3.5" />,      title: 'Not Started', active: 'bg-muted text-muted-foreground border border-border' },
    { value: 'learning',    icon: <Clock className="h-3.5 w-3.5" />,       title: 'Learning',    active: 'bg-amber-400 text-white' },
    { value: 'learned',     icon: <CheckCircle2 className="h-3.5 w-3.5" />, title: 'Learned',     active: 'bg-green-500 text-white' },
  ]

  return (
    <div className="rounded-xl border border-border bg-card overflow-hidden">
      <div className="flex items-center gap-3 p-4">
        <div className="flex gap-1 shrink-0">
          {statusBtns.map(btn => {
            const isActive = gap.status === btn.value
            return (
              <button key={btn.value}
                onClick={() => onStatusChange(gap.role_skill_id, btn.value)}
                title={btn.title}
                className={cn('flex h-7 w-7 items-center justify-center rounded-md transition-colors',
                  isActive ? btn.active : 'text-muted-foreground hover:bg-muted')}>
                {btn.icon}
              </button>
            )
          })}
        </div>
        <div className="flex-1 min-w-0">
          <div className="flex items-center gap-2 flex-wrap">
            <span className="font-semibold text-sm">{gap.skill_name}</span>
            <span className="text-[10px] bg-muted text-muted-foreground px-1.5 py-0.5 rounded font-medium capitalize">
              {gap.phase_name}
            </span>
            <span className="text-[10px] text-muted-foreground">~{estHours}h</span>
          </div>
          <div className="flex items-center gap-2 mt-1.5">
            <div className="h-1.5 w-24 rounded-full bg-muted overflow-hidden">
              <div className={cn('h-full rounded-full transition-all', coverageBg)}
                style={{ width: `${coveragePct}%` }} />
            </div>
            <span className="text-xs text-muted-foreground">{coveragePct}% covered</span>
          </div>
        </div>
        <div className="flex items-center gap-2 shrink-0">
          <span className={cn('hidden sm:block text-xs font-bold', priorityColor)}>{priorityLabel}</span>
          <button onClick={() => setExpanded(e => !e)}
            className="flex h-7 w-7 items-center justify-center rounded-md hover:bg-muted transition-colors text-muted-foreground">
            {expanded ? <ChevronUp className="h-4 w-4" /> : <ChevronDown className="h-4 w-4" />}
          </button>
        </div>
      </div>
      {expanded && <SkillDetailPanel gap={gap} />}
    </div>
  )
}

// ─────────────────────────────────────────
// Radar Chart
// ─────────────────────────────────────────
function SkillRadarChart({ radarData }: { radarData: Record<string, number | null> }) {
  const chartData = Object.entries(radarData)
    .filter(([, v]) => v !== null)
    .map(([domain, value]) => ({ domain, coverage: value ?? 0, required: 80 }))

  if (chartData.length === 0) {
    return <div className="flex h-48 items-center justify-center text-sm text-muted-foreground">No domain data</div>
  }

  return (
    <ResponsiveContainer width="100%" height={280}>
      <RadarChart data={chartData}>
        <PolarGrid stroke="hsl(var(--border))" />
        <PolarAngleAxis dataKey="domain" tick={{ fontSize: 11, fill: 'hsl(var(--muted-foreground))' }} />
        <PolarRadiusAxis angle={30} domain={[0, 100]} tick={{ fontSize: 9, fill: 'hsl(var(--muted-foreground))' }} />
        <Radar name="Required" dataKey="required" stroke="#DC2626" fill="#DC2626" fillOpacity={0.08} strokeWidth={1.5} strokeDasharray="4 2" />
        <Radar name="Your Skills" dataKey="coverage" stroke="hsl(var(--primary))" fill="hsl(var(--primary))" fillOpacity={0.25} strokeWidth={2} />
        <Tooltip contentStyle={{ background: 'hsl(var(--card))', border: '1px solid hsl(var(--border))', borderRadius: '8px', fontSize: '12px' }} />
      </RadarChart>
    </ResponsiveContainer>
  )
}

// ─────────────────────────────────────────
// MAIN PAGE
// ─────────────────────────────────────────
export default function CareerRoadmapPage() {
  const [roles,        setRoles]        = useState<ITRole[]>([])
  const [selectedRole, setSelectedRole] = useState<ITRole | null>(null)
  const [gapData,      setGapData]      = useState<GapData | null>(null)
  const [loading,      setLoading]      = useState(true)
  const [gapLoading,   setGapLoading]   = useState(false)
  const [search,       setSearch]       = useState('')
  const [catFilter,    setCatFilter]    = useState('all')
  const [statusFilter, setStatusFilter] = useState('all')
  const [skills,       setSkills]       = useState<SkillGap[]>([])
  const [activeTab,    setActiveTab]    = useState<'gaps' | 'roadmap' | 'timeline'>('gaps')
  // FR-34: controls whether all missing skills are visible
  const [showAllSkills, setShowAllSkills] = useState(false)

  useEffect(() => {
    api.get('/roadmap/roles/')
      .then(res => setRoles(res.data.roles || []))
      .catch(() => toast.error('Failed to load roles.'))
      .finally(() => setLoading(false))
  }, [])

  const loadGap = useCallback(async (role: ITRole) => {
    setSelectedRole(role)
    setGapLoading(true)
    setGapData(null)
    setActiveTab('gaps')
    setShowAllSkills(false)   // FR-34: reset when selecting a new role
    try {
      const res = await api.get(`/roadmap/roles/${role.id}/gap/`)
      setGapData(res.data)
      setSkills(res.data.skill_gaps || [])
    } catch {
      toast.error('Failed to load skill gap analysis.')
    } finally {
      setGapLoading(false)
    }
  }, [])

  const handleStatusChange = async (roleSkillId: number, newStatus: string) => {
    if (!selectedRole) return
    try {
      const res = await api.post('/roadmap/progress/', {
        role_id:       selectedRole.id,
        role_skill_id: roleSkillId,
        status:        newStatus,
      })
      setSkills(prev => prev.map(s => s.role_skill_id === roleSkillId ? { ...s, status: newStatus } : s))

      if (newStatus === 'learned') {
        const added = res.data.skill_added_to_resume
        toast.success(`Skill marked as learned!${added ? ' Added to your resume.' : ''}`)
        // FR-37: re-fetch gap so radar and priority update without page reload
        try {
          const gapRes = await api.get(`/roadmap/roles/${selectedRole.id}/gap/`)
          setGapData(gapRes.data)
          const updatedSkills = (gapRes.data.skill_gaps || []).map((g: SkillGap) => {
            const existing = skills.find(s => s.role_skill_id === g.role_skill_id)
            return existing ? { ...g, status: existing.status } : g
          })
          const finalSkills = updatedSkills.map((s: SkillGap) =>
            s.role_skill_id === roleSkillId ? { ...s, status: newStatus } : s,
          )
          setSkills(finalSkills)
        } catch {
          // radar update failed — optimistic update already applied
        }
      } else if (newStatus === 'learning') {
        toast.success('Skill marked as currently learning.')
      }
    } catch {
      toast.error('Failed to update progress.')
    }
  }

  const categories    = ['all', ...Array.from(new Set(roles.map(r => r.category)))]
  const filteredRoles = roles.filter(r => {
    const matchSearch = r.name.toLowerCase().includes(search.toLowerCase())
    const matchCat    = catFilter === 'all' || r.category === catFilter
    return matchSearch && matchCat
  })

  // FR-33: Use correct SRS thresholds (0.80 / 0.50)
  const filteredSkills = skills.filter(s => {
    if (statusFilter === 'covered')  return s.coverage_score >= COVERED_THRESHOLD
    if (statusFilter === 'partial')  return s.coverage_score >= PARTIAL_THRESHOLD && s.coverage_score < COVERED_THRESHOLD
    if (statusFilter === 'missing')  return s.coverage_score < PARTIAL_THRESHOLD
    if (statusFilter === 'learning') return s.status === 'learning'
    if (statusFilter === 'learned')  return s.status === 'learned'
    return true
  })

  // FR-34: cap missing skills at 10 by default
  const allMissingSkills  = filteredSkills.filter(s => s.coverage_score < PARTIAL_THRESHOLD)
  const coveredOrPartial  = filteredSkills.filter(s => s.coverage_score >= PARTIAL_THRESHOLD)
  const visibleMissing    = showAllSkills ? allMissingSkills : allMissingSkills.slice(0, 10)
  const displaySkills     = [...visibleMissing, ...coveredOrPartial]
  const hiddenMissingCount = allMissingSkills.length - 10
  const hasHiddenMissing  = !showAllSkills && hiddenMissingCount > 0

  // Phase grouping uses displaySkills so the cap is respected
  const skillsByPhase = displaySkills.reduce<Record<number, { phaseName: string; skills: SkillGap[] }>>((acc, s) => {
    const ph = s.learning_phase
    if (!acc[ph]) acc[ph] = { phaseName: s.phase_name, skills: [] }
    acc[ph].skills.push(s)
    return acc
  }, {})

  const learningCount = skills.filter(s => s.status === 'learning').length
  const learnedCount  = skills.filter(s => s.status === 'learned').length

  if (loading) {
    return (
      <AppLayout role="job_seeker">
        <div className="flex h-full items-center justify-center"><LoadingSpinner size="lg" /></div>
      </AppLayout>
    )
  }

  if (!selectedRole) {
    return (
      <AppLayout role="job_seeker">
        <div className="p-4 sm:p-6 max-w-5xl mx-auto space-y-6">
          <div>
            <h1 className="font-display text-2xl font-bold">Career Roadmap</h1>
            <p className="text-sm text-muted-foreground mt-0.5">
              Select a target IT role for a personalised skill gap analysis, learning timeline and project roadmap.
            </p>
          </div>
          <div className="flex flex-wrap gap-3">
            <input type="text" placeholder="Search roles..." value={search}
              onChange={e => setSearch(e.target.value)}
              className="flex-1 min-w-[180px] rounded-lg border border-input bg-background px-3.5 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-ring" />
            <div className="flex flex-wrap gap-2">
              {categories.map(cat => (
                <button key={cat} onClick={() => setCatFilter(cat)}
                  className={cn('rounded-full px-3 py-1 text-xs font-medium capitalize transition-colors',
                    catFilter === cat ? 'bg-primary text-primary-foreground' : 'border border-border hover:bg-accent')}>
                  {cat}
                </button>
              ))}
            </div>
          </div>
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
            {filteredRoles.map(role => (
              <button key={role.id} onClick={() => loadGap(role)}
                className="rounded-xl border border-border bg-card p-5 text-left hover:border-primary/40 hover:shadow-md transition-all group">
                <div className="flex items-center gap-3 mb-3">
                  <span className="text-3xl">{role.icon}</span>
                  <div>
                    <h3 className="font-display font-semibold text-sm group-hover:text-primary transition-colors">{role.name}</h3>
                    <span className="text-[10px] text-muted-foreground capitalize">{role.category}</span>
                  </div>
                </div>
                <p className="text-xs text-muted-foreground leading-relaxed">{role.description}</p>
                <div className="mt-3 flex items-center justify-between">
                  <span className="text-xs text-primary font-medium">{role.skills_count} required skills</span>
                  <span className="text-xs text-muted-foreground group-hover:text-primary transition-colors">Analyse gap</span>
                </div>
              </button>
            ))}
          </div>
          {filteredRoles.length === 0 && (
            <EmptyState icon={<Target className="h-8 w-8" />} title="No roles found" description="Try a different search term or category filter." />
          )}
        </div>
      </AppLayout>
    )
  }

  return (
    <AppLayout role="job_seeker">
      <div className="p-4 sm:p-6 max-w-5xl mx-auto space-y-6">
        <button onClick={() => { setSelectedRole(null); setGapData(null); setSkills([]) }}
          className="flex items-center gap-1.5 text-sm text-muted-foreground hover:text-foreground transition-colors">
          All Roles
        </button>

        <div className="flex items-center gap-4">
          <span className="text-4xl">{selectedRole.icon}</span>
          <div>
            <h1 className="font-display text-2xl font-bold">{selectedRole.name}</h1>
            <p className="text-sm text-muted-foreground mt-0.5">{selectedRole.description}</p>
          </div>
        </div>

        {gapLoading && (
          <div className="flex flex-col items-center justify-center py-16 gap-3">
            <LoadingSpinner size="lg" />
            <p className="text-sm text-muted-foreground">Analysing your skills with SBERT...</p>
          </div>
        )}

        {gapData && !gapLoading && (
          <div className="space-y-6">
            <div className="grid gap-4 sm:grid-cols-4">
              {[
                { label: 'Total Skills', value: gapData.summary.total,   color: 'text-foreground' },
                { label: 'Covered',      value: gapData.summary.covered,  color: 'text-green-600' },
                { label: 'Partial',      value: gapData.summary.partial,  color: 'text-amber-600' },
                { label: 'Missing',      value: gapData.summary.missing,  color: 'text-red-600' },
              ].map(({ label, value, color }) => (
                <div key={label} className="rounded-xl border border-border bg-card p-4 text-center">
                  <p className={cn('text-2xl font-display font-bold', color)}>{value}</p>
                  <p className="text-xs text-muted-foreground mt-1">{label}</p>
                </div>
              ))}
            </div>

            {(learningCount > 0 || learnedCount > 0) && (
              <div className="flex flex-wrap gap-4 text-sm">
                <div className="flex items-center gap-1.5 text-amber-600">
                  <Clock className="h-4 w-4" />{learningCount} currently learning
                </div>
                <div className="flex items-center gap-1.5 text-green-600">
                  <CheckCircle2 className="h-4 w-4" />{learnedCount} marked learned
                </div>
              </div>
            )}

            <div className="rounded-xl border border-border bg-card p-5">
              <div className="flex items-center justify-between mb-3">
                <h3 className="font-display font-semibold">Overall Coverage</h3>
                <span className="text-xl font-display font-bold text-primary">{gapData.summary.coverage_percent}%</span>
              </div>
              <div className="h-3 w-full rounded-full bg-muted overflow-hidden">
                <div className="h-full bg-primary rounded-full transition-all duration-700"
                  style={{ width: `${gapData.summary.coverage_percent}%` }} />
              </div>
              <div className="mt-2 flex justify-between text-xs text-muted-foreground">
                <span>Beginner</span><span>Job Ready</span>
              </div>
            </div>

            <div className="rounded-xl border border-border bg-card p-5">
              <h3 className="font-display font-semibold mb-1">Domain Coverage Radar</h3>
              <p className="text-xs text-muted-foreground mb-3">Blue = your skills · Red dashes = required level per domain</p>
              <SkillRadarChart radarData={gapData.radar_data} />
            </div>

            {/* Tabs */}
            <div className="flex gap-1 border-b border-border">
              {([
                { id: 'gaps',     label: 'Skill Gaps',    count: skills.length },
                { id: 'roadmap',  label: 'Learning Order', count: null },
                { id: 'timeline', label: 'Timeline',       count: null },
              ] as const).map(tab => (
                <button key={tab.id} onClick={() => setActiveTab(tab.id)}
                  className={cn('flex items-center gap-1.5 px-4 py-2.5 text-sm font-medium border-b-2 -mb-px transition-colors',
                    activeTab === tab.id ? 'border-primary text-primary' : 'border-transparent text-muted-foreground hover:text-foreground')}>
                  {tab.label}
                  {tab.count !== null && (
                    <span className={cn('rounded-full px-1.5 py-0.5 text-xs font-bold',
                      activeTab === tab.id ? 'bg-primary/10 text-primary' : 'bg-muted text-muted-foreground')}>
                      {tab.count}
                    </span>
                  )}
                </button>
              ))}
            </div>

            {activeTab === 'gaps' && (
              <div className="space-y-4">
                {/* Status filter  — FR-34: reset showAllSkills on filter change */}
                <div className="flex flex-wrap gap-2">
                  {[
                    { value: 'all',      label: 'All' },
                    { value: 'missing',  label: 'Missing' },
                    { value: 'partial',  label: 'Partial' },
                    { value: 'covered',  label: 'Covered' },
                    { value: 'learning', label: 'Learning' },
                    { value: 'learned',  label: 'Learned' },
                  ].map(opt => (
                    <button key={opt.value}
                      onClick={() => { setStatusFilter(opt.value); setShowAllSkills(false) }}
                      className={cn('rounded-full px-2.5 py-0.5 text-xs font-medium transition-colors',
                        statusFilter === opt.value ? 'bg-primary text-primary-foreground' : 'border border-border hover:bg-accent')}>
                      {opt.label}
                    </button>
                  ))}
                </div>

                {/* FR-34: "top 10 missing" notice */}
                {hasHiddenMissing && (
                  <p className="text-xs text-muted-foreground">
                    Showing the 10 highest-priority missing skills.
                    {' '}{hiddenMissingCount} more missing skills are hidden below.
                  </p>
                )}

                {Object.keys(skillsByPhase).length === 0 ? (
                  <div className="rounded-xl border border-border bg-card p-8 text-center text-sm text-muted-foreground">
                    No skills match this filter.
                  </div>
                ) : (
                  Object.entries(skillsByPhase).sort(([a], [b]) => Number(a) - Number(b)).map(([phase, { phaseName, skills: phaseSkills }]) => (
                    <div key={phase}>
                      <div className="flex items-center gap-2 mb-3">
                        <div className="flex h-6 w-6 items-center justify-center rounded-full bg-primary text-primary-foreground text-xs font-bold">
                          {phase}
                        </div>
                        <h4 className="font-display font-semibold text-sm">{phaseName}</h4>
                        <span className="text-xs text-muted-foreground">{phaseSkills.length} skills</span>
                      </div>
                      <div className="space-y-3">
                        {phaseSkills.map(gap => (
                          <SkillGapRow key={gap.role_skill_id} gap={gap} onStatusChange={handleStatusChange} />
                        ))}
                      </div>
                    </div>
                  ))
                )}

                {/* FR-34: Show more / Show fewer */}
                {hasHiddenMissing && (
                  <button
                    onClick={() => setShowAllSkills(true)}
                    className="w-full rounded-xl border border-dashed border-border py-3 text-sm text-muted-foreground hover:text-foreground hover:border-primary/40 transition-colors"
                  >
                    Show {hiddenMissingCount} more missing skills
                  </button>
                )}
                {showAllSkills && allMissingSkills.length > 10 && (
                  <button
                    onClick={() => setShowAllSkills(false)}
                    className="w-full rounded-xl border border-dashed border-border py-3 text-sm text-muted-foreground hover:text-foreground transition-colors"
                  >
                    Show fewer
                  </button>
                )}

                <div className="rounded-xl border border-primary/20 bg-primary/5 p-4">
                  <div className="flex items-start gap-3">
                    <BookOpen className="h-5 w-5 text-primary shrink-0 mt-0.5" />
                    <div>
                      <p className="text-sm font-semibold text-primary">How to use this</p>
                      <p className="text-xs text-muted-foreground mt-1 leading-relaxed">
                        Click any skill to expand full detail. Use the circle/clock/checkmark buttons to track progress.
                        When you mark a skill as Learned, it is automatically added to your resume.
                      </p>
                    </div>
                  </div>
                </div>
              </div>
            )}

            {activeTab === 'roadmap' && (
              <RoadmapPhasesSection phases={gapData.roadmap_phases} overview={gapData.roadmap_overview} />
            )}

            {activeTab === 'timeline' && (
              <TimelineCalculator timeline={gapData.timeline} phases={gapData.roadmap_phases} />
            )}
          </div>
        )}
      </div>
    </AppLayout>
  )
}