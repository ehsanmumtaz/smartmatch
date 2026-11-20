import { useState, useEffect } from 'react'
import { Link, useNavigate, useSearchParams } from 'react-router-dom'
import { Eye, EyeOff, BrainCircuit, Briefcase, Building2, CheckCircle2 } from 'lucide-react'
import { useForm } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { z } from 'zod'
import authService from '@/services/authService'
import { ThemeToggle } from '@/components/common/ThemeToggle'
import { LoadingSpinner } from '@/components/common/LoadingSpinner'
import { emailField, passwordField } from '@/lib/validators'
import { cn } from '@/lib/utils'

const schema = z.object({
  first_name: z.string().min(2, 'First name must be at least 2 characters.'),
  last_name:  z.string().min(2, 'Last name must be at least 2 characters.'),
  email:      emailField,
  password:   passwordField,
  password2:  z.string(),
}).refine(d => d.password === d.password2, {
  message: 'Passwords do not match.',
  path:    ['password2'],
})

type FormData = z.infer<typeof schema>

export default function RegisterPage() {
  const [params]              = useSearchParams()
  const [role, setRole]       = useState<'job_seeker' | 'employer'>('job_seeker')
  const [showPw, setShowPw]   = useState(false)
  const [success, setSuccess] = useState(false)
  const [registeredEmail, setRegisteredEmail] = useState('')

  const {
    register,
    handleSubmit,
    setError,
    formState: { errors, isSubmitting },
  } = useForm<FormData>({
    resolver: zodResolver(schema),
    mode:     'onTouched',
  })

  useEffect(() => {
    if (params.get('role') === 'employer') setRole('employer')
  }, [params])

  const onSubmit = async (data: FormData) => {
    try {
      await authService.register({ ...data, role })
      setRegisteredEmail(data.email)
      setSuccess(true)
    } catch (err: unknown) {
      const error = err as { response?: { data?: { errors?: Record<string, string[]> } } }
      const apiErrors = error?.response?.data?.errors
      if (apiErrors) {
        Object.entries(apiErrors).forEach(([field, messages]) => {
          setError(field as keyof FormData, { message: messages[0] })
        })
      } else {
        setError('root', { message: 'Registration failed. Please try again.' })
      }
    }
  }

  if (success) {
    return (
      <div className="min-h-screen bg-muted/30 flex items-center justify-center px-4">
        <div className="w-full max-w-md text-center animate-fade-in">
          <div className="rounded-2xl border border-border bg-card p-8 shadow-sm">
            <div className="mx-auto mb-4 flex h-16 w-16 items-center justify-center rounded-full bg-green-100 text-green-600 dark:bg-green-950/40 dark:text-green-400">
              <CheckCircle2 className="h-8 w-8" />
            </div>
            <h1 className="font-display text-2xl font-bold">Account Created!</h1>
            <p className="mt-3 text-sm text-muted-foreground">
              We sent a verification email to{' '}
              <span className="font-semibold text-foreground">{registeredEmail}</span>.
              Please check your inbox and click the verification link to activate your account.
            </p>
            <Link
              to="/login"
              className="mt-6 inline-flex items-center justify-center w-full rounded-lg bg-primary py-2.5 text-sm font-semibold text-white hover:bg-primary/90 transition-colors"
            >
              Go to Login
            </Link>
            <p className="mt-3 text-xs text-muted-foreground">
              Didn&apos;t receive it?{' '}
              <button
                onClick={() => authService.resendVerification(registeredEmail)}
                className="text-primary hover:underline"
              >
                Resend email
              </button>
            </p>
          </div>
        </div>
      </div>
    )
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
            <div className="mb-6 text-center">
              <h1 className="font-display text-2xl font-bold">Create Your Account</h1>
              <p className="mt-1 text-sm text-muted-foreground">Join SmartMatch — free for job seekers</p>
            </div>

            {/* Role Selector */}
            <div className="mb-6 grid grid-cols-2 gap-3">
              {([
                { val: 'job_seeker', label: 'Job Seeker', desc: 'Find AI-matched jobs',   icon: Briefcase },
                { val: 'employer',   label: 'Employer',   desc: 'Post jobs & find talent', icon: Building2 },
              ] as const).map(({ val, label, desc, icon: Icon }) => (
                <button
                  key={val}
                  type="button"
                  onClick={() => setRole(val)}
                  className={cn(
                    'flex flex-col items-start rounded-xl border p-4 text-left transition-all',
                    role === val
                      ? 'border-primary bg-primary/5 ring-1 ring-primary/40'
                      : 'border-border hover:border-primary/30',
                  )}
                >
                  <Icon className={cn('h-5 w-5 mb-2', role === val ? 'text-primary' : 'text-muted-foreground')} />
                  <span className="text-sm font-semibold">{label}</span>
                  <span className="text-xs text-muted-foreground">{desc}</span>
                </button>
              ))}
            </div>

            {errors.root && (
              <div className="mb-4 rounded-lg border border-destructive/30 bg-destructive/10 px-4 py-3 text-sm text-destructive">
                {errors.root.message}
              </div>
            )}

            <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
              {/* Name row */}
              <div className="grid grid-cols-2 gap-3">
                <div className="space-y-1.5">
                  <label className="text-sm font-medium">First Name</label>
                  <input
                    type="text"
                    placeholder="Ahmed"
                    className="w-full rounded-lg border border-input bg-background px-3.5 py-2.5 text-sm placeholder:text-muted-foreground focus:outline-none focus:ring-2 focus:ring-ring"
                    {...register('first_name')}
                  />
                  {errors.first_name && (
                    <p className="text-xs text-destructive">{errors.first_name.message}</p>
                  )}
                </div>
                <div className="space-y-1.5">
                  <label className="text-sm font-medium">Last Name</label>
                  <input
                    type="text"
                    placeholder="Khan"
                    className="w-full rounded-lg border border-input bg-background px-3.5 py-2.5 text-sm placeholder:text-muted-foreground focus:outline-none focus:ring-2 focus:ring-ring"
                    {...register('last_name')}
                  />
                  {errors.last_name && (
                    <p className="text-xs text-destructive">{errors.last_name.message}</p>
                  )}
                </div>
              </div>

              {/* Email */}
              <div className="space-y-1.5">
                <label className="text-sm font-medium">Email Address</label>
                <input
                  type="email"
                  placeholder="you@example.com"
                  className="w-full rounded-lg border border-input bg-background px-3.5 py-2.5 text-sm placeholder:text-muted-foreground focus:outline-none focus:ring-2 focus:ring-ring"
                  {...register('email')}
                />
                {errors.email && (
                  <p className="text-xs text-destructive">{errors.email.message}</p>
                )}
              </div>

              {/* Password */}
              <div className="space-y-1.5">
                <label className="text-sm font-medium">Password</label>
                <div className="relative">
                  <input
                    type={showPw ? 'text' : 'password'}
                    placeholder="Min. 8 characters with a number"
                    className="w-full rounded-lg border border-input bg-background px-3.5 py-2.5 pr-10 text-sm focus:outline-none focus:ring-2 focus:ring-ring"
                    {...register('password')}
                  />
                  <button
                    type="button"
                    onClick={() => setShowPw(s => !s)}
                    className="absolute right-3 top-1/2 -translate-y-1/2 text-muted-foreground hover:text-foreground"
                  >
                    {showPw ? <EyeOff className="h-4 w-4" /> : <Eye className="h-4 w-4" />}
                  </button>
                </div>
                {errors.password && (
                  <p className="text-xs text-destructive">{errors.password.message}</p>
                )}
              </div>

              {/* Confirm Password */}
              <div className="space-y-1.5">
                <label className="text-sm font-medium">Confirm Password</label>
                <input
                  type={showPw ? 'text' : 'password'}
                  placeholder="Repeat your password"
                  className="w-full rounded-lg border border-input bg-background px-3.5 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-ring"
                  {...register('password2')}
                />
                {errors.password2 && (
                  <p className="text-xs text-destructive">{errors.password2.message}</p>
                )}
              </div>

              <button
                type="submit"
                disabled={isSubmitting}
                className="w-full flex items-center justify-center gap-2 rounded-lg bg-primary py-2.5 text-sm font-semibold text-white hover:bg-primary/90 disabled:opacity-60 disabled:cursor-not-allowed transition-colors"
              >
                {isSubmitting && <LoadingSpinner size="sm" />}
                {isSubmitting ? 'Creating Account...' : 'Create Account'}
              </button>
            </form>

            <p className="mt-5 text-center text-sm text-muted-foreground">
              Already have an account?{' '}
              <Link to="/login" className="font-semibold text-primary hover:underline">Login</Link>
            </p>
          </div>
        </div>
      </div>
    </div>
  )
}