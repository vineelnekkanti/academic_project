import { useEffect, useMemo, useState } from 'react'
import { useParams } from 'react-router-dom'
import CodeEditor from '@/components/CodeEditor'
import { submissionsApi, aiTutorApi, assignmentsApi } from '@/services/api'
import type { Submission, HintResponse, Question } from '@/types'

type AssignmentDetail = {
  id: string
  course_id: string
  title: string
  description?: string | null
  total_points: number
  questions: Question[]
}

export default function AssignmentView() {
  const { assignmentId } = useParams<{ assignmentId: string }>()
  const [assignment, setAssignment] = useState<AssignmentDetail | null>(null)
  const [activeQuestion, setActiveQuestion] = useState<Question | null>(null)
  const [code, setCode] = useState('# Write your solution here\n')
  const [language, setLanguage] = useState('python')
  const [runOutput, setRunOutput] = useState<string | null>(null)
  const [submission, setSubmission] = useState<Submission | null>(null)
  const [hint, setHint] = useState<HintResponse | null>(null)
  const [hintNumber, setHintNumber] = useState(1)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    if (!assignmentId) return
    assignmentsApi.get(assignmentId)
      .then((res) => {
        const data = res.data as AssignmentDetail
        setAssignment(data)
        const firstQuestion = data.questions?.[0] ?? null
        setActiveQuestion(firstQuestion)
        if (firstQuestion?.language) setLanguage(firstQuestion.language)
        setCode(firstQuestion?.starter_code ?? '# Write your solution here\n')
      })
      .catch(() => setError('Could not load assignment'))
  }, [assignmentId])

  const questionId = useMemo(() => activeQuestion?.id, [activeQuestion])

  const handleRun = async () => {
    if (!questionId) return
    setError(null)
    setLoading(true)
    try {
      const res = await submissionsApi.run(questionId, code, language)
      setRunOutput(JSON.stringify(res.data, null, 2))
    } catch (err: unknown) {
      const detail = (err as { response?: { data?: { detail?: string } } })?.response?.data?.detail
      setError(detail ?? 'Run failed')
    } finally {
      setLoading(false)
    }
  }

  const handleSubmit = async () => {
    if (!questionId) return
    setError(null)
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
  }

  const handleHint = async () => {
    if (!questionId || !assignment?.course_id) return
    try {
      const res = await aiTutorApi.getHint({
        question_id: questionId,
        course_id: assignment.course_id,
        code_so_far: code,
        hint_number: hintNumber,
        is_exam: false,
      })
      setHint(res.data)
      setHintNumber((n) => n + 1)
    } catch {
      setError('Could not get hint')
    }
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold">{assignment?.title ?? 'Assignment'}</h1>
        {assignment?.description && <p className="text-gray-600 text-sm mt-1">{assignment.description}</p>}
      </div>
      {error && <div className="text-red-600 bg-red-50 p-2 rounded text-sm">{error}</div>}

      {assignment?.questions?.length ? (
        <div className="bg-white border rounded-xl p-4 space-y-3">
          <div className="text-sm font-semibold text-gray-700">Questions</div>
          <div className="space-y-2">
            {assignment.questions.map((question) => (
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
                <div className="text-xs text-gray-500">{question.points} pts · {question.language ?? 'any language'}</div>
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

      <CodeEditor language={language} value={code} onChange={setCode} height="350px" />

      <div className="flex gap-3 flex-wrap">
        <button
          onClick={handleRun}
          disabled={loading}
          className="bg-gray-700 text-white px-4 py-2 rounded text-sm hover:bg-gray-800 disabled:opacity-60"
        >
          Run
        </button>
        <button
          onClick={handleSubmit}
          disabled={loading}
          className="bg-blue-700 text-white px-4 py-2 rounded text-sm hover:bg-blue-800 disabled:opacity-60"
        >
          Submit
        </button>
        <button
          onClick={handleHint}
          disabled={hintNumber > 3}
          className="bg-yellow-500 text-white px-4 py-2 rounded text-sm hover:bg-yellow-600 disabled:opacity-60"
        >
          Get Hint ({hintNumber > 3 ? 'exhausted' : `${4 - hintNumber} left`})
        </button>
      </div>

      {runOutput && (
        <div className="bg-gray-900 text-green-300 rounded p-4 text-sm font-mono whitespace-pre-wrap">
          {runOutput}
        </div>
      )}

      {hint && (
        <div className="bg-yellow-50 border border-yellow-200 rounded p-4 text-sm">
          <strong>Hint #{hint.hint_number}:</strong>
          <p className="mt-1">{hint.hint}</p>
        </div>
      )}

      {submission && (
        <div className="bg-green-50 border border-green-200 rounded p-4 text-sm">
          <strong>Submitted!</strong> State: {submission.state}
          {submission.execution_output && (
            <pre className="mt-2 text-xs text-gray-700">{submission.execution_output}</pre>
          )}
        </div>
      )}
    </div>
  )
}
