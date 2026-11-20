import { useEffect, useState, useCallback } from 'react'
import { Plus, Pencil, Trash2, Check, X, Search, Eye, EyeOff } from 'lucide-react'
import { AppLayout } from '@/components/common/AppLayout'
import { LoadingSpinner } from '@/components/common/LoadingSpinner'
import { EmptyState } from '@/components/common/EmptyState'
import api from '@/services/api'
import { toast } from 'sonner'
import { cn } from '@/lib/utils'

// ─────────────────────────────────────────
// Types
// ─────────────────────────────────────────

interface RoleSummary {
  id:            number
  name:          string
  slug:          string
  description:   string
  category:      string
  icon:          string
  is_active:     boolean
  skills_count:  number
}

interface SkillRow {
  id:               number
  skill_name:       string
  canonical_name:   string
  skill_level:      string
  importance_score: number
  learning_phase:   number
  phase_name:       string
  estimated_hours:  number
}

interface RoleDetail extends RoleSummary {
  skills: SkillRow[]
}

interface SkillDraft {
  skill_name:       string
  skill_level:      string
  importance_score: string
  learning_phase:   string
  phase_name:       string
  estimated_hours:  string
}

const CATEGORIES = ['development', 'data', 'devops', 'mobile', 'security', 'design', 'management']
const LEVELS     = ['core', 'important', 'useful']

const EMPTY_DRAFT: SkillDraft = {
  skill_name:       '',
  skill_level:      'important',
  importance_score: '0.70',
  learning_phase:   '2',
  phase_name:       'Core Skills',
  estimated_hours:  '15',
}

const inputCls =
  'w-full rounded-md border border-input bg-background px-2 py-1.5 text-sm focus:outline-none focus:ring-2 focus:ring-ring'

function errorMessage(err: unknown, fallback: string): string {
  const e = err as { response?: { data?: { error?: string } } }
  return e?.response?.data?.error || fallback
}

function draftFromSkill(s: SkillRow): SkillDraft {
  return {
    skill_name:       s.skill_name,
    skill_level:      s.skill_level,
    importance_score: String(s.importance_score),
    learning_phase:   String(s.learning_phase),
    phase_name:       s.phase_name,
    estimated_hours:  String(s.estimated_hours),
  }
}

function payloadFromDraft(d: SkillDraft) {
  return {
    skill_name:       d.skill_name.trim(),
    skill_level:      d.skill_level,
    importance_score: Number(d.importance_score),
    learning_phase:   Number(d.learning_phase),
    phase_name:       d.phase_name.trim(),
    estimated_hours:  Number(d.estimated_hours),
  }
}

// ─────────────────────────────────────────
// Skill editor fields (shared by edit + add)
// ─────────────────────────────────────────

function SkillFields({
  draft, onChange,
}: {
  draft:    SkillDraft
  onChange: (next: SkillDraft) => void
}) {
  const set = (key: keyof SkillDraft, value: string) => onChange({ ...draft, [key]: value })

  return (
    <div className="grid gap-2 sm:grid-cols-6">
      <div className="sm:col-span-2">
        <label className="text-[10px] text-muted-foreground">Skill name</label>
        <input className={inputCls} value={draft.skill_name} onChange={e => set('skill_name', e.target.value)} />
      </div>
      <div>
        <label className="text-[10px] text-muted-foreground">Level</label>
        <select className={inputCls} value={draft.skill_level} onChange={e => set('skill_level', e.target.value)}>
          {LEVELS.map(l => <option key={l} value={l}>{l}</option>)}
        </select>
      </div>
      <div>
        <label className="text-[10px] text-muted-foreground">Importance (0-1)</label>
        <input className={inputCls} type="number" step="0.05" min="0" max="1"
          value={draft.importance_score} onChange={e => set('importance_score', e.target.value)} />
      </div>
      <div>
        <label className="text-[10px] text-muted-foreground">Phase (1-6)</label>
        <input className={inputCls} type="number" min="1" max="6"
          value={draft.learning_phase} onChange={e => set('learning_phase', e.target.value)} />
      </div>
      <div>
        <label className="text-[10px] text-muted-foreground">Hours</label>
        <input className={inputCls} type="number" min="1"
          value={draft.estimated_hours} onChange={e => set('estimated_hours', e.target.value)} />
      </div>
      <div className="sm:col-span-3">
        <label className="text-[10px] text-muted-foreground">Phase name</label>
        <input className={inputCls} value={draft.phase_name} onChange={e => set('phase_name', e.target.value)} />
      </div>
    </div>
  )
}

