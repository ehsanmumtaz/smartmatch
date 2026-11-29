import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom'
import { Toaster } from 'sonner'
import { ThemeProvider } from '@/contexts/ThemeContext'
import { AuthProvider, useAuth } from '@/contexts/AuthContext'
import { ProtectedRoute } from '@/components/auth/ProtectedRoute'
import { PageLoader } from '@/components/common/LoadingSpinner'
import { AppLayout } from '@/components/common/AppLayout'
import { RouteProgress } from '@/components/common/RouteProgress'

import React, { lazy, Suspense } from 'react'

import LandingPage        from '@/pages/LandingPage'
import LoginPage          from '@/pages/LoginPage'

// Every other page is loaded only when it is opened (code splitting).
// This keeps recharts, chart.js and the dashboards out of the first download.
const RegisterPage = lazy(() => import('@/pages/RegisterPage'))
const VerifyEmailPage = lazy(() => import('@/pages/VerifyEmailPage'))
const ForgotPasswordPage = lazy(() => import('@/pages/ForgotPasswordPage'))
const ResetPasswordPage = lazy(() => import('@/pages/ResetPasswordPage'))
const NotFound = lazy(() => import('@/pages/NotFound'))
const SeekerDashboard = lazy(() => import('@/pages/SeekerDashboard'))
const JobDetailPage = lazy(() => import('@/pages/JobDetailPage'))
const EmployerDashboard = lazy(() => import('@/pages/EmployerDashboard'))
const CVBuilderPage = lazy(() => import('@/pages/CVBuilderPage'))
const SeekerProfilePage = lazy(() => import('@/pages/SeekerProfilePage'))
const EmployerProfilePage = lazy(() => import('@/pages/EmployerProfilePage'))
const CareerRoadmapPage = lazy(() => import('@/pages/CareerRoadmapPage'))
const AdminPanel = lazy(() => import('@/pages/AdminPanel'))
const MyApplicationsPage = lazy(() => import('@/pages/MyApplicationsPage'))
const EmployerJobsPage = lazy(() => import('@/pages/EmployerJobsPage'))
const EmployerCandidatesPage = lazy(() => import('@/pages/EmployerCandidatesPage'))
const AdminUsersPage = lazy(() => import('@/pages/AdminUsersPage'))
const AdminSystemStatsPage = lazy(() => import('@/pages/AdminSystemStatsPage'))
const JobsBrowsePage = lazy(() => import('@/pages/JobsBrowsePage'))
const AdminTaxonomyPage = lazy(() => import('@/pages/AdminTaxonomyPage'))
const MessagesPage = lazy(() => import('@/pages/MessagesPage'))


function ComingSoon({ title, phase }: { title: string; phase: string }) {
  const { user } = useAuth()
  const role = user?.role === 'employer' ? 'employer' : 'job_seeker'

  return (
    <AppLayout role={role}>
      <div className="flex h-full items-center justify-center p-8">
        <div className="text-center max-w-sm">
          <div className="mx-auto mb-4 flex h-16 w-16 items-center justify-center rounded-2xl bg-primary/10 text-primary">
            <span className="text-2xl">🚧</span>
          </div>
          <h1 className="font-display text-2xl font-bold">{title}</h1>
          <p className="mt-2 text-sm text-muted-foreground">
            This page is being built in <span className="font-semibold text-primary">{phase}</span>.
            Check back soon!
          </p>
        </div>
      </div>
    </AppLayout>
  )
}

class ErrorBoundary extends React.Component<
  { children: React.ReactNode },
  { hasError: boolean; error: string }
> {
  constructor(props: { children: React.ReactNode }) {
    super(props)
    this.state = { hasError: false, error: '' }
  }
 
  static getDerivedStateFromError(error: Error) {
    return { hasError: true, error: error.message }
  }
 
  componentDidCatch(error: Error, info: React.ErrorInfo) {
    console.error('SmartMatch Error:', error, info)
  }
 
  render() {
    if (this.state.hasError) {
      return (
        <div className="flex h-screen items-center justify-center bg-background p-6">
          <div className="w-full max-w-md text-center space-y-4">
            <div className="flex h-16 w-16 items-center justify-center rounded-full bg-destructive/10 text-destructive mx-auto">
              <span className="text-2xl">⚠️</span>
            </div>
            <h2 className="font-display text-xl font-bold">Something went wrong</h2>
            <p className="text-sm text-muted-foreground">
              An unexpected error occurred. Please refresh the page.
            </p>
            {import.meta.env.DEV && (
              <pre className="text-left text-xs bg-muted p-3 rounded-lg overflow-auto max-h-32 text-destructive">
                {this.state.error}
              </pre>
            )}
            <button
              onClick={() => window.location.reload()}
              className="rounded-lg bg-primary px-6 py-2.5 text-sm font-semibold text-white hover:bg-primary/90 transition-colors"
            >
              Reload Page
            </button>
          </div>
        </div>
      )
    }
    return this.props.children
  }
}

