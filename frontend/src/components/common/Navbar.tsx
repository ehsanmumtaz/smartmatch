import { Link, useNavigate } from 'react-router-dom'
import { BrainCircuit, LogOut, User, Bell, Menu, X } from 'lucide-react'
import { useState } from 'react'
import { useAuth } from '@/contexts/AuthContext'
import { ThemeToggle } from './ThemeToggle'
import { cn } from '@/lib/utils'

interface Props {
  variant?: 'landing' | 'app'
}

export function Navbar({ variant = 'landing' }: Props) {
  const { user, isAuthenticated, logout } = useAuth()
  const navigate = useNavigate()
  const [mobileOpen, setMobileOpen] = useState(false)
  const [userMenuOpen, setUserMenuOpen] = useState(false)

  const handleLogout = async () => {
    await logout()
    navigate('/login')
  }

  const dashboardPath = user?.role === 'employer'
    ? '/dashboard/employer'
    : '/dashboard/seeker'

  return (
    <header className="sticky top-0 z-50 w-full border-b border-border/60 bg-background/95 backdrop-blur supports-[backdrop-filter]:bg-background/80">
      <nav className="mx-auto flex h-16 max-w-7xl items-center justify-between px-4 sm:px-6">

        {/* ── Logo ────────────────────────── */}
        <Link
          to="/"
          className="flex items-center gap-2 font-display text-xl font-bold text-foreground"
        >
          <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-primary">
            <BrainCircuit className="h-5 w-5 text-white" />
          </div>
          <span>
            Smart<span className="text-primary">Match</span>
          </span>
        </Link>

        {/* ── Desktop Nav ──────────────────── */}
        <div className="hidden md:flex md:items-center md:gap-6">
          {variant === 'landing' && (
            <>
              <a href="#features"   className="text-sm text-muted-foreground hover:text-foreground transition-colors">Features</a>
              <a href="#how-it-works" className="text-sm text-muted-foreground hover:text-foreground transition-colors">How It Works</a>
              <a href="#for-employers" className="text-sm text-muted-foreground hover:text-foreground transition-colors">For Employers</a>
            </>
          )}

          {variant === 'app' && isAuthenticated && (
            <Link
              to={dashboardPath}
              className="text-sm text-muted-foreground hover:text-foreground transition-colors"
            >
              Dashboard
            </Link>
          )}
        </div>

        {/* ── Right Actions ────────────────── */}
        <div className="flex items-center gap-2">
          <ThemeToggle />

          {isAuthenticated ? (
            <div className="relative">
              <button
                onClick={() => setUserMenuOpen(prev => !prev)}
                className="flex items-center gap-2 rounded-lg px-3 py-1.5 text-sm font-medium text-foreground transition-colors hover:bg-accent"
              >
                <div className="flex h-7 w-7 items-center justify-center rounded-full bg-primary/10 text-primary text-xs font-bold">
                  {user?.first_name?.[0]?.toUpperCase() || 'U'}
                </div>
                <span className="hidden sm:block max-w-[120px] truncate">
                  {user?.first_name}
                </span>
              </button>

              {userMenuOpen && (
                <div className="absolute right-0 mt-2 w-48 rounded-lg border border-border bg-card shadow-lg animate-slide-down">
                  <div className="p-2">
                    <div className="px-3 py-2">
                      <p className="text-sm font-medium">{user?.full_name}</p>
                      <p className="text-xs text-muted-foreground">{user?.email}</p>
                    </div>
                    <div className="my-1 h-px bg-border" />
                    <Link
                      to={dashboardPath}
                      onClick={() => setUserMenuOpen(false)}
                      className="flex items-center gap-2 rounded-md px-3 py-2 text-sm hover:bg-accent"
                    >
                      <User className="h-4 w-4" />
                      Dashboard
                    </Link>
                    <button
                      onClick={() => { setUserMenuOpen(false); handleLogout() }}
                      className="flex w-full items-center gap-2 rounded-md px-3 py-2 text-sm text-destructive hover:bg-destructive/10"
                    >
                      <LogOut className="h-4 w-4" />
                      Logout
                    </button>
                  </div>
                </div>
              )}
            </div>
          ) : (
            <div className="hidden md:flex items-center gap-2">
              <Link
                to="/login"
                className="rounded-lg px-4 py-1.5 text-sm font-medium text-foreground transition-colors hover:bg-accent"
              >
                Login
              </Link>
              <Link
                to="/register"
                className="rounded-lg bg-primary px-4 py-1.5 text-sm font-medium text-white transition-colors hover:bg-primary/90"
              >
                Get Started
              </Link>
            </div>
          )}

          {/* Mobile menu button */}
          <button
            className="flex md:hidden items-center justify-center h-9 w-9 rounded-lg hover:bg-accent"
            onClick={() => setMobileOpen(prev => !prev)}
          >
            {mobileOpen ? <X className="h-5 w-5" /> : <Menu className="h-5 w-5" />}
          </button>
        </div>
      </nav>

      {/* ── Mobile Menu ──────────────────────── */}
      {mobileOpen && (
        <div className="md:hidden border-t border-border bg-background animate-slide-down">
          <div className="space-y-1 px-4 py-3">
            {!isAuthenticated && (
              <>
                <Link to="/login"    onClick={() => setMobileOpen(false)} className="block rounded-md px-3 py-2 text-sm hover:bg-accent">Login</Link>
                <Link to="/register" onClick={() => setMobileOpen(false)} className="block rounded-md px-3 py-2 text-sm font-medium text-primary hover:bg-accent">Get Started</Link>
              </>
            )}
            {isAuthenticated && (
              <>
                <Link to={dashboardPath} onClick={() => setMobileOpen(false)} className="block rounded-md px-3 py-2 text-sm hover:bg-accent">Dashboard</Link>
                <button onClick={() => { setMobileOpen(false); handleLogout() }} className="block w-full text-left rounded-md px-3 py-2 text-sm text-destructive hover:bg-destructive/10">Logout</button>
              </>
            )}
          </div>
        </div>
      )}
    </header>
  )
}