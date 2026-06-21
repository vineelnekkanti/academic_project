import axios, { AxiosError, type InternalAxiosRequestConfig } from 'axios'
import { useAuthStore } from '@/store/auth'
import type { TokenResponse, User, Course, Assignment, Exam, Submission, Grade, GradeDetail, HintResponse, ExamSession, Question, AuditEvent, CourseTemplate, CourseSection, LessonFull, ContentBlock } from '@/types'

const api = axios.create({
  baseURL: '/api/v1',
  headers: { 'Content-Type': 'application/json' },
})

// ── Request interceptor: inject access token ──────────────────────────────
api.interceptors.request.use((config: InternalAxiosRequestConfig) => {
  const token = useAuthStore.getState().accessToken
  if (token && config.headers) {
    config.headers['Authorization'] = `Bearer ${token}`
  }
  return config
})

// ── Response interceptor: auto-refresh on 401 ─────────────────────────────
let refreshing = false
let queue: Array<(token: string) => void> = []

api.interceptors.response.use(
  (res) => res,
  async (error: AxiosError) => {
    const original = error.config as InternalAxiosRequestConfig & { _retry?: boolean }
    if (error.response?.status === 401 && !original._retry) {
      if (refreshing) {
        return new Promise((resolve) => {
          queue.push((token) => {
            original.headers!['Authorization'] = `Bearer ${token}`
            resolve(api(original))
          })
        })
      }
      original._retry = true
      refreshing = true
      try {
        const refreshToken = useAuthStore.getState().refreshToken
        const { data } = await axios.post<TokenResponse>('/api/v1/auth/refresh', { refresh_token: refreshToken })
        useAuthStore.getState().setTokens(data.access_token, data.refresh_token)
        queue.forEach((cb) => cb(data.access_token))
        queue = []
        original.headers!['Authorization'] = `Bearer ${data.access_token}`
        return api(original)
      } catch {
        useAuthStore.getState().logout()
        window.location.href = '/login'
        return Promise.reject(error)
      } finally {
        refreshing = false
      }
    }
    return Promise.reject(error)
  }
)

// ── Auth ───────────────────────────────────────────────────────────────────
export const authApi = {
  register: (email: string, name: string, password: string, zid?: string) =>
    api.post<{ message: string }>('/auth/register', { email, name, password, zid }),
  login: (email: string, password: string) =>
    api.post<TokenResponse>('/auth/login', { email, password }),
  refresh: (refreshToken: string) =>
    api.post<TokenResponse>('/auth/refresh', { refresh_token: refreshToken }),
  me: () => api.get<User>('/auth/me'),
}

// ── Courses ────────────────────────────────────────────────────────────────
export const coursesApi = {
  list: () => api.get<Course[]>('/courses'),
  get: (id: string) => api.get<Course>(`/courses/${id}`),
  create: (data: Partial<Course>) => api.post<Course>('/courses', data),
  update: (id: string, data: Partial<Course>) => api.patch<Course>(`/courses/${id}`, data),
  publish: (id: string) => api.post(`/courses/${id}/publish`),
  selfEnroll: (enrollCode: string) => api.post(`/courses/enroll/${enrollCode}`),
  bulkEnrollCsv: (courseId: string, file: File) => {
    const form = new FormData()
    form.append('file', file)
    return api.post(`/courses/${courseId}/enroll/csv`, form, {
      headers: { 'Content-Type': 'multipart/form-data' },
    })
  },
}

// ── Assignments ────────────────────────────────────────────────────────────
export const assignmentsApi = {
  list: (courseId: string) => api.get<Assignment[]>(`/courses/${courseId}/assignments`),
  get: (assignmentId: string) => api.get(`/assignments/${assignmentId}`),
  create: (courseId: string, data: object) => api.post<Assignment>(`/courses/${courseId}/assignments`, data),
  publish: (courseId: string, id: string) => api.post(`/courses/${courseId}/assignments/${id}/publish`),
}

// ── Questions ──────────────────────────────────────────────────────────────
export const questionsApi = {
  create: (assignmentId: string, data: object) => api.post<Question>(`/assignments/${assignmentId}/questions`, data),
}

// ── Exams ──────────────────────────────────────────────────────────────────
export const examsApi = {
  list: (courseId: string) => api.get<Exam[]>(`/courses/${courseId}/exams`),
  get: (examId: string) => api.get(`/exams/${examId}`),
  create: (courseId: string, data: object) => api.post<Exam>(`/courses/${courseId}/exams`, data),
  startSession: (examId: string) => api.post<ExamSession>(`/exams/${examId}/start-session`),
}

// ── Submissions ────────────────────────────────────────────────────────────
export const submissionsApi = {
  submit: (questionId: string, code: string, language: string) =>
    api.post<Submission>(`/questions/${questionId}/submit`, { code, language }),
  run: (questionId: string, code: string, language: string) =>
    api.post(`/questions/${questionId}/run`, { code, language, question_id: questionId }),
  get: (id: string) => api.get<Submission>(`/submissions/${id}`),
  myForQuestion: (questionId: string) => api.get<Submission[]>(`/questions/${questionId}/my-submissions`),
  myForAssignment: (assignmentId: string) => api.get<{ question_id: string; submission_id: string; state: string; submitted_at: string; attempt_number: number }[]>(`/assignments/${assignmentId}/my-submissions`),
}

