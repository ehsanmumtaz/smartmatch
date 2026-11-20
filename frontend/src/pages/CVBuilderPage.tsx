import { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import {
  ChevronRight, ChevronLeft, Plus, Trash2,
  Check, Download, FileText, Sparkles,
} from 'lucide-react'
import { AppLayout } from '@/components/common/AppLayout'
import { SkillTag } from '@/components/common/SkillTag'
import { LoadingSpinner } from '@/components/common/LoadingSpinner'
import { useAuth } from '@/contexts/AuthContext'
import cvService from '@/services/cvService'
import type { CVProfileData, EducationEntry, ExperienceEntry, ProjectEntry } from '@/services/cvService'
import { toast } from 'sonner'
import { cn } from '@/lib/utils'

// ─────────────────────────────────────────
// Step definitions
// ─────────────────────────────────────────

const STEPS = [
  { id: 1, title: 'Personal Info',   icon: '👤' },
  { id: 2, title: 'Education',       icon: '🎓' },
  { id: 3, title: 'Experience',      icon: '💼' },
  { id: 4, title: 'Skills',          icon: '🛠️' },
  { id: 5, title: 'Projects',        icon: '🚀' },
  { id: 6, title: 'Choose Template', icon: '🎨' },
]

const BLANK_EDUCATION: EducationEntry = {
  degree: '', institution: '', city: '', year_start: '', year_end: '', cgpa: '',
}

const BLANK_EXPERIENCE: ExperienceEntry = {
  title: '', company: '', city: '', start_date: '', end_date: '',
  is_current: false, bullets: [''],
}

const BLANK_PROJECT: ProjectEntry = {
  name: '', tech_stack: '', description: '', github_url: '',
}

const TEMPLATE_COLORS: Record<string, string> = {
  classic: '#1E3A5F',
  modern:  '#7C3AED',
  minimal: '#374151',
}

// ─────────────────────────────────────────
// Helper: step indicator class
// ─────────────────────────────────────────

function getStepBtnClass(current: number, target: number): string {
  if (current === target) return 'bg-primary text-white'
  if (current > target)   return 'bg-green-500 text-white'
  return 'bg-muted text-muted-foreground'
}

// ─────────────────────────────────────────
// Generic Field component
// ─────────────────────────────────────────

function Field({
  label, value, onChange, placeholder, type = 'text', required,
}: {
  label:        string
  value:        string
  onChange:     (v: string) => void
  placeholder?: string
  type?:        string
  required?:    boolean
}) {
  return (
    <div className="space-y-1.5">
      <label className="text-sm font-medium">
        {label}
        {required && <span className="text-destructive ml-0.5">*</span>}
      </label>
      <input
        type={type}
        value={value}
        onChange={e => onChange(e.target.value)}
        placeholder={placeholder}
        className="w-full rounded-lg border border-input bg-background px-3.5 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-ring"
      />
    </div>
  )
}

// ─────────────────────────────────────────
// STEP 1 — Personal Info
// ─────────────────────────────────────────

function StepPersonal({ data, onChange }: { data: CVProfileData; onChange: (d: Partial<CVProfileData>) => void }) {
  return (
    <div className="space-y-4">
      <div className="grid sm:grid-cols-2 gap-4">
        <Field label="Full Name" value={data.full_name} onChange={v => onChange({ full_name: v })} placeholder="Muhammad Ehsan Mumtaz" required />
        <Field label="Email" value={data.email} onChange={v => onChange({ email: v })} placeholder="you@example.com" type="email" required />
      </div>
      <div className="grid sm:grid-cols-2 gap-4">
        <Field label="Phone" value={data.phone} onChange={v => onChange({ phone: v })} placeholder="+92-300-1234567" />
        <Field label="Location" value={data.location} onChange={v => onChange({ location: v })} placeholder="Rawalpindi, Pakistan" />
      </div>
      <div className="grid sm:grid-cols-2 gap-4">
        <Field label="LinkedIn URL" value={data.linkedin_url} onChange={v => onChange({ linkedin_url: v })} placeholder="linkedin.com/in/your-name" />
        <Field label="GitHub URL" value={data.github_url} onChange={v => onChange({ github_url: v })} placeholder="github.com/your-username" />
      </div>
      <div className="space-y-1.5">
        <label className="text-sm font-medium">Professional Summary</label>
        <textarea
          rows={4}
          value={data.summary}
          onChange={e => onChange({ summary: e.target.value })}
          placeholder="Brief overview of your skills, experience and career goals..."
          className="w-full resize-none rounded-lg border border-input bg-background px-3.5 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-ring"
        />
      </div>
    </div>
  )
}

// ─────────────────────────────────────────
// STEP 2 — Education
// ─────────────────────────────────────────

function StepEducation({ data, onChange }: { data: CVProfileData; onChange: (d: Partial<CVProfileData>) => void }) {
  const items = data.education

  const update = (index: number, field: keyof EducationEntry, value: string) => {
    const updated = items.map((item, i) => i === index ? { ...item, [field]: value } : item)
    onChange({ education: updated })
  }

  const add    = () => onChange({ education: [...items, { ...BLANK_EDUCATION }] })
  const remove = (i: number) => onChange({ education: items.filter((_, idx) => idx !== i) })

  return (
    <div className="space-y-5">
      {items.map((edu, i) => (
        <div key={i} className="rounded-xl border border-border bg-muted/20 p-4 space-y-3">
          <div className="flex items-center justify-between">
            <span className="text-sm font-semibold">Education {i + 1}</span>
            {items.length > 1 && (
              <button onClick={() => remove(i)} className="text-destructive hover:opacity-70 transition-opacity">
                <Trash2 className="h-4 w-4" />
              </button>
            )}
          </div>
          <div className="grid sm:grid-cols-2 gap-3">
            <Field label="Degree" value={edu.degree} onChange={v => update(i, 'degree', v)} placeholder="BS Computer Science" required />
            <Field label="Institution" value={edu.institution} onChange={v => update(i, 'institution', v)} placeholder="COMSATS University Islamabad" required />
          </div>
          <div className="grid sm:grid-cols-3 gap-3">
            <Field label="Start Year" value={edu.year_start} onChange={v => update(i, 'year_start', v)} placeholder="2023" />
            <Field label="End Year"   value={edu.year_end}   onChange={v => update(i, 'year_end',   v)} placeholder="2027" />
            <Field label="CGPA"       value={edu.cgpa}       onChange={v => update(i, 'cgpa',       v)} placeholder="3.5" />
          </div>
          <Field label="City" value={edu.city} onChange={v => update(i, 'city', v)} placeholder="Wah Cantt" />
        </div>
      ))}
      <button
        onClick={add}
        className="flex items-center gap-2 rounded-lg border border-dashed border-primary/40 px-4 py-2.5 text-sm text-primary hover:bg-primary/5 transition-colors w-full justify-center"
      >
        <Plus className="h-4 w-4" />
        Add Education
      </button>
    </div>
  )
}

// ─────────────────────────────────────────
// STEP 3 — Experience
// ─────────────────────────────────────────

function StepExperience({ data, onChange }: { data: CVProfileData; onChange: (d: Partial<CVProfileData>) => void }) {
  const items = data.experience

  const update = (index: number, field: keyof ExperienceEntry, value: string | boolean | string[]) => {
    const updated = items.map((item, i) => i === index ? { ...item, [field]: value } : item)
    onChange({ experience: updated })
  }

  const updateBullet = (expIdx: number, bulletIdx: number, value: string) => {
    const bullets = items[expIdx].bullets.map((b, bi) => bi === bulletIdx ? value : b)
    update(expIdx, 'bullets', bullets)
  }

  const addBullet    = (expIdx: number) => update(expIdx, 'bullets', [...items[expIdx].bullets, ''])
  const removeBullet = (expIdx: number, bulletIdx: number) => {
    const bullets = items[expIdx].bullets.filter((_, bi) => bi !== bulletIdx)
    update(expIdx, 'bullets', bullets.length ? bullets : [''])
  }

  const add    = () => onChange({ experience: [...items, { ...BLANK_EXPERIENCE, bullets: [''] }] })
  const remove = (i: number) => onChange({ experience: items.filter((_, idx) => idx !== i) })

  return (
    <div className="space-y-5">
      {items.length === 0 && (
        <p className="text-sm text-muted-foreground text-center py-4">
          No experience added yet. Click below to add work experience or internships.
        </p>
      )}
      {items.map((exp, i) => (
        <div key={i} className="rounded-xl border border-border bg-muted/20 p-4 space-y-3">
          <div className="flex items-center justify-between">
            <span className="text-sm font-semibold">Experience {i + 1}</span>
            <button onClick={() => remove(i)} className="text-destructive hover:opacity-70 transition-opacity">
              <Trash2 className="h-4 w-4" />
            </button>
          </div>
          <div className="grid sm:grid-cols-2 gap-3">
            <Field label="Job Title" value={exp.title}   onChange={v => update(i, 'title',   v)} placeholder="Python Developer Intern" required />
            <Field label="Company"   value={exp.company} onChange={v => update(i, 'company', v)} placeholder="TechSolutions Pvt Ltd"   required />
          </div>
          <div className="grid sm:grid-cols-3 gap-3">
            <Field label="Start Date" value={exp.start_date} onChange={v => update(i, 'start_date', v)} placeholder="Jun 2024" />
            <Field label="End Date"   value={exp.end_date}   onChange={v => update(i, 'end_date',   v)} placeholder="Aug 2024" />
            <Field label="City"       value={exp.city}       onChange={v => update(i, 'city',       v)} placeholder="Lahore" />
          </div>
          <div className="flex items-center gap-2">
            <input
              type="checkbox"
              id={`current-${i}`}
              checked={exp.is_current}
              onChange={e => update(i, 'is_current', e.target.checked)}
              className="rounded"
            />
            <label htmlFor={`current-${i}`} className="text-sm">Currently working here</label>
          </div>
          <div className="space-y-2">
            <label className="text-sm font-medium">Key Responsibilities / Achievements</label>
            {exp.bullets.map((bullet, bi) => (
              <div key={bi} className="flex gap-2">
                <span className="text-muted-foreground mt-2.5 text-sm">•</span>
                <input
                  type="text"
                  value={bullet}
                  onChange={e => updateBullet(i, bi, e.target.value)}
                  placeholder="Developed REST APIs using Django REST Framework..."
                  className="flex-1 rounded-lg border border-input bg-background px-3.5 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-ring"
                />
                {exp.bullets.length > 1 && (
                  <button onClick={() => removeBullet(i, bi)} className="text-muted-foreground hover:text-destructive mt-1">
                    <Trash2 className="h-4 w-4" />
                  </button>
                )}
              </div>
            ))}
            <button
              onClick={() => addBullet(i)}
              className="text-xs text-primary hover:underline flex items-center gap-1 mt-1"
            >
              <Plus className="h-3 w-3" />
              Add bullet point
            </button>
          </div>
        </div>
      ))}
      <button
        onClick={add}
        className="flex items-center gap-2 rounded-lg border border-dashed border-primary/40 px-4 py-2.5 text-sm text-primary hover:bg-primary/5 transition-colors w-full justify-center"
      >
        <Plus className="h-4 w-4" />
        Add Experience
      </button>
    </div>
  )
}

// ─────────────────────────────────────────
// STEP 4 — Skills
// ─────────────────────────────────────────

const SKILL_SUGGESTIONS = [
  'Python', 'Django', 'Flask', 'FastAPI', 'JavaScript', 'TypeScript', 'React',
  'Vue.js', 'Node.js', 'Java', 'Spring Boot', 'C++', 'MySQL', 'PostgreSQL',
  'MongoDB', 'Redis', 'Docker', 'Kubernetes', 'AWS', 'Git', 'GitHub',
  'Machine Learning', 'TensorFlow', 'PyTorch', 'Scikit-learn', 'Pandas',
  'NumPy', 'REST APIs', 'GraphQL', 'Linux', 'Agile', 'Scrum', 'Figma',
  'HTML', 'CSS', 'Tailwind CSS', 'Bootstrap', 'React Native', 'Flutter',
]

function StepSkills({ data, onChange }: { data: CVProfileData; onChange: (d: Partial<CVProfileData>) => void }) {
  const [input,       setInput]       = useState('')
  const [suggestions, setSuggestions] = useState<string[]>([])
  const skills = data.skills

  const handleInput = (v: string) => {
    setInput(v)
    if (v.trim().length >= 1) {
      setSuggestions(
        SKILL_SUGGESTIONS
          .filter(s => s.toLowerCase().includes(v.toLowerCase()) && !skills.includes(s))
          .slice(0, 6),
      )
    } else {
      setSuggestions([])
    }
  }

  const addSkill = (skill: string) => {
    const trimmed = skill.trim()
    if (trimmed && !skills.includes(trimmed)) {
      onChange({ skills: [...skills, trimmed] })
    }
    setInput('')
    setSuggestions([])
  }

  const removeSkill = (skill: string) => onChange({ skills: skills.filter(s => s !== skill) })

  const handleKey = (e: React.KeyboardEvent) => {
    if ((e.key === 'Enter' || e.key === ',') && input.trim()) {
      e.preventDefault()
      addSkill(input)
    }
  }

  const quickSuggestions = SKILL_SUGGESTIONS.filter(s => !skills.includes(s)).slice(0, 12)

  return (
    <div className="space-y-4">
      {skills.length > 0 && (
        <div className="flex flex-wrap gap-2">
          {skills.map(s => (
            <SkillTag key={s} label={s} onRemove={() => removeSkill(s)} />
          ))}
        </div>
      )}

      <div className="relative">
        <div className="flex gap-2">
          <input
            type="text"
            value={input}
            onChange={e => handleInput(e.target.value)}
            onKeyDown={handleKey}
            placeholder="Type a skill and press Enter or comma..."
            className="flex-1 rounded-lg border border-input bg-background px-3.5 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-ring"
          />
          {input.trim() && (
            <button
              type="button"
              onClick={() => addSkill(input)}
              className="flex items-center gap-1 rounded-lg bg-primary px-3 py-2 text-sm font-medium text-white"
            >
              <Plus className="h-4 w-4" />
              Add
            </button>
          )}
        </div>
        {suggestions.length > 0 && (
          <div className="absolute top-full left-0 right-0 z-10 mt-1 rounded-lg border border-border bg-card shadow-lg">
            {suggestions.map(s => (
              <button
                key={s}
                type="button"
                onClick={() => addSkill(s)}
                className="flex w-full items-center px-3.5 py-2 text-sm hover:bg-accent transition-colors text-left"
              >
                {s}
              </button>
            ))}
          </div>
        )}
      </div>

      <div>
        <p className="text-xs text-muted-foreground mb-2">Quick add:</p>
        <div className="flex flex-wrap gap-1.5">
          {quickSuggestions.map(s => (
            <button
              key={s}
              onClick={() => addSkill(s)}
              className="rounded-full border border-border px-2.5 py-0.5 text-xs hover:bg-accent hover:border-primary/30 transition-colors"
            >
              + {s}
            </button>
          ))}
        </div>
      </div>

      <p className="text-xs text-muted-foreground">
        {skills.length} skills added. These are extracted by AI for job matching.
      </p>
    </div>
  )
}

// ─────────────────────────────────────────
// STEP 5 — Projects
// ─────────────────────────────────────────

function StepProjects({ data, onChange }: { data: CVProfileData; onChange: (d: Partial<CVProfileData>) => void }) {
  const items = data.projects

  const update = (index: number, field: keyof ProjectEntry, value: string) => {
    const updated = items.map((item, i) => i === index ? { ...item, [field]: value } : item)
    onChange({ projects: updated })
  }

  const add    = () => onChange({ projects: [...items, { ...BLANK_PROJECT }] })
  const remove = (i: number) => onChange({ projects: items.filter((_, idx) => idx !== i) })

  return (
    <div className="space-y-5">
      {items.length === 0 && (
        <p className="text-sm text-muted-foreground text-center py-4">
          No projects added yet. Add your final year project, personal projects or GitHub work.
        </p>
      )}
      {items.map((proj, i) => (
        <div key={i} className="rounded-xl border border-border bg-muted/20 p-4 space-y-3">
          <div className="flex items-center justify-between">
            <span className="text-sm font-semibold">Project {i + 1}</span>
            <button onClick={() => remove(i)} className="text-destructive hover:opacity-70 transition-opacity">
              <Trash2 className="h-4 w-4" />
            </button>
          </div>
          <div className="grid sm:grid-cols-2 gap-3">
            <Field label="Project Name" value={proj.name}       onChange={v => update(i, 'name',       v)} placeholder="SmartMatch AI Job Portal" required />
            <Field label="Tech Stack"   value={proj.tech_stack} onChange={v => update(i, 'tech_stack', v)} placeholder="Python, Django, React, SBERT" />
          </div>
          <div className="space-y-1.5">
            <label className="text-sm font-medium">Description</label>
            <textarea
              rows={3}
              value={proj.description}
              onChange={e => update(i, 'description', e.target.value)}
              placeholder="Brief description of the project, your role, and impact..."
              className="w-full resize-none rounded-lg border border-input bg-background px-3.5 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-ring"
            />
          </div>
          <Field label="GitHub URL" value={proj.github_url} onChange={v => update(i, 'github_url', v)} placeholder="github.com/username/project" />
        </div>
      ))}
      <button
        onClick={add}
        className="flex items-center gap-2 rounded-lg border border-dashed border-primary/40 px-4 py-2.5 text-sm text-primary hover:bg-primary/5 transition-colors w-full justify-center"
      >
        <Plus className="h-4 w-4" />
        Add Project
      </button>
    </div>
  )
}

// ─────────────────────────────────────────
// STEP 6 — Template Selection
// ─────────────────────────────────────────

const TEMPLATES = [
  {
    id:          'classic',
    name:        'Classic',
    description: 'Traditional format with a dark navy header. Perfect for corporate and government roles.',
  },
  {
    id:          'modern',
    name:        'Modern',
    description: 'Contemporary design with purple accents. Great for tech startups and creative roles.',
  },
  {
    id:          'minimal',
    name:        'Minimal',
    description: 'Clean, light design maximising readability. Works for any industry.',
  },
]

function StepTemplate({ selected, onSelect }: { selected: string; onSelect: (t: string) => void }) {
  return (
    <div className="space-y-4">
      <p className="text-sm text-muted-foreground">
        Choose a template for your CV. The content is the same across all templates.
      </p>
      <div className="grid gap-4 sm:grid-cols-3">
        {TEMPLATES.map(t => {
          const isSelected = selected === t.id
          const borderClass = isSelected ? 'border-primary shadow-md' : 'border-border hover:border-primary/40'
          return (
            <button
              key={t.id}
              onClick={() => onSelect(t.id)}
              className={cn('rounded-xl border-2 p-4 text-left transition-all', borderClass)}
            >
              <div
                className="h-8 rounded-lg mb-3"
                style={{ backgroundColor: TEMPLATE_COLORS[t.id] }}
              />
              <div className="flex items-center justify-between mb-1">
                <span className="font-semibold text-sm">{t.name}</span>
                {isSelected && (
                  <div className="flex h-5 w-5 items-center justify-center rounded-full bg-primary">
                    <Check className="h-3 w-3 text-white" />
                  </div>
                )}
              </div>
              <p className="text-xs text-muted-foreground leading-relaxed">
                {t.description}
              </p>
            </button>
          )
        })}
      </div>
    </div>
  )
}

// ─────────────────────────────────────────
// Blank initial data
// ─────────────────────────────────────────

const BLANK_DATA: CVProfileData = {
  full_name:      '',
  email:          '',
  phone:          '',
  location:       '',
  linkedin_url:   '',
  github_url:     '',
  summary:        '',
  education:      [{ ...BLANK_EDUCATION }],
  experience:     [],
  skills:         [],
  projects:       [],
  certifications: [],
}

// ─────────────────────────────────────────
// MAIN PAGE
// ─────────────────────────────────────────

export default function CVBuilderPage() {
  const { user }  = useAuth()
  const navigate  = useNavigate()

  const [step,       setStep]       = useState(1)
  const [cvData,     setCvData]     = useState<CVProfileData>(BLANK_DATA)
  const [template,   setTemplate]   = useState('classic')
  const [generating, setGenerating] = useState(false)
  const [done,       setDone]       = useState<null | { url: string; skills: number }>(null)
  const [loading,    setLoading]    = useState(true)

  useEffect(() => {
    cvService.getProfile()
      .then(data => {
        const hasData = data.full_name || data.email
        if (hasData) {
          setCvData({
            full_name:      data.full_name      || '',
            email:          data.email          || user?.email || '',
            phone:          data.phone          || '',
            location:       data.location       || '',
            linkedin_url:   data.linkedin_url   || '',
            github_url:     data.github_url     || '',
            summary:        data.summary        || '',
            education:      data.education?.length      ? data.education      : [{ ...BLANK_EDUCATION }],
            experience:     data.experience?.length     ? data.experience     : [],
            skills:         data.skills?.length         ? data.skills         : [],
            projects:       data.projects?.length       ? data.projects       : [],
            certifications: data.certifications?.length ? data.certifications : [],
          })
        } else {
          setCvData(prev => ({
            ...prev,
            email:     user?.email     || '',
            full_name: user?.full_name || '',
          }))
        }
      })
      .catch(() => {
        setCvData(prev => ({
          ...prev,
          email:     user?.email     || '',
          full_name: user?.full_name || '',
        }))
      })
      .finally(() => setLoading(false))
  }, [user])

  const updateData = (partial: Partial<CVProfileData>) => {
    setCvData(prev => ({ ...prev, ...partial }))
  }

  const handleGenerate = async () => {
    setGenerating(true)
    try {
      const result = await cvService.generateCV(cvData, template)
      setDone({ url: result.download_url, skills: result.skills_extracted })
      toast.success(`CV generated! ${result.skills_extracted} skills extracted for AI matching.`)
    } catch (err: unknown) {
      const error = err as { response?: { data?: { error?: string } } }
      toast.error(error?.response?.data?.error || 'CV generation failed.')
    } finally {
      setGenerating(false)
    }
  }

  const progressPct = ((step - 1) / (STEPS.length - 1)) * 100
  const canGenerate = !generating && !!cvData.full_name && !!cvData.email

  // ── Success screen ───────────────────────
  if (done) {
    const MEDIA_BASE = import.meta.env.VITE_MEDIA_URL || 'http://127.0.0.1:8000'
    const downloadHref = `${MEDIA_BASE}${done.url}`
    return (
      <AppLayout role="job_seeker">
        <div className="flex h-full items-center justify-center p-6">
          <div className="w-full max-w-md text-center animate-fade-in">
            <div className="mx-auto mb-4 flex h-20 w-20 items-center justify-center rounded-full bg-green-100 dark:bg-green-950/40 text-green-600 dark:text-green-400">
              <Check className="h-10 w-10" />
            </div>
            <h1 className="font-display text-2xl font-bold">CV Generated!</h1>
            <p className="mt-2 text-sm text-muted-foreground">
              Your CV has been created with the{' '}
              <span className="font-semibold capitalize">{template}</span> template.
            </p>
            {done.skills > 0 && (
              <div className="mt-4 rounded-xl border border-primary/20 bg-primary/5 p-4">
                <div className="flex items-center gap-2 text-primary text-sm font-semibold justify-center">
                  <Sparkles className="h-4 w-4" />
                  AI Pipeline Complete
                </div>
                <p className="text-xs text-muted-foreground mt-1">
                  {done.skills} skills extracted and submitted to the matching engine.
                  Check your dashboard for updated job matches!
                </p>
              </div>
            )}
            <div className="mt-6 flex flex-col gap-3">
              <a
                href={downloadHref}
                target="_blank"
                rel="noopener noreferrer"
                className="flex items-center justify-center gap-2 rounded-xl bg-primary px-6 py-3 text-sm font-semibold text-white hover:bg-primary/90 transition-colors"
              >
                <Download className="h-4 w-4" />
                Download PDF
              </a>
              <button
                onClick={() => navigate('/dashboard/seeker')}
                className="flex items-center justify-center gap-2 rounded-xl border border-border px-6 py-3 text-sm font-medium hover:bg-accent transition-colors"
              >
                View Match Results
              </button>
              <button
                onClick={() => { setDone(null); setStep(1) }}
                className="text-sm text-muted-foreground hover:text-foreground transition-colors"
              >
                Build Another CV
              </button>
            </div>
          </div>
        </div>
      </AppLayout>
    )
  }

  // ── Loading ──────────────────────────────
  if (loading) {
    return (
      <AppLayout role="job_seeker">
        <div className="flex h-full items-center justify-center">
          <LoadingSpinner size="lg" />
        </div>
      </AppLayout>
    )
  }

  // ── Main wizard ──────────────────────────
  return (
    <AppLayout role="job_seeker">
      <div className="p-4 sm:p-6 max-w-3xl mx-auto space-y-6">

        {/* Header */}
        <div>
          <div className="flex items-center gap-2 mb-1">
            <FileText className="h-5 w-5 text-primary" />
            <h1 className="font-display text-2xl font-bold">CV Builder</h1>
          </div>
          <p className="text-sm text-muted-foreground">
            Build a professional PDF resume. After generation it is automatically
            submitted to our AI matching pipeline.
          </p>
        </div>

        {/* Progress bar */}
        <div className="space-y-2">
          <div className="flex items-center justify-between text-xs text-muted-foreground">
            <span>Step {step} of {STEPS.length}</span>
            <span>{STEPS[step - 1].title}</span>
          </div>
          <div className="h-2 w-full rounded-full bg-muted overflow-hidden">
            <div
              className="h-full bg-primary rounded-full transition-all duration-500"
              style={{ width: `${progressPct}%` }}
            />
          </div>
        </div>

        {/* Step indicators */}
        <div className="flex items-center justify-between overflow-x-auto gap-1 pb-1">
          {STEPS.map(s => {
            const isDone      = step > s.id
            const btnClass    = getStepBtnClass(step, s.id)
            const stepContent = isDone ? <Check className="h-4 w-4" /> : <span>{s.icon}</span>

            return (
              <button
                key={s.id}
                onClick={() => setStep(s.id)}
                className="flex flex-col items-center gap-1 min-w-0 flex-1"
              >
                <div className={cn(
                  'flex h-9 w-9 items-center justify-center rounded-full text-sm transition-colors',
                  btnClass,
                )}>
                  {stepContent}
                </div>
                <span className="text-[10px] text-muted-foreground hidden sm:block truncate max-w-[60px]">
                  {s.title}
                </span>
              </button>
            )
          })}
        </div>

        {/* Step content card */}
        <div className="rounded-2xl border border-border bg-card p-6 animate-fade-in">
          <h2 className="font-display text-lg font-bold mb-5">
            {STEPS[step - 1].icon} {STEPS[step - 1].title}
          </h2>

          {step === 1 && <StepPersonal   data={cvData} onChange={updateData} />}
          {step === 2 && <StepEducation  data={cvData} onChange={updateData} />}
          {step === 3 && <StepExperience data={cvData} onChange={updateData} />}
          {step === 4 && <StepSkills     data={cvData} onChange={updateData} />}
          {step === 5 && <StepProjects   data={cvData} onChange={updateData} />}
          {step === 6 && <StepTemplate   selected={template} onSelect={setTemplate} />}
        </div>

        {/* Navigation */}
        <div className="flex items-center justify-between gap-3">
          <button
            onClick={() => setStep(s => Math.max(1, s - 1))}
            disabled={step === 1}
            className="flex items-center gap-2 rounded-lg border border-border px-4 py-2.5 text-sm font-medium hover:bg-accent transition-colors disabled:opacity-40 disabled:cursor-not-allowed"
          >
            <ChevronLeft className="h-4 w-4" />
            Previous
          </button>

          {step < STEPS.length ? (
            <button
              onClick={() => setStep(s => Math.min(STEPS.length, s + 1))}
              className="flex items-center gap-2 rounded-lg bg-primary px-4 py-2.5 text-sm font-semibold text-primary-foreground hover:bg-primary/90 transition-colors"
            >
              Next
              <ChevronRight className="h-4 w-4" />
            </button>
          ) : (
            <button
              onClick={handleGenerate}
              disabled={!canGenerate}
              className="flex items-center gap-2 rounded-lg bg-green-600 px-6 py-2.5 text-sm font-semibold text-white hover:bg-green-700 transition-colors disabled:opacity-60 disabled:cursor-not-allowed"
            >
              {generating ? <LoadingSpinner size="sm" /> : <Download className="h-4 w-4" />}
              {generating ? 'Generating PDF...' : 'Generate CV'}
            </button>
          )}
        </div>

      </div>
    </AppLayout>
  )
}