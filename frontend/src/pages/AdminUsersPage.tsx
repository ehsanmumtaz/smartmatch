import { useEffect, useState, useCallback } from 'react'
import { Users, Search, Shield, Briefcase, User, CheckCircle, XCircle } from 'lucide-react'
import { AppLayout } from '@/components/common/AppLayout'
import { LoadingSpinner } from '@/components/common/LoadingSpinner'
import { EmptyState } from '@/components/common/EmptyState'
import { Badge } from '@/components/common/Badge'
import api from '@/services/api'
import { toast } from 'sonner'
import { cn } from '@/lib/utils'

interface AdminUser {
  id:                number
  email:             string
  first_name:        string
  last_name:         string
  full_name:         string
  role:              string
  is_email_verified: boolean
  is_active:         boolean
  created_at:        string
  phone:             string | null
  location:          string | null
}

const ROLE_CONFIG = {
  job_seeker: { label: 'Job Seeker', color: 'bg-blue-100 text-blue-700 dark:bg-blue-950/30 dark:text-blue-400', icon: <User className="h-3 w-3" /> },
  employer:   { label: 'Employer',   color: 'bg-violet-100 text-violet-700 dark:bg-violet-950/30 dark:text-violet-400', icon: <Briefcase className="h-3 w-3" /> },
  admin:      { label: 'Admin',      color: 'bg-red-100 text-red-700 dark:bg-red-950/30 dark:text-red-400', icon: <Shield className="h-3 w-3" /> },
}

function UserRow({ user, onToggleActive }: { user: AdminUser; onToggleActive: (id: number, active: boolean) => void }) {
  const roleCfg = ROLE_CONFIG[user.role as keyof typeof ROLE_CONFIG] || ROLE_CONFIG.job_seeker
  const joinDate = new Date(user.created_at).toLocaleDateString('en-PK', { day: 'numeric', month: 'short', year: 'numeric' })

  return (
    <tr className="border-b border-border hover:bg-muted/20 transition-colors">
      {/* Avatar + Name */}
      <td className="px-4 py-3">
        <div className="flex items-center gap-3">
          <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-full bg-primary/10 text-primary font-bold text-sm">
            {(user.first_name?.[0] || 'U').toUpperCase()}
          </div>
          <div className="min-w-0">
            <p className="font-medium text-sm truncate">{user.full_name || `${user.first_name} ${user.last_name}`}</p>
            <p className="text-xs text-muted-foreground truncate">{user.email}</p>
          </div>
        </div>
      </td>

      {/* Role */}
      <td className="px-4 py-3">
        <span className={cn('flex items-center gap-1 w-fit rounded-full px-2.5 py-0.5 text-xs font-semibold', roleCfg.color)}>
          {roleCfg.icon}
          {roleCfg.label}
        </span>
      </td>

      {/* Email verified */}
      <td className="px-4 py-3">
        {user.is_email_verified ? (
          <div className="flex items-center gap-1 text-green-600 text-xs">
            <CheckCircle className="h-3.5 w-3.5" />
            Verified
          </div>
        ) : (
          <div className="flex items-center gap-1 text-amber-600 text-xs">
            <XCircle className="h-3.5 w-3.5" />
            Unverified
          </div>
        )}
      </td>

      {/* Location */}
      <td className="px-4 py-3 text-xs text-muted-foreground">
        {user.location || '—'}
      </td>

      {/* Joined */}
      <td className="px-4 py-3 text-xs text-muted-foreground whitespace-nowrap">
        {joinDate}
      </td>

      {/* Status + Toggle */}
      <td className="px-4 py-3">
        <div className="flex items-center gap-2">
          <div className={cn('h-2 w-2 rounded-full', user.is_active ? 'bg-green-500' : 'bg-red-500')} />
          <span className="text-xs text-muted-foreground">{user.is_active ? 'Active' : 'Inactive'}</span>
          {user.role !== 'admin' && (
            <button
              onClick={() => onToggleActive(user.id, !user.is_active)}
              className={cn(
                'ml-2 rounded px-2 py-0.5 text-[10px] font-medium transition-colors',
                user.is_active
                  ? 'bg-red-100 text-red-700 hover:bg-red-200 dark:bg-red-950/30 dark:text-red-400'
                  : 'bg-green-100 text-green-700 hover:bg-green-200 dark:bg-green-950/30 dark:text-green-400',
              )}
            >
              {user.is_active ? 'Deactivate' : 'Activate'}
            </button>
          )}
        </div>
      </td>
    </tr>
  )
}