function AppRoutes() {
  const { isAuthenticated, user, isLoading } = useAuth()
  if (isLoading) return <PageLoader />

  const dashboardPath =
  user?.role === 'employer'                       ? '/dashboard/employer' :
  user?.role === 'admin' || user?.is_staff        ? '/admin' :
  '/dashboard/seeker'

  return (
    <Suspense fallback={<PageLoader />}>
    <Routes>
      {/* Public */}
      <Route path="/"                element={<LandingPage />} />
      <Route path="/login"           element={isAuthenticated ? <Navigate to={dashboardPath} replace /> : <LoginPage />} />
      <Route path="/register"        element={isAuthenticated ? <Navigate to={dashboardPath} replace /> : <RegisterPage />} />
      <Route path="/verify-email"    element={<VerifyEmailPage />} />
      <Route path="/forgot-password" element={<ForgotPasswordPage />} />
      <Route path="/reset-password"  element={<ResetPasswordPage />} />
      <Route path="/job/:id"         element={<JobDetailPage />} />

      {/* Seeker routes */}
      <Route path="/dashboard/seeker" element={
        <ProtectedRoute allowedRole="job_seeker">
          <SeekerDashboard />
        </ProtectedRoute>
      } />
      <Route path="/dashboard/seeker/applications" element={
        <ProtectedRoute allowedRole="job_seeker">
           <MyApplicationsPage />
        </ProtectedRoute>
      } />
      <Route path="/dashboard/seeker/roadmap" element={
        <ProtectedRoute allowedRole="job_seeker">
          <CareerRoadmapPage />
        </ProtectedRoute>
      } />
      <Route path="/dashboard/seeker/profile" element={
        <ProtectedRoute allowedRole="job_seeker">
          <SeekerProfilePage />
        </ProtectedRoute>
      } />
      <Route path="/dashboard/seeker/cv-builder" element={
        <ProtectedRoute allowedRole="job_seeker">
          <CVBuilderPage />
        </ProtectedRoute>
      } />
      
      {/* Employer routes */}
      <Route path="/dashboard/employer" element={
        <ProtectedRoute allowedRole="employer">
          <EmployerDashboard />
        </ProtectedRoute>
      } />
      <Route path="/dashboard/employer/jobs" element={
        <ProtectedRoute allowedRole="employer">
          <EmployerJobsPage />
        </ProtectedRoute>
      } />
      <Route path="/dashboard/employer/candidates" element={
        <ProtectedRoute allowedRole="employer">
          <EmployerCandidatesPage />
        </ProtectedRoute>
      } />
      <Route path="/dashboard/employer/profile" element={
        <ProtectedRoute allowedRole="employer">
          <EmployerProfilePage />
        </ProtectedRoute>
      } />
      {/* Messaging routes - accessible to both seeker and employer */}
      <Route path="/messages" element={
        <ProtectedRoute>
          <MessagesPage />
        </ProtectedRoute>
      } />

      <Route path="/messages/:convId" element={
        <ProtectedRoute>
          <MessagesPage />
        </ProtectedRoute>
      } />

      <Route path="/admin" element={
      <ProtectedRoute>
        <AdminPanel />
      </ProtectedRoute>
      } />
      <Route path="/admin/users" element={
      <ProtectedRoute>
        <AdminUsersPage />
      </ProtectedRoute>
      } />
      <Route path="/admin/system" element={
      <ProtectedRoute>
        <AdminSystemStatsPage />
      </ProtectedRoute>
      } />
      <Route path="/jobs" element={<JobsBrowsePage />} />
      <Route path="/admin/taxonomy" element={
        <ProtectedRoute><AdminTaxonomyPage /></ProtectedRoute>
      } />

      <Route path="*" element={<NotFound />} />
    </Routes>
    </Suspense>
  )
}

export default function App() {
  return (
    <BrowserRouter>
      <RouteProgress />
      <ErrorBoundary>
      <ThemeProvider>
        <AuthProvider>
          <AppRoutes />
          <Toaster
            position="top-right"
            richColors
            toastOptions={{ duration: 4000 }}
          />
        </AuthProvider>
      </ThemeProvider>
      </ErrorBoundary>
    </BrowserRouter>
  )
}