// ── Grading ────────────────────────────────────────────────────────────────
export const gradingApi = {
  queue: (courseId: string) => api.get<Grade[]>(`/grading/queue?course_id=${courseId}`),
  approve: (gradeId: string) => api.post(`/grading/grades/${gradeId}/approve`),
  override: (gradeId: string, newScore: number, reason: string) =>
    api.post(`/grading/grades/${gradeId}/override`, { new_score: newScore, reason }),
  releaseGrades: (courseId: string, assignmentId: string) =>
    api.post(`/grading/courses/${courseId}/assignments/${assignmentId}/release-grades`),
  getSubmissionGrade: (submissionId: string) => api.get<GradeDetail>(`/grading/submissions/${submissionId}/grade`),
  submitAppeal: (gradeId: string, reason: string, evidenceCode?: string) =>
    api.post(`/grading/grades/${gradeId}/appeal`, { reason, evidence_code: evidenceCode }),
  resolveAppeal: (appealId: string, status: string, resolutionNote: string, adjustedScore?: number) =>
    api.post(`/grading/appeals/${appealId}/resolve`, { status, resolution_note: resolutionNote, adjusted_score: adjustedScore }),
}

// ── Content ────────────────────────────────────────────────────────────────
export const contentApi = {
  templates: () => api.get<CourseTemplate[]>('/templates'),
  generateOutline: (courseId: string, body: { topic: string; level: string; weeks: number; language: string; template_id?: string }) =>
    api.post<{ source: string; outline: { sections: unknown[] } }>(`/courses/${courseId}/generate-outline`, body),
  applyOutline: (courseId: string, outline: { sections: unknown[] }) =>
    api.post(`/courses/${courseId}/apply-outline`, { outline }),
  sections: (courseId: string) => api.get<CourseSection[]>(`/courses/${courseId}/sections`),
  createSection: (courseId: string, data: { title: string; description?: string }) =>
    api.post<CourseSection>(`/courses/${courseId}/sections`, data),
  updateSection: (sectionId: string, data: { title: string; description?: string }) =>
    api.patch(`/sections/${sectionId}`, data),
  deleteSection: (sectionId: string) => api.delete(`/sections/${sectionId}`),
  createLesson: (sectionId: string, data: { title: string; description?: string; estimated_minutes?: number }) =>
    api.post(`/sections/${sectionId}/lessons`, data),
  getLesson: (lessonId: string) => api.get<LessonFull>(`/lessons/${lessonId}`),
  updateLesson: (lessonId: string, data: { title: string; description?: string; estimated_minutes?: number }) =>
    api.patch(`/lessons/${lessonId}`, data),
  deleteLesson: (lessonId: string) => api.delete(`/lessons/${lessonId}`),
  completeLesson: (lessonId: string) => api.post(`/lessons/${lessonId}/complete`),
  saveBlocks: (lessonId: string, blocks: Partial<ContentBlock>[]) =>
    api.put(`/lessons/${lessonId}/blocks`, { blocks }),
  addBlock: (lessonId: string, block: Partial<ContentBlock>) =>
    api.post<ContentBlock>(`/lessons/${lessonId}/blocks`, block),
  updateBlock: (blockId: string, block: Partial<ContentBlock>) =>
    api.patch<ContentBlock>(`/blocks/${blockId}`, block),
  deleteBlock: (blockId: string) => api.delete(`/blocks/${blockId}`),
  runBlock: (blockId: string, code: string, language: string) =>
    api.post<{ output?: string; error?: string; execution_time_ms?: number }>(`/blocks/${blockId}/run`, { code, language }),
  uploadContent: (courseId: string, file: File) => {
    const fd = new FormData()
    fd.append('file', file)
    return api.post<{ sections: Record<string, unknown>[]; filename: string }>(`/courses/${courseId}/upload-content`, fd, {
      headers: { 'Content-Type': 'multipart/form-data' },
    })
  },
}

// ── Audit ──────────────────────────────────────────────────────────────────
export const auditApi = {
  list: (courseId?: string, limit = 50) => {
    const params = courseId ? `?course_id=${courseId}&limit=${limit}` : `?limit=${limit}`
    return api.get<AuditEvent[]>(`/audit/events${params}`)
  },
}

// ── AI Tutor ────────────────────────────────────────────────────────────────
export const aiTutorApi = {
  getHint: (params: {
    question_id: string
    course_id: string
    code_so_far?: string
    error_message?: string
    hint_number: number
    is_exam: boolean
  }) => api.post<HintResponse>('/ai-tutor/hint', params),
  lessonChat: (params: {
    lesson_title: string
    user_message: string
    code_context?: string
    error_context?: string
    language?: string
  }) => api.post<{ response: string }>('/ai-tutor/lesson-chat', params),
}

// ── Reports ─────────────────────────────────────────────────────────────────
export const reportsApi = {
  summary: (courseId: string, assignmentId?: string) => {
    const params = assignmentId ? `?assignment_id=${assignmentId}` : ''
    return api.get(`/reports/courses/${courseId}/summary${params}`)
  },
  exportCsv: (courseId: string, assignmentId?: string) => {
    const params = assignmentId ? `?assignment_id=${assignmentId}` : ''
    return api.get(`/reports/courses/${courseId}/grades.csv${params}`, { responseType: 'blob' })
  },
}

export default api
