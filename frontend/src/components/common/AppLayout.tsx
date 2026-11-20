import { useState } from 'react'
import { Link, useLocation, useNavigate } from 'react-router-dom'
import {
  BrainCircuit, LayoutDashboard, Briefcase, Map,
  User, LogOut, Menu, FileText, Shield, Users, MessageSquare,
} from 'lucide-react'
import { useAuth } from '@/contexts/AuthContext'
import { ThemeToggle } from './ThemeToggle'
import { NotificationDropdown } from './NotificationDropdown'
import { cn } from '@/lib/utils'

interface NavItem {
  icon:      React.ReactNode
  label:     string
  path:      string
  disabled?: boolean
}

interface Props {
  children:     React.ReactNode
  role?:        'job_seeker' | 'employer' | 'admin'
  unreadCount?: number
}

const seekerNav: NavItem[] = [
  { icon: <LayoutDashboard className="h-4 w-4" />, label: 'Dashboard',       path: '/dashboard/seeker' },
  { icon: <Briefcase className="h-4 w-4" />,       label: 'My Applications', path: '/dashboard/seeker/applications' },
  { icon: <FileText className="h-4 w-4" />,         label: 'CV Builder',      path: '/dashboard/seeker/cv-builder' },
  { icon: <Map className="h-4 w-4" />,              label: 'Career Roadmap',  path: '/dashboard/seeker/roadmap' },
  { icon: <MessageSquare className="h-4 w-4" />,    label: 'Messages',        path: '/messages' },
  { icon: <User className="h-4 w-4" />,             label: 'Profile',         path: '/dashboard/seeker/profile' },
]

const employerNav: NavItem[] = [
  { icon: <LayoutDashboard className="h-4 w-4" />, label: 'Dashboard',  path: '/dashboard/employer' },
  { icon: <Briefcase className="h-4 w-4" />,       label: 'My Jobs',    path: '/dashboard/employer/jobs' },
  { icon: <Users className="h-4 w-4" />,           label: 'Candidates', path: '/dashboard/employer/candidates' },
  { icon: <MessageSquare className="h-4 w-4" />,   label: 'Messages',   path: '/messages' },
  { icon: <User className="h-4 w-4" />,            label: 'Profile',    path: '/dashboard/employer/profile' },
]

const adminNav: NavItem[] = [
  { icon: <Shield className="h-4 w-4" />,          label: 'Admin Panel',  path: '/admin' },
  { icon: <Briefcase className="h-4 w-4" />,        label: 'Job Listings', path: '/jobs' },
  { icon: <Users className="h-4 w-4" />,            label: 'Manage Users', path: '/admin/users' },
  { icon: <LayoutDashboard className="h-4 w-4" />,  label: 'System Stats', path: '/admin/system' },
  { icon: <Map className="h-4 w-4" />, label: 'Career Roles', path: '/admin/taxonomy' },
]

export function AppLayout({ children, role, unreadCount = 0 }: Props) {
  const { user, logout } = useAuth()
  const location  = useLocation()
  const navigate  = useNavigate()
  const [sidebarOpen, setSidebarOpen] = useState(false)

  const navItems =
    role === 'employer' ? employerNav :
    role === 'admin'    ? adminNav    :
    seekerNav

  const handleLogout = async () => {
    await logout()
    navigate('/login')
  }

  const roleLabel =
    role === 'employer' ? 'Employer' :
    role === 'admin'    ? 'Administrator' :
    'Job Seeker'

  function SidebarContent() {
    return (
      <div className="flex h-full flex-col">
        {/* Logo */}
        <div className="flex h-16 items-center border-b border-border px-4">
          <Link to="/" className="flex items-center gap-2 font-display font-bold text-lg">
            <div className="flex h-7 w-7 items-center justify-center rounded-md bg-primary">
              <BrainCircuit className="h-4 w-4 text-white" />
            </div>
            SmartMatch
          </Link>
        </div>

        {/* User info */}
        <div className="border-b border-border px-4 py-3">
          <div className="flex items-center gap-3">
            <div className="flex h-9 w-9 items-center justify-center rounded-full bg-primary/10 text-primary font-bold text-sm">
              {(user?.first_name?.[0] || 'U').toUpperCase()}
            </div>
            <div className="min-w-0">
              <p className="text-sm font-semibold truncate">{user?.full_name}</p>
              <p className="text-xs text-muted-foreground">{roleLabel}</p>
            </div>
          </div>
        </div>

        {/* Navigation */}
        <nav className="flex-1 space-y-1 p-3">
          {navItems.map(item => {
            const active = location.pathname === item.path ||
              (item.path === '/messages' && location.pathname.startsWith('/messages'))
            return (
              <Link
                key={item.path}
                to={item.disabled ? '#' : item.path}
                onClick={() => setSidebarOpen(false)}
                className={cn(
                  'flex items-center gap-3 rounded-lg px-3 py-2.5 text-sm font-medium transition-colors',
                  active
                    ? 'bg-primary text-primary-foreground'
                    : 'text-muted-foreground hover:bg-accent hover:text-foreground',
                  item.disabled && 'pointer-events-none opacity-50',
                )}
              >
                {item.icon}
                <span className="flex-1">{item.label}</span>
                {item.disabled && (
                  <span className="text-xs bg-muted px-1.5 py-0.5 rounded text-muted-foreground">
                    Soon
                  </span>
                )}
              </Link>
            )
          })}
        </nav>

        {/* Logout */}
        <div className="border-t border-border p-3">
          <button
            onClick={handleLogout}
            className="flex w-full items-center gap-3 rounded-lg px-3 py-2.5 text-sm font-medium text-muted-foreground hover:bg-destructive/10 hover:text-destructive transition-colors"
          >
            <LogOut className="h-4 w-4" />
            Logout
          </button>
        </div>
      </div>
    )
  }

  const currentPageLabel =
    location.pathname.startsWith('/messages')
      ? 'Messages'
      : navItems.find(n => n.path === location.pathname)?.label || 'Dashboard'

  return (
    <div className="flex h-screen overflow-hidden bg-background">
      {/* Desktop Sidebar */}
      <aside className="hidden lg:flex lg:w-64 lg:flex-shrink-0 lg:flex-col border-r border-border bg-card">
        <SidebarContent />
      </aside>

      {/* Mobile Sidebar Overlay */}
      {sidebarOpen && (
        <div className="fixed inset-0 z-50 lg:hidden">
          <div className="absolute inset-0 bg-black/50" onClick={() => setSidebarOpen(false)} />
          <aside className="absolute left-0 top-0 h-full w-72 bg-card border-r border-border">
            <SidebarContent />
          </aside>
        </div>
      )}

      {/* Main content */}
      <div className="flex flex-1 flex-col overflow-hidden">
        {/* Top Navbar */}
        <header className="flex h-16 items-center justify-between border-b border-border bg-card px-4 sm:px-6">
          <div className="flex items-center gap-3">
            <button
              className="flex lg:hidden items-center justify-center h-9 w-9 rounded-lg hover:bg-accent"
              onClick={() => setSidebarOpen(true)}
            >
              <Menu className="h-5 w-5" />
            </button>
            <p className="hidden sm:block text-sm font-semibold">{currentPageLabel}</p>
          </div>

          <div className="flex items-center gap-2">
            <ThemeToggle />
            {/* Notification bell — now a full dropdown */}
            <NotificationDropdown unreadCount={unreadCount} />
          </div>
        </header>

        {/* Page content */}
        <main className="flex-1 overflow-y-auto">
          {children}
        </main>
      </div>
    </div>
  )
}