import { Navigate } from 'react-router-dom'
import { useAuth } from '@/contexts/AuthContext'
import { PageLoader } from '@/components/common/LoadingSpinner'
import type { UserRole } from '@/types'

interface Props {
  children:     React.ReactNode
  allowedRole?: UserRole
}

export function ProtectedRoute({ children, allowedRole }: Props) {
  const { user, isAuthenticated, isLoading } = useAuth()

  if (isLoading) return <PageLoader />

  if (!isAuthenticated) {
    return <Navigate to="/login" replace />
  }

  // Admin bypasses all role restrictions — can access any page
  if (user?.role === 'admin' || user?.is_staff) {
    return <>{children}</>
  }

  if (allowedRole && user?.role !== allowedRole) {
    const redirect = user?.role === 'employer'
      ? '/dashboard/employer'
      : '/dashboard/seeker'
    return <Navigate to={redirect} replace />
  }

  return <>{children}</>
}