import { useEffect, useState } from 'react'
import { X, Plus } from 'lucide-react'
import { useForm } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { z } from 'zod'
import { cn } from '@/lib/utils'
import { LoadingSpinner } from '@/components/common/LoadingSpinner'
import { SkillTag } from '@/components/common/SkillTag'

const SKILL_SUGGESTIONS = [
  'Python', 'Django', 'Flask', 'FastAPI', 'JavaScript', 'TypeScript',
  'React', 'Vue.js', 'Angular', 'Next.js', 'Node.js', 'Express.js',
  'Java', 'Spring Boot', 'C++', 'C#', '.NET', 'PHP', 'Laravel',
  'MySQL', 'PostgreSQL', 'MongoDB', 'Redis', 'SQLite',
  'AWS', 'Azure', 'Google Cloud', 'Docker', 'Kubernetes',
  'Git', 'GitHub', 'GitLab', 'CI/CD', 'Jenkins',
  'Machine Learning', 'Deep Learning', 'TensorFlow', 'PyTorch',
  'Data Science', 'Pandas', 'NumPy', 'Scikit-learn',
  'REST APIs', 'GraphQL', 'Microservices', 'Linux',
  'React Native', 'Flutter', 'Android', 'iOS',
  'Agile', 'Scrum', 'Jira', 'Figma', 'HTML', 'CSS', 'Tailwind CSS',
  'NLP', 'Computer Vision', 'OpenCV', 'BERT', 'DevOps',
]

const schema = z.object({
  title:            z.string().min(5, 'Title must be at least 5 characters'),
  company:          z.string().optional(),
  location:         z.string().min(2, 'Location is required'),
  job_type:         z.enum(['full_time', 'part_time', 'contract', 'internship', 'remote', 'hybrid']),
  experience_level: z.enum(['entry', 'mid', 'senior', 'lead']),
  salary_range:     z.string().optional(),
  description:      z.string().min(100, 'Description must be at least 100 characters'),
})

type FormData = z.infer<typeof schema>

export interface JobFormValues extends FormData {
  required_skills: string[]
}

interface Props {
  open:          boolean
  onClose:       () => void
  onSubmit:      (data: JobFormValues) => Promise<void>
  initial?:      Partial<JobFormValues>
  isEditing?:    boolean
}

