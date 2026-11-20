import { clsx, type ClassValue } from 'clsx'
import { twMerge } from 'tailwind-merge'

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs))
}

export function getScoreColor(score: number | null): string {
  if (!score) return 'grey'
  if (score >= 70) return 'green'
  if (score >= 40) return 'amber'
  return 'red'
}

export function getScoreClass(score: number | null): string {
  if (!score) return 'text-muted-foreground bg-muted'
  if (score >= 70) return 'score-green'
  if (score >= 40) return 'score-amber'
  return 'score-red'
}

export function formatDate(dateStr: string): string {
  return new Date(dateStr).toLocaleDateString('en-PK', {
    year:  'numeric',
    month: 'short',
    day:   'numeric',
  })
}

export function truncate(str: string, length: number): string {
  if (str.length <= length) return str
  return str.slice(0, length) + '...'
}