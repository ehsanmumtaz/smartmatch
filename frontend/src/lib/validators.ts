import { z } from 'zod'

// ─────────────────────────────────────────
// Email — matches SRS valid examples:
//   ahmed@gmail.com  user@yahoo.com  student@comsats.edu.pk
//
// Rejects:
//   examplecom        (no @)
//   example@gmail     (no TLD)
//   @gmail.com        (no local part)
//   ahmed@@gmail.com  (double @)
// ─────────────────────────────────────────

const EMAIL_REGEX = /^[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}$/

export const emailField = z
  .string()
  .min(1, 'Email address is required.')
  .regex(
    EMAIL_REGEX,
    'Please enter a valid email address (e.g., example@gmail.com).',
  )

// ─────────────────────────────────────────
// Password — reused by register + change-password
// ─────────────────────────────────────────

export const passwordField = z
  .string()
  .min(8, 'Password must be at least 8 characters.')
  .regex(/\d/, 'Password must contain at least one number.')