// ─────────────────────────────────────────
// One skill row (view / edit)
// ─────────────────────────────────────────

function SkillItem({
  skill, onSave, onDelete,
}: {
  skill:    SkillRow
  onSave:   (id: number, draft: SkillDraft) => Promise<boolean>
  onDelete: (skill: SkillRow) => void
}) {
  const [editing, setEditing] = useState(false)
  const [draft,   setDraft]   = useState<SkillDraft>(draftFromSkill(skill))
  const [saving,  setSaving]  = useState(false)

  const save = async () => {
    setSaving(true)
    const ok = await onSave(skill.id, draft)
    setSaving(false)
    if (ok) setEditing(false)
  }

  const cancel = () => {
    setDraft(draftFromSkill(skill))
    setEditing(false)
  }

  if (editing) {
    return (
      <div className="rounded-lg border border-primary/40 bg-primary/5 p-3 space-y-3">
        <SkillFields draft={draft} onChange={setDraft} />
        <div className="flex gap-2">
          <button onClick={save} disabled={saving}
            className="flex items-center gap-1 rounded-md bg-primary px-3 py-1.5 text-xs font-semibold text-primary-foreground disabled:opacity-60">
            <Check className="h-3.5 w-3.5" /> Save
          </button>
          <button onClick={cancel}
            className="flex items-center gap-1 rounded-md border border-border px-3 py-1.5 text-xs hover:bg-accent">
            <X className="h-3.5 w-3.5" /> Cancel
          </button>
        </div>
      </div>
    )
  }

  const levelColor =
    skill.skill_level === 'core'      ? 'bg-red-100 text-red-700 dark:bg-red-950/30 dark:text-red-400' :
    skill.skill_level === 'important' ? 'bg-amber-100 text-amber-700 dark:bg-amber-950/30 dark:text-amber-400' :
    'bg-muted text-muted-foreground'

  return (
    <div className="flex flex-wrap items-center gap-3 rounded-lg border border-border bg-card px-3 py-2.5">
      <div className="flex-1 min-w-[140px]">
        <p className="text-sm font-semibold">{skill.skill_name}</p>
        <p className="text-[11px] text-muted-foreground">
          Phase {skill.learning_phase} - {skill.phase_name} - {skill.estimated_hours}h
        </p>
      </div>
      <span className={cn('rounded-full px-2 py-0.5 text-[10px] font-semibold capitalize', levelColor)}>
        {skill.skill_level}
      </span>
      <span className="text-xs text-muted-foreground w-20 text-right">
        Importance {Math.round(skill.importance_score * 100)}%
      </span>
      <div className="flex gap-1">
        <button onClick={() => setEditing(true)} title="Edit"
          className="flex h-8 w-8 items-center justify-center rounded-md text-muted-foreground hover:bg-accent hover:text-foreground">
          <Pencil className="h-3.5 w-3.5" />
        </button>
        <button onClick={() => onDelete(skill)} title="Remove from role"
          className="flex h-8 w-8 items-center justify-center rounded-md text-muted-foreground hover:bg-destructive/10 hover:text-destructive">
          <Trash2 className="h-3.5 w-3.5" />
        </button>
      </div>
    </div>
  )
}

// ─────────────────────────────────────────
// MAIN PAGE
// ─────────────────────────────────────────