export default function AdminUsersPage() {
  const [users,       setUsers]       = useState<AdminUser[]>([])
  const [loading,     setLoading]     = useState(true)
  const [search,      setSearch]      = useState('')
  const [roleFilter,  setRoleFilter]  = useState('all')
  const [stats,       setStats]       = useState({ total: 0, seekers: 0, employers: 0, admins: 0 })

  const loadUsers = useCallback(async () => {
    setLoading(true)
    try {
      const res = await api.get('/auth/admin/users/')
      const list: AdminUser[] = res.data.users || res.data.results || res.data || []
      setUsers(list)
      setStats({
        total:     list.length,
        seekers:   list.filter(u => u.role === 'job_seeker').length,
        employers: list.filter(u => u.role === 'employer').length,
        admins:    list.filter(u => u.role === 'admin').length,
      })
    } catch (err: unknown) {
      const error = err as { response?: { status?: number } }
      if (error?.response?.status === 404) {
        toast.error('User management API not yet implemented. See instructions below.')
      } else {
        toast.error('Failed to load users.')
      }
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => { loadUsers() }, [loadUsers])

  const handleToggleActive = async (userId: number, newActive: boolean) => {
    if (!newActive && !window.confirm('Deactivate this user? They will not be able to log in until you activate them again.')) {
      return
    }
    try {
      const res = await api.patch(`/auth/admin/users/${userId}/`, { is_active: newActive })
      const saved: boolean = res.data?.user?.is_active ?? newActive
      setUsers(prev => prev.map(u => u.id === userId ? { ...u, is_active: saved } : u))
      toast.success(saved ? 'User activated.' : 'User deactivated.')
    } catch (err: unknown) {
      const error = err as { response?: { data?: { error?: string } } }
      toast.error(error?.response?.data?.error || 'Failed to update user status.')
    }
  }

  const filtered = users.filter(u => {
    const matchSearch = !search ||
      u.email.toLowerCase().includes(search.toLowerCase()) ||
      (u.full_name || '').toLowerCase().includes(search.toLowerCase())
    const matchRole = roleFilter === 'all' || u.role === roleFilter
    return matchSearch && matchRole
  })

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
          <h1 className="font-display text-2xl font-bold">User Management</h1>
          <p className="text-sm text-muted-foreground mt-0.5">
            View and manage all registered users.
          </p>
        </div>

        {/* Stats */}
        <div className="grid gap-4 sm:grid-cols-4">
          {[
            { label: 'Total Users',  value: stats.total,     color: 'text-foreground' },
            { label: 'Job Seekers',  value: stats.seekers,   color: 'text-blue-600' },
            { label: 'Employers',    value: stats.employers, color: 'text-violet-600' },
            { label: 'Admins',       value: stats.admins,    color: 'text-red-600' },
          ].map(({ label, value, color }) => (
            <div key={label} className="rounded-xl border border-border bg-card p-4 text-center">
              <p className={cn('text-2xl font-display font-bold', color)}>{value}</p>
              <p className="text-xs text-muted-foreground mt-0.5">{label}</p>
            </div>
          ))}
        </div>

        {/* API Note */}
        {users.length === 0 && (
          <div className="rounded-xl border border-amber-200 dark:border-amber-800/30 bg-amber-50 dark:bg-amber-950/20 p-4">
            <p className="text-sm font-semibold text-amber-700 dark:text-amber-400 mb-1">
              Backend API Required
            </p>
            <p className="text-xs text-amber-600 dark:text-amber-500">
              Add this endpoint to <code className="bg-amber-100 dark:bg-amber-900/30 px-1 rounded">backend/users/urls.py</code>:
            </p>
            <pre className="mt-2 text-xs bg-amber-100 dark:bg-amber-900/20 p-2 rounded overflow-x-auto">
{`# users/views.py
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def admin_users_list(request):
    if not (request.user.role == 'admin' or request.user.is_staff):
        return Response({'error': 'Admin only'}, status=403)
    from .serializers import UserSerializer
    users = CustomUser.objects.all().order_by('-date_joined')
    return Response({'users': UserSerializer(users, many=True).data})

# users/urls.py — add:
path('admin/users/', views.admin_users_list, name='admin-users'),`}
            </pre>
          </div>
        )}

        {/* Search + Filter */}
        {users.length > 0 && (
          <div className="flex flex-wrap gap-3">
            <div className="relative flex-1 min-w-[200px]">
              <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-muted-foreground" />
              <input
                type="text"
                placeholder="Search by name or email..."
                value={search}
                onChange={e => setSearch(e.target.value)}
                className="w-full rounded-lg border border-input bg-background pl-9 pr-3.5 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-ring"
              />
            </div>
            <div className="flex gap-2">
              {['all', 'job_seeker', 'employer', 'admin'].map(r => (
                <button
                  key={r}
                  onClick={() => setRoleFilter(r)}
                  className={cn(
                    'rounded-full px-3 py-1 text-xs font-medium transition-colors capitalize',
                    roleFilter === r ? 'bg-primary text-primary-foreground' : 'border border-border hover:bg-accent',
                  )}
                >
                  {r === 'job_seeker' ? 'Seekers' : r === 'all' ? 'All' : r.charAt(0).toUpperCase() + r.slice(1) + 's'}
                </button>
              ))}
            </div>
          </div>
        )}

        {/* Table */}
        {users.length > 0 && (
          <div className="rounded-xl border border-border bg-card overflow-hidden">
            <div className="flex items-center justify-between border-b border-border px-5 py-3">
              <h3 className="font-display font-semibold text-sm">
                {filtered.length} user{filtered.length !== 1 ? 's' : ''}
              </h3>
            </div>
            {filtered.length === 0 ? (
              <EmptyState
                icon={<Users className="h-8 w-8" />}
                title="No users match"
                description="Try a different search or filter."
              />
            ) : (
              <div className="overflow-x-auto">
                <table className="w-full text-sm">
                  <thead>
                    <tr className="border-b border-border bg-muted/30">
                      {['User', 'Role', 'Email', 'Location', 'Joined', 'Status'].map(h => (
                        <th key={h} className="px-4 py-3 text-left text-xs font-semibold text-muted-foreground whitespace-nowrap">
                          {h}
                        </th>
                      ))}
                    </tr>
                  </thead>
                  <tbody>
                    {filtered.map(user => (
                      <UserRow key={user.id} user={user} onToggleActive={handleToggleActive} />
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </div>
        )}
      </div>
    </AppLayout>
  )
}