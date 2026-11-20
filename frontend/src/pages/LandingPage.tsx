import { Link } from 'react-router-dom'
import {
  BrainCircuit, Upload, Sparkles, BarChart3,
  CheckCircle, ArrowRight, Users, Briefcase,
  Zap, Shield, Target, ChevronRight,
} from 'lucide-react'
import { Navbar } from '@/components/common/Navbar'
import { cn } from '@/lib/utils'

// ── Mock match card for hero section ──────────────────────
function MockMatchCard() {
  return (
    <div className="rounded-xl border border-border bg-card shadow-xl p-5 w-full max-w-sm">
      <div className="flex items-start justify-between gap-3">
        <div className="flex-1 min-w-0">
          <h3 className="font-display font-semibold text-sm truncate">Senior Python Developer</h3>
          <p className="text-xs text-muted-foreground mt-0.5">Systems Limited • Lahore</p>
          <div className="mt-2 flex gap-1.5">
            <span className="rounded-full bg-muted px-2 py-0.5 text-xs">Full-Time</span>
            <span className="rounded-full bg-muted px-2 py-0.5 text-xs">Mid-Level</span>
          </div>
        </div>
        {/* Score Ring */}
        <div className="flex h-14 w-14 shrink-0 items-center justify-center rounded-full border-4 border-green-500 bg-green-50 dark:bg-green-950/30">
          <span className="font-display font-bold text-green-600 text-sm">87%</span>
        </div>
      </div>

      <div className="my-3 h-px bg-border" />

      {/* SHAP explanation */}
      <div>
        <div className="flex items-center gap-1.5 mb-2">
          <Sparkles className="h-3.5 w-3.5 text-primary" />
          <span className="text-xs font-semibold text-primary">Why this score?</span>
        </div>
        <div className="space-y-1.5">
          {[
            { skill: 'Python',  value: 0.20, positive: true },
            { skill: 'Django',  value: 0.20, positive: true },
            { skill: 'Docker',  value: -0.08, positive: false },
          ].map(({ skill, value, positive }) => (
            <div key={skill} className="flex items-center gap-2 text-xs">
              <span className="w-16 text-muted-foreground shrink-0">{skill}</span>
              <div className="flex-1 h-1.5 rounded-full bg-muted overflow-hidden">
                <div
                  className={cn('h-full rounded-full', positive ? 'bg-green-500' : 'bg-red-400')}
                  style={{ width: `${Math.abs(value) * 500}%` }}
                />
              </div>
              <span className={cn('w-10 text-right font-medium', positive ? 'text-green-600' : 'text-red-500')}>
                {positive ? '+' : ''}{value.toFixed(2)}
              </span>
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}

// ── Feature Card ──────────────────────────────────────────
function FeatureCard({ icon, title, description }: { icon: React.ReactNode; title: string; description: string }) {
  return (
    <div className="group rounded-xl border border-border bg-card p-6 transition-all hover:shadow-md hover:border-primary/30">
      <div className="mb-4 flex h-11 w-11 items-center justify-center rounded-lg bg-primary/10 text-primary group-hover:bg-primary group-hover:text-white transition-colors">
        {icon}
      </div>
      <h3 className="font-display font-semibold text-foreground mb-2">{title}</h3>
      <p className="text-sm text-muted-foreground leading-relaxed">{description}</p>
    </div>
  )
}

// ── Step Card ─────────────────────────────────────────────
function StepCard({ num, icon, title, desc }: { num: string; icon: React.ReactNode; title: string; desc: string }) {
  return (
    <div className="flex flex-col items-center text-center">
      <div className="relative mb-4">
        <div className="flex h-16 w-16 items-center justify-center rounded-2xl bg-primary/10 text-primary">
          {icon}
        </div>
        <div className="absolute -top-2 -right-2 flex h-6 w-6 items-center justify-center rounded-full bg-primary text-white text-xs font-bold font-display">
          {num}
        </div>
      </div>
      <h3 className="font-display font-semibold mb-2">{title}</h3>
      <p className="text-sm text-muted-foreground max-w-xs">{desc}</p>
    </div>
  )
}

export default function LandingPage() {
  return (
    <div className="min-h-screen bg-background">
      <Navbar variant="landing" />

      {/* ── HERO ──────────────────────────────── */}
      <section className="relative overflow-hidden py-20 sm:py-28">
        {/* Background decoration */}
        <div className="absolute inset-0 -z-10">
          <div className="absolute top-0 right-0 h-[500px] w-[500px] rounded-full bg-primary/5 blur-3xl" />
          <div className="absolute bottom-0 left-0 h-[400px] w-[400px] rounded-full bg-violet-500/5 blur-3xl" />
        </div>

        <div className="mx-auto max-w-7xl px-4 sm:px-6">
          <div className="grid gap-12 lg:grid-cols-2 lg:items-center">

            {/* Left — Text */}
            <div className="animate-fade-in">
              <div className="mb-4 inline-flex items-center gap-2 rounded-full border border-primary/20 bg-primary/5 px-4 py-1.5 text-sm text-primary">
                <Zap className="h-3.5 w-3.5" />
                AI-Powered Job Matching for Pakistan
              </div>
              <h1 className="font-display text-4xl font-bold leading-tight sm:text-5xl lg:text-6xl">
                Find Jobs That{' '}
                <span className="gradient-text">Actually Match</span>{' '}
                Your Skills
              </h1>
              <p className="mt-6 text-lg text-muted-foreground leading-relaxed max-w-lg">
                SmartMatch uses Sentence-BERT and explainable AI to semantically
                understand your resume and rank IT jobs by how well they match
                — with SHAP explanations showing exactly why.
              </p>

              <div className="mt-8 flex flex-wrap gap-3">
                <Link
                  to="/register?role=job_seeker"
                  className="flex items-center gap-2 rounded-lg bg-primary px-6 py-3 text-sm font-semibold text-white transition-colors hover:bg-primary/90"
                >
                  Upload Your Resume
                  <ArrowRight className="h-4 w-4" />
                </Link>
                <Link
                  to="/register?role=employer"
                  className="flex items-center gap-2 rounded-lg border border-border bg-card px-6 py-3 text-sm font-semibold transition-colors hover:bg-accent"
                >
                  <Briefcase className="h-4 w-4" />
                  Post a Job
                </Link>
              </div>

              {/* Trust signals */}
              <div className="mt-8 flex flex-wrap items-center gap-4 text-xs text-muted-foreground">
                {['Semantic Understanding', 'Explainable AI', 'Pakistan IT Jobs'].map(label => (
                  <div key={label} className="flex items-center gap-1.5">
                    <CheckCircle className="h-3.5 w-3.5 text-green-500" />
                    {label}
                  </div>
                ))}
              </div>
            </div>

            {/* Right — Demo Card */}
            <div className="flex justify-center animate-slide-up lg:justify-end">
              <div className="relative">
                <MockMatchCard />
                {/* Floating badge */}
                <div className="absolute -top-4 -left-4 rounded-xl border border-border bg-card shadow-lg px-4 py-2">
                  <div className="flex items-center gap-2">
                    <div className="h-2 w-2 rounded-full bg-green-500 animate-pulse" />
                    <span className="text-xs font-medium">AI Matching Active</span>
                  </div>
                </div>
                <div className="absolute -bottom-4 -right-4 rounded-xl border border-border bg-card shadow-lg px-4 py-2">
                  <span className="text-xs font-medium text-muted-foreground">Powered by </span>
                  <span className="text-xs font-semibold text-primary">SBERT + SHAP</span>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* ── STATS ────────────────────────────── */}
      <section className="border-y border-border bg-muted/30 py-10">
        <div className="mx-auto max-w-7xl px-4 sm:px-6">
          <div className="grid grid-cols-2 gap-6 sm:grid-cols-4">
            {[
              { value: '500+', label: 'IT Skills in Taxonomy' },
              { value: 'SBERT', label: 'Semantic AI Model' },
              { value: 'SHAP', label: 'Explainability Engine' },
              { value: '100%', label: 'Free for Job Seekers' },
            ].map(({ value, label }) => (
              <div key={label} className="text-center">
                <div className="font-display text-2xl font-bold text-primary sm:text-3xl">{value}</div>
                <div className="mt-1 text-sm text-muted-foreground">{label}</div>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* ── HOW IT WORKS ─────────────────────── */}
      <section id="how-it-works" className="py-20">
        <div className="mx-auto max-w-7xl px-4 sm:px-6">
          <div className="text-center mb-12">
            <h2 className="font-display text-3xl font-bold sm:text-4xl">How SmartMatch Works</h2>
            <p className="mt-4 text-muted-foreground max-w-xl mx-auto">
              Three steps from resume to ranked matches — powered by transformer AI
            </p>
          </div>

          <div className="grid gap-10 sm:grid-cols-3 relative">
            {/* Connector line (desktop) */}
            <div className="absolute top-8 left-1/4 right-1/4 hidden h-0.5 bg-border sm:block" />

            <StepCard
              num="1"
              icon={<Upload className="h-7 w-7" />}
              title="Upload Your Resume"
              desc="Upload your PDF resume. Our NLP pipeline extracts skills using SpaCy, NLTK, and a 500+ IT skill taxonomy."
            />
            <StepCard
              num="2"
              icon={<BrainCircuit className="h-7 w-7" />}
              title="AI Semantic Matching"
              desc="Sentence-BERT encodes your resume and all job descriptions into 384-dimensional meaning vectors. Context-based weights adapt per job."
            />
            <StepCard
              num="3"
              icon={<BarChart3 className="h-7 w-7" />}
              title="Understand Your Score"
              desc="SHAP explains exactly which skills helped or hurt your score. No black box — see Python +0.20, Docker -0.08."
            />
          </div>
        </div>
      </section>

      {/* ── FEATURES ─────────────────────────── */}
      <section id="features" className="py-20 bg-muted/20">
        <div className="mx-auto max-w-7xl px-4 sm:px-6">
          <div className="text-center mb-12">
            <h2 className="font-display text-3xl font-bold sm:text-4xl">Why SmartMatch?</h2>
            <p className="mt-4 text-muted-foreground">
              Beyond keyword matching — understanding the actual meaning of your skills
            </p>
          </div>

          <div className="grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
            <FeatureCard
              icon={<BrainCircuit className="h-5 w-5" />}
              title="Semantic Understanding"
              description="Keyword matching fails when your resume says 'Machine Learning' but the job says 'AI Developer'. SBERT understands they mean the same thing."
            />
            <FeatureCard
              icon={<BarChart3 className="h-5 w-5" />}
              title="Explainable AI (SHAP)"
              description="Every match score comes with a clear explanation. See exactly which skills boosted your score and which ones are gaps to fill."
            />
            <FeatureCard
              icon={<Target className="h-5 w-5" />}
              title="Context-Based Weights"
              description="A senior role emphasizing '8+ years experience' gets higher experience weighting automatically. No fixed formulas — purely context-driven."
            />
            <FeatureCard
              icon={<Sparkles className="h-5 w-5" />}
              title="Career Roadmap"
              description="Pick a target IT role and see your skill gaps ranked by importance. Get free learning resources for each missing skill."
            />
            <FeatureCard
              icon={<Users className="h-5 w-5" />}
              title="For Employers"
              description="Post jobs and get AI-ranked candidates. See match scores and SHAP breakdowns for every applicant — saving hours of screening."
            />
            <FeatureCard
              icon={<Shield className="h-5 w-5" />}
              title="Pakistan IT Focused"
              description="Built specifically for Pakistan's IT job market. Jobs from employer listings, Rozee.pk, Mustakbil.com, and Kaggle datasets."
            />
          </div>
        </div>
      </section>

      {/* ── FOR EMPLOYERS ────────────────────── */}
      <section id="for-employers" className="py-20">
        <div className="mx-auto max-w-7xl px-4 sm:px-6">
          <div className="rounded-2xl border border-border bg-card p-8 sm:p-12">
            <div className="grid gap-8 lg:grid-cols-2 lg:items-center">
              <div>
                <div className="mb-4 inline-flex items-center gap-2 rounded-full bg-primary/10 px-3 py-1 text-sm text-primary">
                  <Briefcase className="h-3.5 w-3.5" />
                  For Employers
                </div>
                <h2 className="font-display text-2xl font-bold sm:text-3xl">
                  Find the Best Candidates — Ranked by AI
                </h2>
                <p className="mt-4 text-muted-foreground">
                  Post your job listing and let SmartMatch rank applicants by semantic compatibility.
                  Stop screening unqualified candidates — see match scores and skill breakdowns instantly.
                </p>
                <Link
                  to="/register?role=employer"
                  className="mt-6 inline-flex items-center gap-2 rounded-lg bg-primary px-6 py-3 text-sm font-semibold text-white hover:bg-primary/90 transition-colors"
                >
                  Post a Job Free
                  <ChevronRight className="h-4 w-4" />
                </Link>
              </div>

              <div className="grid grid-cols-2 gap-4">
                {[
                  { icon: <Target className="h-5 w-5" />,    title: 'AI-Ranked Candidates',  desc: 'Applicants sorted by match score' },
                  { icon: <BarChart3 className="h-5 w-5" />, title: 'SHAP Breakdowns',        desc: 'See why each candidate scored' },
                  { icon: <Zap className="h-5 w-5" />,       title: 'Instant Matching',       desc: 'Scores computed on application' },
                  { icon: <Shield className="h-5 w-5" />,    title: 'Skill Gap Analysis',     desc: 'Identify missing competencies' },
                ].map(({ icon, title, desc }) => (
                  <div key={title} className="rounded-lg border border-border bg-background p-4">
                    <div className="mb-2 text-primary">{icon}</div>
                    <p className="font-semibold text-sm">{title}</p>
                    <p className="text-xs text-muted-foreground mt-1">{desc}</p>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* ── CTA ──────────────────────────────── */}
      <section className="py-20 bg-primary">
        <div className="mx-auto max-w-4xl px-4 sm:px-6 text-center">
          <h2 className="font-display text-3xl font-bold text-white sm:text-4xl">
            Ready to Find Your Perfect IT Job?
          </h2>
          <p className="mt-4 text-primary-foreground/80 max-w-xl mx-auto">
            Upload your resume and see AI-matched jobs with SHAP explanations in under 30 seconds.
          </p>
          <div className="mt-8 flex flex-wrap justify-center gap-4">
            <Link
              to="/register"
              className="rounded-lg bg-white px-8 py-3 text-sm font-semibold text-primary hover:bg-white/90 transition-colors"
            >
              Get Started Free
            </Link>
            <Link
              to="/login"
              className="rounded-lg border border-white/30 px-8 py-3 text-sm font-semibold text-white hover:bg-white/10 transition-colors"
            >
              Already have an account?
            </Link>
            <Link to="/jobs"
              className="flex items-center gap-1.5 rounded-xl border-2 border-white/70 px-6 py-3 text-sm font-semibold text-white hover:bg-white/20 transition-colors">
              <Briefcase className="h-4 w-4" />
              Browse Jobs
            </Link>
          </div>
        </div>
      </section>

      {/* ── FOOTER ───────────────────────────── */}
      <footer className="border-t border-border bg-card py-10">
        <div className="mx-auto max-w-7xl px-4 sm:px-6">
          <div className="flex flex-col items-center justify-between gap-4 sm:flex-row">
            <div className="flex items-center gap-2 font-display font-bold">
              <div className="flex h-7 w-7 items-center justify-center rounded-md bg-primary">
                <BrainCircuit className="h-4 w-4 text-white" />
              </div>
              SmartMatch
            </div>
            <p className="text-center text-xs text-muted-foreground">
              Final Year Project — COMSATS University Islamabad, Wah Campus (2025-26)
            </p>
            <div className="flex gap-4 text-xs text-muted-foreground">
              <Link to="/login"    className="hover:text-foreground transition-colors">Login</Link>
              <Link to="/register" className="hover:text-foreground transition-colors">Register</Link>
            </div>
          </div>
        </div>
      </footer>
    </div>
  )
}