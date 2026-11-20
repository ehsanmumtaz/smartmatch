import { useState } from 'react'
import { Link } from 'react-router-dom'
import { BrainCircuit, ArrowLeft, Mail } from 'lucide-react'
import { useForm } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { z } from 'zod'
import authService from '@/services/authService'
import { LoadingSpinner } from '@/components/common/LoadingSpinner'
import { ThemeToggle } from '@/components/common/ThemeToggle'
import { emailField } from '@/lib/validators'

const schema = z.object({
  email: emailField,
})

type FormData = z.infer<typeof schema>

export default function ForgotPasswordPage() {
  const [sent, setSent] = useState(false)

  const {
    register,
    handleSubmit,
    formState: { errors, isSubmitting },
  } = useForm<FormData>({
    resolver: zodResolver(schema),
    mode:     'onTouched',
  })

  const onSubmit = async (data: FormData) => {
    await authService.requestPasswordReset(data.email)
    setSent(true)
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
            {!sent ? (
              <>
                <div className="mb-6">
                  <div className="mb-4 flex h-11 w-11 items-center justify-center rounded-xl bg-primary/10 text-primary">
                    <Mail className="h-5 w-5" />
                  </div>
                  <h1 className="font-display text-2xl font-bold">Forgot Password?</h1>
                  <p className="mt-2 text-sm text-muted-foreground">
                    Enter your email address and we&apos;ll send you a reset link.
                  </p>
                </div>

                <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
                  <div className="space-y-1.5">
                    <label className="text-sm font-medium">Email Address</label>
                    <input
                      type="email"
                      placeholder="you@example.com"
                      className="w-full rounded-lg border border-input bg-background px-3.5 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-ring transition-colors"
                      {...register('email')}
                    />
                    {errors.email && (
                      <p className="text-xs text-destructive">{errors.email.message}</p>
                    )}
                  </div>

                  <button
                    type="submit"
                    disabled={isSubmitting}
                    className="w-full flex items-center justify-center gap-2 rounded-lg bg-primary py-2.5 text-sm font-semibold text-white hover:bg-primary/90 disabled:opacity-60 transition-colors"
                  >
                    {isSubmitting && <LoadingSpinner size="sm" />}
                    {isSubmitting ? 'Sending...' : 'Send Reset Link'}
                  </button>
                </form>
              </>
            ) : (
              <div className="text-center">
                <div className="mx-auto mb-4 flex h-16 w-16 items-center justify-center rounded-full bg-green-100 dark:bg-green-950/40">
                  <Mail className="h-8 w-8 text-green-600 dark:text-green-400" />
                </div>
                <h1 className="font-display text-xl font-bold">Check Your Email</h1>
                <p className="mt-3 text-sm text-muted-foreground">
                  If an account with that email exists, a password reset link has been sent.
                  The link expires in 1 hour.
                </p>
              </div>
            )}

            <Link
              to="/login"
              className="mt-6 flex items-center justify-center gap-1.5 text-sm text-muted-foreground hover:text-foreground transition-colors"
            >
              <ArrowLeft className="h-4 w-4" />
              Back to Login
            </Link>
          </div>
        </div>
      </div>
    </div>
  )
}