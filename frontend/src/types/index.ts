// Shared TypeScript types mirroring the backend Pydantic schemas

export type UserRole = 'PLATFORM_ADMIN' | 'PROFESSOR' | 'TA' | 'STUDENT'

export interface User {
  id: string
  email: string
  name: string
  zid?: string
  role: UserRole
  email_verified: boolean
  created_at: string
}

export interface TokenResponse {
  access_token: string
  refresh_token: string
  token_type: string
}

export interface Course {
  id: string
  professor_id: string
  code: string
  name: string
  term: string
  description?: string
  status: 'DRAFT' | 'ACTIVE' | 'ARCHIVED'
  default_language: string
  enroll_code: string
  late_submission_policy: string
  late_penalty_percent_per_day: number
  resubmission_policy: string
  appeal_window_days: number
  created_at: string
}

export interface Assignment {
  id: string
  course_id: string
  title: string
  description?: string
  status: string
  available_at?: string
  due_at?: string
  max_attempts: number
  total_points: number
  grading_confidence_threshold: number
}

export interface Exam {
  id: string
  course_id: string
  title: string
  description?: string
  status: string
  starts_at?: string
  ends_at?: string
  duration_minutes: number
  total_points: number
  randomize_questions: boolean
  show_hints: false
  ai_tutor_enabled: false
}

export interface Question {
  id: string
  title: string
  body: string
  question_type: 'CODE' | 'MULTIPLE_CHOICE' | 'FILL_IN_THE_BLANK'
  language?: string
  starter_code?: string
  points: number
  order_index: number
  options?: Record<string, string>
  correct_answer?: string
}

export interface Submission {
  id: string
  question_id: string
  student_id: string
  code: string
  language: string
  attempt_number: number
  state: string
  execution_output?: string
  execution_error?: string
  execution_time_ms?: number
  is_late: boolean
  submitted_at: string
}

export interface Grade {
  id: string
  submission_id: string
  total_score: number
  max_score: number
  confidence?: number
  ai_rationale?: string
  test_results?: {
    deterministic: TestResult[]
    ai_criteria: CriteriaScore[]
  }
  status: 'PENDING' | 'IN_REVIEW' | 'APPROVED' | 'OVERRIDDEN' | 'RELEASED'
}

export interface TestResult {
  test_case_id: string
  passed: boolean
  output?: string
  expected?: string
  points_earned: number
}

export interface CriteriaScore {
  criterion_id: string
  name: string
  earned: number
  max: number
  rationale?: string
}

export interface HintResponse {
  hint: string
  hint_number: number
  hints_remaining: number
}

export interface ExamSession {
  id: string
  exam_id: string
  student_id: string
  started_at: string
  expires_at: string
  question_order: string[]
}