export function JobPostingForm({ open, onClose, onSubmit, initial, isEditing }: Props) {
  const [skills,        setSkills]        = useState<string[]>(initial?.required_skills || [])
  const [skillInput,    setSkillInput]    = useState('')
  const [suggestions,   setSuggestions]   = useState<string[]>([])
  const [submitting,    setSubmitting]    = useState(false)
  const [charCount,     setCharCount]     = useState(0)

  const {
    register,
    handleSubmit,
    reset,
    watch,
    formState: { errors },
  } = useForm<FormData>({
    resolver: zodResolver(schema),
    defaultValues: {
      title:            initial?.title            || '',
      company:          initial?.company          || '',
      location:         initial?.location         || '',
      job_type:         initial?.job_type         || 'full_time',
      experience_level: initial?.experience_level || 'entry',
      salary_range:     initial?.salary_range     || '',
      description:      initial?.description      || '',
    },
  })

  const descValue = watch('description')
  useEffect(() => setCharCount(descValue?.length || 0), [descValue])

  // Reset when initial changes (editing different job)
  useEffect(() => {
    if (initial) {
      reset({
        title:            initial.title            || '',
        company:          initial.company          || '',
        location:         initial.location         || '',
        job_type:         initial.job_type         || 'full_time',
        experience_level: initial.experience_level || 'entry',
        salary_range:     initial.salary_range     || '',
        description:      initial.description      || '',
      })
      setSkills(initial.required_skills || [])
    }
  }, [initial, reset])

  const handleSkillInput = (value: string) => {
    setSkillInput(value)
    if (value.length >= 1) {
      const filtered = SKILL_SUGGESTIONS.filter(
        s =>
          s.toLowerCase().includes(value.toLowerCase()) &&
          !skills.includes(s),
      ).slice(0, 6)
      setSuggestions(filtered)
    } else {
      setSuggestions([])
    }
  }

  const addSkill = (skill: string) => {
    const trimmed = skill.trim()
    if (trimmed && !skills.includes(trimmed)) {
      setSkills(prev => [...prev, trimmed])
    }
    setSkillInput('')
    setSuggestions([])
  }

  const removeSkill = (skill: string) => {
    setSkills(prev => prev.filter(s => s !== skill))
  }

  const handleKeyDown = (e: React.KeyboardEvent<HTMLInputElement>) => {
    if ((e.key === 'Enter' || e.key === ',') && skillInput.trim()) {
      e.preventDefault()
      addSkill(skillInput)
    }
  }

  const onFormSubmit = async (data: FormData) => {
    setSubmitting(true)
    try {
      await onSubmit({ ...data, required_skills: skills })
      onClose()
      reset()
      setSkills([])
    } finally {
      setSubmitting(false)
    }
  }

  if (!open) return null

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4">
      {/* Backdrop */}
      <div
        className="absolute inset-0 bg-black/60 backdrop-blur-sm"
        onClick={onClose}
      />

      {/* Dialog */}
      <div className="relative w-full max-w-2xl max-h-[90vh] overflow-y-auto rounded-2xl border border-border bg-card shadow-2xl animate-slide-up">
        {/* Header */}
        <div className="sticky top-0 z-10 flex items-center justify-between border-b border-border bg-card px-6 py-4">
          <h2 className="font-display text-xl font-bold">
            {isEditing ? 'Edit Job Listing' : 'Post a New Job'}
          </h2>
          <button
            onClick={onClose}
            className="flex h-8 w-8 items-center justify-center rounded-lg hover:bg-accent text-muted-foreground hover:text-foreground transition-colors"
          >
            <X className="h-4 w-4" />
          </button>
        </div>

        <form onSubmit={handleSubmit(onFormSubmit)} className="p-6 space-y-5">

          {/* Title */}
          <div className="space-y-1.5">
            <label className="text-sm font-medium">
              Job Title <span className="text-destructive">*</span>
            </label>
            <input
              type="text"
              placeholder="e.g. Senior Python Django Developer"
              className="w-full rounded-lg border border-input bg-background px-3.5 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-ring"
              {...register('title')}
            />
            {errors.title && <p className="text-xs text-destructive">{errors.title.message}</p>}
          </div>

          {/* Company + Location */}
          <div className="grid grid-cols-2 gap-4">
            <div className="space-y-1.5">
              <label className="text-sm font-medium">Company Name</label>
              <input
                type="text"
                placeholder="e.g. Systems Limited"
                className="w-full rounded-lg border border-input bg-background px-3.5 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-ring"
                {...register('company')}
              />
            </div>
            <div className="space-y-1.5">
              <label className="text-sm font-medium">
                Location <span className="text-destructive">*</span>
              </label>
              <input
                type="text"
                placeholder="e.g. Lahore, Pakistan"
                className="w-full rounded-lg border border-input bg-background px-3.5 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-ring"
                {...register('location')}
              />
              {errors.location && <p className="text-xs text-destructive">{errors.location.message}</p>}
            </div>
          </div>

          {/* Job Type + Level */}
          <div className="grid grid-cols-2 gap-4">
            <div className="space-y-1.5">
              <label className="text-sm font-medium">Job Type</label>
              <select
                className="w-full rounded-lg border border-input bg-background px-3.5 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-ring"
                {...register('job_type')}
              >
                <option value="full_time">Full-Time</option>
                <option value="part_time">Part-Time</option>
                <option value="contract">Contract</option>
                <option value="internship">Internship</option>
                <option value="remote">Remote</option>
                <option value="hybrid">Hybrid</option>
              </select>
            </div>
            <div className="space-y-1.5">
              <label className="text-sm font-medium">Experience Level</label>
              <select
                className="w-full rounded-lg border border-input bg-background px-3.5 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-ring"
                {...register('experience_level')}
              >
                <option value="entry">Entry-Level</option>
                <option value="mid">Mid-Level</option>
                <option value="senior">Senior</option>
                <option value="lead">Lead / Principal</option>
              </select>
            </div>
          </div>

          {/* Salary */}
          <div className="space-y-1.5">
            <label className="text-sm font-medium">
              Salary Range <span className="text-xs text-muted-foreground">(optional)</span>
            </label>
            <input
              type="text"
              placeholder="e.g. 80,000 - 120,000 PKR or leave blank for Competitive"
              className="w-full rounded-lg border border-input bg-background px-3.5 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-ring"
              {...register('salary_range')}
            />
          </div>

          {/* Description */}
          <div className="space-y-1.5">
            <div className="flex items-center justify-between">
              <label className="text-sm font-medium">
                Job Description <span className="text-destructive">*</span>
              </label>
              <span className={cn(
                'text-xs',
                charCount < 100 ? 'text-destructive' : 'text-muted-foreground',
              )}>
                {charCount}/100 min
              </span>
            </div>
            <textarea
              rows={6}
              placeholder="Describe the role, responsibilities, requirements, and what makes this opportunity great..."
              className="w-full resize-none rounded-lg border border-input bg-background px-3.5 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-ring"
              {...register('description')}
            />
            {errors.description && <p className="text-xs text-destructive">{errors.description.message}</p>}
          </div>

          {/* Skills */}
          <div className="space-y-1.5">
            <label className="text-sm font-medium">Required Skills</label>

            {/* Selected skills */}
            {skills.length > 0 && (
              <div className="flex flex-wrap gap-1.5 mb-2">
                {skills.map(skill => (
                  <SkillTag
                    key={skill}
                    label={skill}
                    onRemove={() => removeSkill(skill)}
                  />
                ))}
              </div>
            )}

            {/* Skill input */}
            <div className="relative">
              <input
                type="text"
                value={skillInput}
                onChange={e => handleSkillInput(e.target.value)}
                onKeyDown={handleKeyDown}
                placeholder="Type a skill and press Enter or comma..."
                className="w-full rounded-lg border border-input bg-background px-3.5 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-ring pr-24"
              />
              {skillInput.trim() && (
                <button
                  type="button"
                  onClick={() => addSkill(skillInput)}
                  className="absolute right-2 top-1/2 -translate-y-1/2 flex items-center gap-1 rounded-md bg-primary px-2.5 py-1 text-xs font-medium text-white"
                >
                  <Plus className="h-3 w-3" />
                  Add
                </button>
              )}

              {/* Suggestions dropdown */}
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
            <p className="text-xs text-muted-foreground">
              Press Enter or comma to add. Click × to remove.
            </p>
          </div>

          {/* Submit */}
          <div className="flex gap-3 pt-2">
            <button
              type="button"
              onClick={onClose}
              className="flex-1 rounded-lg border border-border py-2.5 text-sm font-medium hover:bg-accent transition-colors"
            >
              Cancel
            </button>
            <button
              type="submit"
              disabled={submitting}
              className="flex-1 flex items-center justify-center gap-2 rounded-lg bg-primary py-2.5 text-sm font-semibold text-primary-foreground hover:bg-primary/90 disabled:opacity-60 transition-colors"
            >
              {submitting && <LoadingSpinner size="sm" />}
              {submitting
                ? (isEditing ? 'Updating...' : 'Publishing...')
                : (isEditing ? 'Update Job' : 'Publish Job')}
            </button>
          </div>
        </form>
      </div>
    </div>
  )
}