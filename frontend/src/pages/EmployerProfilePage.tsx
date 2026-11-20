import { useState } from 'react'
import { User, Mail, Phone, MapPin, Link2, Save, Building2 } from 'lucide-react'
import { AppLayout } from '@/components/common/AppLayout'
import { LoadingSpinner } from '@/components/common/LoadingSpinner'
import { useAuth } from '@/contexts/AuthContext'
import authService from '@/services/authService'
import { toast } from 'sonner'

export default function EmployerProfilePage() {
  const { user, updateUser } = useAuth()
  const [loading, setLoading] = useState(false)
  const [form, setForm] = useState({
    first_name:   user?.first_name   || '',
    last_name:    user?.last_name    || '',
    phone:        user?.phone        || '',
    location:     user?.location     || '',
    linkedin_url: user?.linkedin_url || '',
    summary:      user?.summary      || '',
  })

  const update = (field: string, value: string) => {
    setForm(prev => ({ ...prev, [field]: value }))
  }

  const handleSave = async () => {
    setLoading(true)
    try {
      const updated = await authService.updateProfile(form)
      updateUser(updated)
      toast.success('Profile updated successfully.')
    } catch {
      toast.error('Failed to update profile.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <AppLayout role="employer">
      <div className="p-4 sm:p-6 max-w-2xl mx-auto space-y-6">

        <div>
          <h1 className="font-display text-2xl font-bold">Employer Profile</h1>
          <p className="text-sm text-muted-foreground mt-0.5">
            Your profile is shown to job seekers when they view your job listings.
          </p>
        </div>

        {/* Avatar */}
        <div className="flex items-center gap-4">
          <div className="flex h-16 w-16 items-center justify-center rounded-full bg-primary/10 text-primary">
            <Building2 className="h-8 w-8" />
          </div>
          <div>
            <p className="font-semibold">{user?.full_name}</p>
            <p className="text-sm text-muted-foreground">{user?.email}</p>
          </div>
        </div>

        {/* Form */}
        <div className="rounded-2xl border border-border bg-card p-6 space-y-4">
          <h2 className="font-display font-semibold">Company / Contact Information</h2>

          <div className="grid sm:grid-cols-2 gap-4">
            <div className="space-y-1.5">
              <label className="text-sm font-medium">First Name</label>
              <input
                type="text"
                value={form.first_name}
                onChange={e => update('first_name', e.target.value)}
                className="w-full rounded-lg border border-input bg-background px-3.5 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-ring"
              />
            </div>
            <div className="space-y-1.5">
              <label className="text-sm font-medium">Last Name</label>
              <input
                type="text"
                value={form.last_name}
                onChange={e => update('last_name', e.target.value)}
                className="w-full rounded-lg border border-input bg-background px-3.5 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-ring"
              />
            </div>
          </div>

          <div className="grid sm:grid-cols-2 gap-4">
            <div className="space-y-1.5">
              <label className="text-sm font-medium flex items-center gap-1.5">
                <Phone className="h-3.5 w-3.5 text-muted-foreground" />
                Phone
              </label>
              <input
                type="text"
                value={form.phone}
                onChange={e => update('phone', e.target.value)}
                placeholder="+92-300-1234567"
                className="w-full rounded-lg border border-input bg-background px-3.5 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-ring"
              />
            </div>
            <div className="space-y-1.5">
              <label className="text-sm font-medium flex items-center gap-1.5">
                <MapPin className="h-3.5 w-3.5 text-muted-foreground" />
                Location
              </label>
              <input
                type="text"
                value={form.location}
                onChange={e => update('location', e.target.value)}
                placeholder="Lahore, Pakistan"
                className="w-full rounded-lg border border-input bg-background px-3.5 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-ring"
              />
            </div>
          </div>

          <div className="space-y-1.5">
            <label className="text-sm font-medium flex items-center gap-1.5">
              <Link2 className="h-3.5 w-3.5 text-muted-foreground" />
              Company LinkedIn / Website
            </label>
            <input
              type="url"
              value={form.linkedin_url}
              onChange={e => update('linkedin_url', e.target.value)}
              placeholder="https://linkedin.com/company/your-company"
              className="w-full rounded-lg border border-input bg-background px-3.5 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-ring"
            />
          </div>

          <div className="space-y-1.5">
            <label className="text-sm font-medium">Company Description</label>
            <textarea
              rows={4}
              value={form.summary}
              onChange={e => update('summary', e.target.value)}
              placeholder="Brief description of your company, culture and what you look for in candidates..."
              className="w-full resize-none rounded-lg border border-input bg-background px-3.5 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-ring"
            />
          </div>

          <button
            onClick={handleSave}
            disabled={loading}
            className="flex items-center gap-2 rounded-lg bg-primary px-6 py-2.5 text-sm font-semibold text-primary-foreground hover:bg-primary/90 transition-colors disabled:opacity-60"
          >
            {loading ? <LoadingSpinner size="sm" /> : <Save className="h-4 w-4" />}
            {loading ? 'Saving...' : 'Save Changes'}
          </button>
        </div>

        {/* Account Info */}
        <div className="rounded-2xl border border-border bg-card p-6 space-y-3">
          <h2 className="font-display font-semibold">Account Information</h2>
          <div className="flex items-center gap-3 text-sm">
            <Mail className="h-4 w-4 text-muted-foreground" />
            <span>{user?.email}</span>
          </div>
          <div className="flex items-center gap-3 text-sm">
            <User className="h-4 w-4 text-muted-foreground" />
            <span>Employer Account</span>
          </div>
        </div>

      </div>
    </AppLayout>
  )
}