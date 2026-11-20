// ─────────────────────────────────────────
// USER TYPES
// ─────────────────────────────────────────

export type UserRole = 'job_seeker' | 'employer' | 'admin'

export interface User {
  id:                number
  email:             string
  first_name:        string
  last_name:         string
  full_name:         string
  role:              UserRole
  phone:             string | null
  location:          string | null
  linkedin_url:      string | null
  summary:           string | null
  profile_photo:     string | null
  is_email_verified: boolean
  is_staff:          boolean        // ← ADD THIS
  is_superuser:      boolean        // ← ADD THIS
  created_at:        string
}

export interface AuthTokens {
  access:  string
  refresh: string
}

// ─────────────────────────────────────────
// JOB TYPES
// ─────────────────────────────────────────

export type JobType       = 'full_time' | 'part_time' | 'contract' | 'internship' | 'remote' | 'hybrid'
export type ExperienceLevel = 'entry' | 'mid' | 'senior' | 'lead'
export type JobStatus     = 'active' | 'paused' | 'closed' | 'pending' | 'rejected'

export interface Job {
  id:                number
  employer:          number | null
  employer_name:     string | null
  employer_email:    string | null
  title:             string
  company:           string
  location:          string
  job_type:          JobType
  experience_level:  ExperienceLevel
  salary_range:      string | null
  description:       string
  required_skills:   string[]
  status:            JobStatus
  source:            string
  applications_count: number
  is_saved:          boolean
  is_applied:        boolean
  created_at:        string
  updated_at:        string
}

export interface JobFormData {
  title:            string
  company:          string
  location:         string
  job_type:         JobType
  experience_level: ExperienceLevel
  salary_range:     string
  description:      string
  required_skills:  string[]
}

// ─────────────────────────────────────────
// APPLICATION TYPES
// ─────────────────────────────────────────

export type ApplicationStatus =
  'applied' | 'saved' | 'shortlisted' | 'interviewing' |
  'rejected' | 'offered' | 'withdrawn'

export interface Application {
  id:               number
  job:              number
  job_details:      Job
  applicant:        number
  applicant_details: User
  status:           ApplicationStatus
  match_score:      number | null
  semantic_score:   number | null
  skill_coverage:   number | null
  shap_explanation: string | null
  applied_at:       string
  updated_at:       string
}

// ─────────────────────────────────────────
// RESUME TYPES
// ─────────────────────────────────────────

export interface ExtractedSkill {
  id:             number
  skill_name:     string
  canonical_name: string
  confidence:     number
  source_section: string
}

export interface ResumeProfile {
  id:                    number
  original_filename:     string | null
  file_size_kb:          number | null
  experience_level:      string
  education_degree:      string | null
  processing_status:     'none' | 'pending' | 'processing' | 'completed' | 'failed'
  error_message:         string | null
  skills:                ExtractedSkill[]
  skills_count:          number
  created_at:            string
  updated_at:            string
}

// ─────────────────────────────────────────
// MATCHING TYPES
// ─────────────────────────────────────────

export interface ShapValue {
  skill:        string
  value:        number
  similarity:   number
  has_skill:    boolean
  matched_with: string | null
}

export interface WeightsUsed {
  skills:     number
  experience: number
  education:  number
  method:     string
}

export interface MatchResult {
  job_id:           number
  title:            string
  company:          string
  location:         string
  job_type:         string
  experience_level: string
  salary_range:     string
  required_skills:  string[]
  description:      string
  posted_at:        string
  is_applied:       boolean
  is_saved:         boolean
  match_score:      number
  semantic_score:   number
  skill_coverage:   number
  score_color:      'green' | 'amber' | 'red'
  weights_used:     WeightsUsed
  shap_values:      ShapValue[]
  explanation:      string
}

// ─────────────────────────────────────────
// NOTIFICATION TYPES
// ─────────────────────────────────────────

export interface Notification {
  id:                number
  notification_type: string
  title:             string
  message:           string
  is_read:           boolean
  action_url:        string | null
  created_at:        string
}

// ─────────────────────────────────────────
// DASHBOARD TYPES
// ─────────────────────────────────────────

export interface SeekerStats {
  total_applied:      number
  total_saved:        number
  total_shortlisted:  number
  total_interviewing: number
  total_rejected:     number
  total_offered:      number
}

export interface EmployerStats {
  total_jobs:             number
  active_jobs:            number
  paused_jobs:            number
  closed_jobs:            number
  total_applications:     number
  applications_this_week: number
  shortlisted:            number
  interviewing:           number
  offered:                number
}