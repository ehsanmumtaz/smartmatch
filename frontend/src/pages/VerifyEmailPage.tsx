import { useEffect, useState } from 'react'
import { Link, useSearchParams, useNavigate } from 'react-router-dom'
import { CheckCircle2, XCircle, BrainCircuit } from 'lucide-react'
import authService from '@/services/authService'
import { useAuth } from '@/contexts/AuthContext'
import { LoadingSpinner } from '@/components/common/LoadingSpinner'

export default function VerifyEmailPage() {
  const [params]     = useSearchParams()
  const { updateUser } = useAuth()
  const navigate     = useNavigate()
  const [state, setState] = useState<'loading' | 'success' | 'error'>('loading')
  const [message, setMessage] = useState('')

  useEffect(() => {
    const token = params.get('token')
    if (!token) {
      setState('error')
      setMessage('No verification token found in the URL.')
      return
    }

    authService.verifyEmail(token)
      .then(res => {
        setState('success')
        setMessage(res.message || 'Email verified successfully!')
        if (res.user) updateUser(res.user)
        // Auto-redirect after 3 seconds
        setTimeout(() => {
          const role = res.user?.role
          navigate(role === 'employer' ? '/dashboard/employer' : '/dashboard/seeker')
        }, 3000)
      })
      .catch(err => {
        setState('error')
        setMessage(
          err?.response?.data?.error ||
          'Verification failed. The link may have expired.'
        )
      })
  }, [])

  return (
    <div className="min-h-screen bg-muted/30 flex items-center justify-center px-4">
      <div className="w-full max-w-md text-center animate-fade-in">
        <Link to="/" className="inline-flex items-center gap-2 font-display font-bold text-xl mb-8">
          <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-primary">
            <BrainCircuit className="h-5 w-5 text-white" />
          </div>
          SmartMatch
        </Link>

        <div className="rounded-2xl border border-border bg-card p-8 shadow-sm">
          {state === 'loading' && (
            <div className="flex flex-col items-center gap-4">
              <LoadingSpinner size="lg" />
              <h1 className="font-display text-xl font-bold">Verifying your email...</h1>
              <p className="text-sm text-muted-foreground">Please wait a moment.</p>
            </div>
          )}

          {state === 'success' && (
            <div className="flex flex-col items-center gap-4">
              <div className="flex h-16 w-16 items-center justify-center rounded-full bg-green-100 dark:bg-green-950/40">
                <CheckCircle2 className="h-9 w-9 text-green-600 dark:text-green-400" />
              </div>
              <h1 className="font-display text-2xl font-bold">Email Verified!</h1>
              <p className="text-sm text-muted-foreground">{message}</p>
              <p className="text-xs text-muted-foreground">Redirecting to your dashboard...</p>
            </div>
          )}

          {state === 'error' && (
            <div className="flex flex-col items-center gap-4">
              <div className="flex h-16 w-16 items-center justify-center rounded-full bg-red-100 dark:bg-red-950/40">
                <XCircle className="h-9 w-9 text-red-600 dark:text-red-400" />
              </div>
              <h1 className="font-display text-2xl font-bold">Verification Failed</h1>
              <p className="text-sm text-muted-foreground">{message}</p>
              <Link
                to="/login"
                className="mt-2 inline-flex items-center justify-center w-full rounded-lg bg-primary py-2.5 text-sm font-semibold text-white hover:bg-primary/90 transition-colors"
              >
                Go to Login
              </Link>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}