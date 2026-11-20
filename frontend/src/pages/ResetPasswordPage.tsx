import { useState } from 'react'
import { Link, useNavigate, useSearchParams } from 'react-router-dom'
import { BrainCircuit, Eye, EyeOff, CheckCircle2 } from 'lucide-react'
import { useForm } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { z } from 'zod'
import authService from '@/services/authService'
import { LoadingSpinner } from '@/components/common/LoadingSpinner'
import { ThemeToggle } from '@/components/common/ThemeToggle'

const schema = z.object({
  new_password:  z.string().min(8, 'Password must be at least 8 characters'),
  new_password2: z.string(),
}).refine(d => d.new_password === d.new_password2, {
  message: 'Passwords do not match',
  path: ['new_password2'],
})

type FormData = z.infer<typeof schema>

export default function ResetPasswordPage() {
  const [params]   = useSearchParams()
  const navigate   = useNavigate()
  const [showPw, setShowPw] = useState(false)
  const [done, setDone]     = useState(false)

  const { register, handleSubmit, setError, formState: { errors, isSubmitting } } = useForm<FormData>({
    resolver: zodResolver(schema),
  })

  const onSubmit = async (data: FormData) => {
    const token = params.get('token') || ''
    try {
      await authService.confirmPasswordReset(token, data.new_password, data.new_password2)
      setDone(true)
      setTimeout(() => navigate('/login'), 3000)
    } catch (err: unknown) {
      const error = err as { response?: { data?: { error?: string } } }
      setError('root', { message: error?.response?.data?.error || 'Reset failed. The link may have expired.' })
    }
  }

  return (
    <div className="min-h-screen bg-muted/30 flex flex-col">
      <div className="flex items-center justify-between px-6 py-4">
        <Link to="/" className="flex items-center gap-2 font-display font-bold text-lg">
          <div className="flex h-7 w-7 items-center justify-center rounded-md bg-primary">
            <BrainCircuit className="h-4 w-4 text-white" />
          </div>
          SmartMatch
        </Link>
        <ThemeToggle />
      </div>

      <div className="flex flex-1 items-center justify-center px-4 py-8">
        <div className="w-full max-w-md animate-fade-in">
          <div className="rounded-2xl border border-border bg-card p-8 shadow-sm">
            {!done ? (
              <>
                <h1 className="font-display text-2xl font-bold mb-2">Set New Password</h1>
                <p className="text-sm text-muted-foreground mb-6">Enter your new password below.</p>

                {errors.root && (
                  <div className="mb-4 rounded-lg border border-destructive/30 bg-destructive/10 px-4 py-3 text-sm text-destructive">
                    {errors.root.message}
                  </div>
                )}

                <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
                  <div className="space-y-1.5">
                    <label className="text-sm font-medium">New Password</label>
                    <div className="relative">
                      <input
                        type={showPw ? 'text' : 'password'}
                        className="w-full rounded-lg border border-input bg-background px-3.5 py-2.5 pr-10 text-sm focus:outline-none focus:ring-2 focus:ring-ring"
                        {...register('new_password')}
                      />
                      <button type="button" onClick={() => setShowPw(s => !s)} className="absolute right-3 top-1/2 -translate-y-1/2 text-muted-foreground">
                        {showPw ? <EyeOff className="h-4 w-4" /> : <Eye className="h-4 w-4" />}
                      </button>
                    </div>
                    {errors.new_password && <p className="text-xs text-destructive">{errors.new_password.message}</p>}
                  </div>

                  <div className="space-y-1.5">
                    <label className="text-sm font-medium">Confirm New Password</label>
                    <input
                      type={showPw ? 'text' : 'password'}
                      className="w-full rounded-lg border border-input bg-background px-3.5 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-ring"
                      {...register('new_password2')}
                    />
                    {errors.new_password2 && <p className="text-xs text-destructive">{errors.new_password2.message}</p>}
                  </div>

                  <button
                    type="submit"
                    disabled={isSubmitting}
                    className="w-full flex items-center justify-center gap-2 rounded-lg bg-primary py-2.5 text-sm font-semibold text-white hover:bg-primary/90 disabled:opacity-60 transition-colors"
                  >
                    {isSubmitting && <LoadingSpinner size="sm" />}
                    {isSubmitting ? 'Resetting...' : 'Reset Password'}
                  </button>
                </form>
              </>
            ) : (
              <div className="text-center">
                <div className="mx-auto mb-4 flex h-16 w-16 items-center justify-center rounded-full bg-green-100 dark:bg-green-950/40">
                  <CheckCircle2 className="h-9 w-9 text-green-600 dark:text-green-400" />
                </div>
                <h1 className="font-display text-xl font-bold">Password Reset!</h1>
                <p className="mt-3 text-sm text-muted-foreground">
                  Your password has been changed successfully. Redirecting to login...
                </p>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  )
}