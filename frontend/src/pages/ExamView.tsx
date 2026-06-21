import { useCallback, useEffect, useMemo, useRef, useState } from 'react'
import { useParams } from 'react-router-dom'
import CodeEditor from '@/components/CodeEditor'
import { examsApi, submissionsApi } from '@/services/api'
import type { ExamSession, Submission, Question } from '@/types'

type ExamDetail = {
  id: string
  course_id: string
  title: string
  description?: string | null
  duration_minutes: number
  questions: Question[]
}

export default function ExamView() {
  const { examId } = useParams<{ examId: string }>()
  const [exam, setExam] = useState<ExamDetail | null>(null)
  const [session, setSession] = useState<ExamSession | null>(null)
  const [activeQuestion, setActiveQuestion] = useState<Question | null>(null)
  const [code, setCode] = useState('# Write your exam solution here\n')
  const [language, setLanguage] = useState('python')
  const [submission, setSubmission] = useState<Submission | null>(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [timeLeftSecs, setTimeLeftSecs] = useState<number | null>(null)
  const timerRef = useRef<ReturnType<typeof setInterval> | null>(null)
  const autoSubmittedRef = useRef(false)

  useEffect(() => {
    if (!examId) return
    examsApi.get(examId)
      .then((res) => {
        const data = res.data as ExamDetail
        setExam(data)
      })
      .catch(() => setError('Could not load exam'))
  }, [examId])

  useEffect(() => {
    if (!exam) return
    const orderedQuestions = session?.question_order?.length
      ? session.question_order
          .map((id) => exam.questions.find((question) => question.id === id))
          .filter((question): question is Question => Boolean(question))
      : exam.questions
    const firstQuestion = orderedQuestions[0] ?? null
    setActiveQuestion(firstQuestion)
    if (firstQuestion?.language) setLanguage(firstQuestion.language)
    setCode(firstQuestion?.starter_code ?? '# Write your exam solution here\n')
  }, [exam, session])

  const questionId = useMemo(() => activeQuestion?.id, [activeQuestion])

  const handleSubmit = useCallback(async () => {
    if (!session || !questionId) return
    setLoading(true)
    try {
      const res = await submissionsApi.submit(questionId, code, language)
      setSubmission(res.data)
    } catch (err: unknown) {
      const detail = (err as { response?: { data?: { detail?: string } } })?.response?.data?.detail
      setError(detail ?? 'Submit failed')
    } finally {
      setLoading(false)
    }
  }, [session, questionId, code, language])

  // Live countdown timer + auto-submit on expiry
  useEffect(() => {
    if (!session) return
    const tick = () => {
      const remaining = Math.max(0, Math.floor((new Date(session.expires_at).getTime() - Date.now()) / 1000))
      setTimeLeftSecs(remaining)
      if (remaining === 0 && !autoSubmittedRef.current && !submission) {
        autoSubmittedRef.current = true
        handleSubmit()
      }
    }
    tick()
    timerRef.current = setInterval(tick, 1000)
    return () => { if (timerRef.current) clearInterval(timerRef.current) }
  }, [session, submission, handleSubmit])

  const formatTime = (secs: number) => {
    const m = Math.floor(secs / 60).toString().padStart(2, '0')
    const s = (secs % 60).toString().padStart(2, '0')
    return `${m}:${s}`
  }

  const handleStartExam = async () => {
    if (!examId) return
    setLoading(true)
    try {
      const res = await examsApi.startSession(examId)
      setSession(res.data)
    } catch (err: unknown) {
      const detail = (err as { response?: { data?: { detail?: string } } })?.response?.data?.detail
      setError(detail ?? 'Could not start exam')
    } finally {
      setLoading(false)
    }
  }


  if (!session) {
    return (
      <div className="space-y-4">
        <h1 className="text-2xl font-bold">{exam?.title ?? 'Exam'}</h1>
        {exam?.description && <p className="text-gray-600 text-sm">{exam.description}</p>}
        {error && <div className="text-red-600 bg-red-50 p-2 rounded text-sm">{error}</div>}
        <div className="bg-yellow-50 border border-yellow-300 rounded p-4 text-sm text-yellow-800">
          <strong>Important:</strong> Once you start the exam, the timer will begin. AI hints are disabled during exams.
          Auto-submit will occur when time expires.
        </div>
        <button
          onClick={handleStartExam}
          disabled={loading}
          className="bg-blue-700 text-white px-6 py-2 rounded font-semibold hover:bg-blue-800 disabled:opacity-60"
        >
          {loading ? 'Starting...' : 'Start Exam'}
        </button>
      </div>
    )
  }

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold">{exam?.title ?? 'Exam in Progress'}</h1>
        <div className={`text-sm font-medium ${timeLeftSecs !== null && timeLeftSecs < 300 ? 'text-red-600' : 'text-gray-700'}`}>
          Time remaining: {timeLeftSecs !== null ? formatTime(timeLeftSecs) : '--:--'}
        </div>
      </div>
      {error && <div className="text-red-600 bg-red-50 p-2 rounded text-sm">{error}</div>}
      <div className="bg-red-50 border border-red-200 rounded p-2 text-xs text-red-700">
        AI tutor hints are disabled during exams.
      </div>

      {exam?.questions?.length ? (
        <div className="bg-white border rounded-xl p-4 space-y-2">
          <div className="text-sm font-semibold text-gray-700">Questions</div>
          <div className="space-y-2">
            {(session?.question_order?.length
              ? session.question_order
                  .map((id) => exam.questions.find((question) => question.id === id))
                  .filter((question): question is Question => Boolean(question))
              : exam.questions
            ).map((question) => (
              <button
                key={question.id}
                type="button"
                onClick={() => {
                  setActiveQuestion(question)
                  setLanguage(question.language ?? 'python')
                  setCode(question.starter_code ?? '')
                }}
                className={`w-full text-left border rounded-lg p-3 transition ${
                  activeQuestion?.id === question.id ? 'border-blue-600 bg-blue-50' : 'hover:bg-gray-50'
                }`}
              >
                <div className="font-medium">{question.title}</div>
                <div className="text-xs text-gray-500">{question.points} pts</div>
              </button>
            ))}
          </div>
        </div>
      ) : null}

      {activeQuestion && (
        <div className="bg-white border rounded-xl p-4 space-y-3">
          <h2 className="text-lg font-semibold">{activeQuestion.title}</h2>
          <p className="text-sm whitespace-pre-wrap text-gray-700">{activeQuestion.body}</p>
        </div>
      )}

      <CodeEditor language={language} value={code} onChange={setCode} height="400px" />

      <button
        onClick={handleSubmit}
        disabled={loading || Boolean(submission)}
        className="bg-blue-700 text-white px-6 py-2 rounded font-semibold hover:bg-blue-800 disabled:opacity-60"
      >
        {submission ? 'Submitted' : loading ? 'Submitting...' : 'Submit Answer'}
      </button>

      {submission && (
        <div className="bg-green-50 border border-green-200 rounded p-4 text-sm">
          Submitted successfully. State: {submission.state}
        </div>
      )}
    </div>
  )
}
