import { Link } from 'react-router-dom'
import { BrainCircuit, Home } from 'lucide-react'

export default function NotFound() {
  return (
    <div className="min-h-screen bg-background flex flex-col items-center justify-center px-4 text-center">
      <div className="flex h-16 w-16 items-center justify-center rounded-2xl bg-primary/10 text-primary mb-6">
        <BrainCircuit className="h-8 w-8" />
      </div>
      <h1 className="font-display text-6xl font-bold text-primary">404</h1>
      <h2 className="font-display text-2xl font-bold mt-2">Page Not Found</h2>
      <p className="text-muted-foreground mt-3 max-w-sm">
        The page you're looking for doesn't exist or has been moved.
      </p>
      <Link
        to="/"
        className="mt-6 inline-flex items-center gap-2 rounded-lg bg-primary px-6 py-2.5 text-sm font-semibold text-white hover:bg-primary/90 transition-colors"
      >
        <Home className="h-4 w-4" />
        Back to Home
      </Link>
    </div>
  )
}