export default function AdminTaxonomyPage() {
  const [roles,      setRoles]      = useState<RoleSummary[]>([])
  const [loading,    setLoading]    = useState(true)
  const [search,     setSearch]     = useState('')
  const [selectedId, setSelectedId] = useState<number | null>(null)
  const [role,       setRole]       = useState<RoleDetail | null>(null)
  const [roleLoading,setRoleLoading]= useState(false)

  // role edit form
  const [roleForm,   setRoleForm]   = useState({ name: '', category: 'development', icon: '', description: '' })
  const [savingRole, setSavingRole] = useState(false)

  // new role form
  const [showNewRole, setShowNewRole] = useState(false)
  const [newRoleName, setNewRoleName] = useState('')
  const [newRoleCat,  setNewRoleCat]  = useState('development')

  // new skill form
  const [showNewSkill, setShowNewSkill] = useState(false)
  const [newSkill,     setNewSkill]     = useState<SkillDraft>(EMPTY_DRAFT)
  const [addingSkill,  setAddingSkill]  = useState(false)

  // ── loaders ─────────────────────────────
  const loadRoles = useCallback(async () => {
    try {
      const res = await api.get('/roadmap/admin/roles/')
      setRoles(res.data.roles || [])
    } catch (err) {
      toast.error(errorMessage(err, 'Failed to load roles.'))
    } finally {
      setLoading(false)
    }
  }, [])

  const loadRole = useCallback(async (id: number) => {
    setRoleLoading(true)
    try {
      const res = await api.get(`/roadmap/admin/roles/${id}/`)
      const data: RoleDetail = res.data
      setRole(data)
      setRoleForm({
        name:        data.name,
        category:    data.category,
        icon:        data.icon,
        description: data.description,
      })
    } catch (err) {
      toast.error(errorMessage(err, 'Failed to load role.'))
    } finally {
      setRoleLoading(false)
    }
  }, [])

  useEffect(() => { loadRoles() }, [loadRoles])

  const selectRole = (id: number) => {
    setSelectedId(id)
    setShowNewSkill(false)
    setNewSkill(EMPTY_DRAFT)
    loadRole(id)
  }

  // ── role actions ────────────────────────
  const createRole = async () => {
    try {
      const res = await api.post('/roadmap/admin/roles/', {
        name: newRoleName.trim(), category: newRoleCat,
      })
      toast.success('Role created. Now add its required skills.')
      setShowNewRole(false)
      setNewRoleName('')
      await loadRoles()
      selectRole(res.data.id)
    } catch (err) {
      toast.error(errorMessage(err, 'Could not create role.'))
    }
  }

  const saveRole = async () => {
    if (!role) return
    setSavingRole(true)
    try {
      await api.patch(`/roadmap/admin/roles/${role.id}/`, roleForm)
      toast.success('Role updated.')
      await loadRoles()
      await loadRole(role.id)
    } catch (err) {
      toast.error(errorMessage(err, 'Could not update role.'))
    } finally {
      setSavingRole(false)
    }
  }

  const toggleActive = async () => {
    if (!role) return
    try {
      await api.patch(`/roadmap/admin/roles/${role.id}/`, { is_active: !role.is_active })
      toast.success(role.is_active ? 'Role hidden from users.' : 'Role is now visible to users.')
      await loadRoles()
      await loadRole(role.id)
    } catch (err) {
      toast.error(errorMessage(err, 'Could not change visibility.'))
    }
  }

  const deleteRole = async () => {
    if (!role) return
    const ok = window.confirm(`Delete the role "${role.name}" and all its skills? This cannot be undone.`)
    if (!ok) return
    try {
      await api.delete(`/roadmap/admin/roles/${role.id}/`)
      toast.success('Role deleted.')
      setRole(null)
      setSelectedId(null)
      await loadRoles()
    } catch (err) {
      toast.error(errorMessage(err, 'Could not delete role.'))
    }
  }

  // ── skill actions ───────────────────────
  const addSkill = async () => {
    if (!role) return
    setAddingSkill(true)
    try {
      await api.post(`/roadmap/admin/roles/${role.id}/skills/`, payloadFromDraft(newSkill))
      toast.success('Skill added.')
      setNewSkill(EMPTY_DRAFT)
      setShowNewSkill(false)
      await loadRole(role.id)
      await loadRoles()
    } catch (err) {
      toast.error(errorMessage(err, 'Could not add skill.'))
    } finally {
      setAddingSkill(false)
    }
  }

  const saveSkill = async (id: number, draft: SkillDraft): Promise<boolean> => {
    try {
      await api.patch(`/roadmap/admin/skills/${id}/`, payloadFromDraft(draft))
      toast.success('Skill updated.')
      if (role) await loadRole(role.id)
      return true
    } catch (err) {
      toast.error(errorMessage(err, 'Could not update skill.'))
      return false
    }
  }

  const deleteSkill = async (skill: SkillRow) => {
    const ok = window.confirm(`Remove "${skill.skill_name}" from this role?`)
    if (!ok) return
    try {
      await api.delete(`/roadmap/admin/skills/${skill.id}/`)
      toast.success('Skill removed.')
      if (role) await loadRole(role.id)
      await loadRoles()
    } catch (err) {
      toast.error(errorMessage(err, 'Could not remove skill.'))
    }
  }

  // ── derived ─────────────────────────────
  const q = search.trim().toLowerCase()
  const visibleRoles = roles.filter(r => !q || r.name.toLowerCase().includes(q))
    const noRoles     = visibleRoles.length === 0
  const noSkills    = role !== null && role.skills.length === 0

  if (loading) {
    return (
      <AppLayout role="admin">
        <div className="flex h-full items-center justify-center"><LoadingSpinner size="lg" /></div>
      </AppLayout>
    )
  }

  return (
    <AppLayout role="admin">
      <div className="p-4 sm:p-6 max-w-7xl mx-auto space-y-6">

        <div>
          <h1 className="font-display text-2xl font-bold">Career Role Taxonomy</h1>
          <p className="text-sm text-muted-foreground mt-0.5">
            Edit the IT roles and required skills that power the Career Roadmap. Changes apply to every user immediately.
          </p>
        </div>

        <div className="grid gap-6 lg:grid-cols-[300px_1fr]">

          {/* ── Role list ─────────────────── */}
          <div className="space-y-3">
            <div className="relative">
              <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-muted-foreground" />
              <input
                value={search}
                onChange={e => setSearch(e.target.value)}
                placeholder="Search roles..."
                className="w-full rounded-lg border border-input bg-background pl-9 pr-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-ring"
              />
            </div>

            <button
              onClick={() => setShowNewRole(s => !s)}
              className="flex w-full items-center justify-center gap-2 rounded-lg border border-dashed border-primary/40 px-3 py-2 text-sm text-primary hover:bg-primary/5"
            >
              <Plus className="h-4 w-4" /> New role
            </button>

            {showNewRole && (
              <div className="rounded-lg border border-border bg-card p-3 space-y-2">
                <input className={inputCls} placeholder="Role name, e.g. Game Developer"
                  value={newRoleName} onChange={e => setNewRoleName(e.target.value)} />
                <select className={inputCls} value={newRoleCat} onChange={e => setNewRoleCat(e.target.value)}>
                  {CATEGORIES.map(c => <option key={c} value={c}>{c}</option>)}
                </select>
                <button onClick={createRole} disabled={!newRoleName.trim()}
                  className="w-full rounded-md bg-primary py-1.5 text-xs font-semibold text-primary-foreground disabled:opacity-50">
                  Create role
                </button>
              </div>
            )}

            <div className="space-y-1.5 max-h-[60vh] overflow-y-auto pr-1">
              {visibleRoles.map(r => (
                <button
                  key={r.id}
                  onClick={() => selectRole(r.id)}
                  className={cn(
                    'w-full rounded-lg border p-3 text-left transition-colors',
                    selectedId === r.id ? 'border-primary bg-primary/5' : 'border-border hover:bg-accent/40',
                    !r.is_active && 'opacity-60',
                  )}
                >
                  <div className="flex items-center gap-2">
                    <span className="text-lg">{r.icon || '•'}</span>
                    <span className="text-sm font-semibold flex-1 truncate">{r.name}</span>
                    {!r.is_active && <EyeOff className="h-3.5 w-3.5 text-muted-foreground" />}
                  </div>
                  <p className="mt-0.5 text-[11px] text-muted-foreground capitalize">
                    {r.category} - {r.skills_count} skills
                  </p>
                </button>
              ))}
              {noRoles && (
                <p className="text-xs text-muted-foreground text-center py-4">No roles match.</p>
              )}
            </div>
          </div>

          {/* ── Role editor ───────────────── */}
          <div>
            {role === null && !roleLoading && (
              <EmptyState
                icon={<Pencil className="h-8 w-8" />}
                title="Select a role"
                description="Pick a role on the left to edit its details and required skills."
              />
            )}

            {roleLoading && (
              <div className="flex items-center justify-center py-20"><LoadingSpinner size="lg" /></div>
            )}

            {role !== null && !roleLoading && (
              <div className="space-y-6">

                {/* Role details */}
                <div className="rounded-xl border border-border bg-card p-5 space-y-4">
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <h2 className="font-display font-semibold">Role details</h2>
                    <div className="flex gap-2">
                      <button onClick={toggleActive}
                        className="flex items-center gap-1.5 rounded-md border border-border px-3 py-1.5 text-xs hover:bg-accent">
                        {role.is_active ? <EyeOff className="h-3.5 w-3.5" /> : <Eye className="h-3.5 w-3.5" />}
                        {role.is_active ? 'Hide from users' : 'Show to users'}
                      </button>
                      <button onClick={deleteRole}
                        className="flex items-center gap-1.5 rounded-md border border-destructive/30 px-3 py-1.5 text-xs text-destructive hover:bg-destructive/10">
                        <Trash2 className="h-3.5 w-3.5" /> Delete
                      </button>
                    </div>
                  </div>

                  <div className="grid gap-3 sm:grid-cols-4">
                    <div className="sm:col-span-2">
                      <label className="text-xs text-muted-foreground">Name</label>
                      <input className={inputCls} value={roleForm.name}
                        onChange={e => setRoleForm({ ...roleForm, name: e.target.value })} />
                    </div>
                    <div>
                      <label className="text-xs text-muted-foreground">Category</label>
                      <select className={inputCls} value={roleForm.category}
                        onChange={e => setRoleForm({ ...roleForm, category: e.target.value })}>
                        {CATEGORIES.map(c => <option key={c} value={c}>{c}</option>)}
                      </select>
                    </div>
                    <div>
                      <label className="text-xs text-muted-foreground">Icon (emoji)</label>
                      <input className={inputCls} value={roleForm.icon} maxLength={8}
                        onChange={e => setRoleForm({ ...roleForm, icon: e.target.value })} />
                    </div>
                    <div className="sm:col-span-4">
                      <label className="text-xs text-muted-foreground">Description</label>
                      <textarea rows={2} className={inputCls} value={roleForm.description}
                        onChange={e => setRoleForm({ ...roleForm, description: e.target.value })} />
                    </div>
                  </div>

                  <button onClick={saveRole} disabled={savingRole}
                    className="rounded-lg bg-primary px-4 py-2 text-sm font-semibold text-primary-foreground hover:bg-primary/90 disabled:opacity-60">
                    {savingRole ? 'Saving...' : 'Save role details'}
                  </button>
                </div>

                {/* Skills */}
                <div className="space-y-3">
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <h2 className="font-display font-semibold">
                      Required skills
                      <span className="ml-2 text-sm font-normal text-muted-foreground">({role.skills.length})</span>
                    </h2>
                    <button onClick={() => setShowNewSkill(s => !s)}
                      className="flex items-center gap-1.5 rounded-lg bg-primary px-3 py-1.5 text-xs font-semibold text-primary-foreground hover:bg-primary/90">
                      <Plus className="h-3.5 w-3.5" /> Add skill
                    </button>
                  </div>

                  {showNewSkill && (
                    <div className="rounded-lg border border-primary/40 bg-primary/5 p-3 space-y-3">
                      <SkillFields draft={newSkill} onChange={setNewSkill} />
                      <div className="flex gap-2">
                        <button onClick={addSkill} disabled={addingSkill || !newSkill.skill_name.trim()}
                          className="rounded-md bg-primary px-3 py-1.5 text-xs font-semibold text-primary-foreground disabled:opacity-50">
                          {addingSkill ? 'Adding...' : 'Add to role'}
                        </button>
                        <button onClick={() => { setShowNewSkill(false); setNewSkill(EMPTY_DRAFT) }}
                          className="rounded-md border border-border px-3 py-1.5 text-xs hover:bg-accent">
                          Cancel
                        </button>
                      </div>
                    </div>
                  )}

                  {noSkills && (
                    <p className="rounded-lg border border-dashed border-border p-6 text-center text-sm text-muted-foreground">
                      This role has no skills yet. Add at least a few so users get a gap analysis.
                    </p>
                  )}

                  <div className="space-y-2">
                    {role.skills.map(s => (
                      <SkillItem key={s.id} skill={s} onSave={saveSkill} onDelete={deleteSkill} />
                    ))}
                  </div>

                  <p className="text-[11px] text-muted-foreground">
                    Learning resources and detailed guidance are managed with the seed command. This editor controls which skills a role requires, how important each one is, and where it sits in the roadmap.
                  </p>
                </div>

              </div>
            )}
          </div>
        </div>
      </div>
    </AppLayout>
  )
}