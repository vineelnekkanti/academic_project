import { useEffect, useMemo, useRef, useState } from 'react'
import { useParams } from 'react-router-dom'
import CodeEditor from '@/components/CodeEditor'
import { submissionsApi, aiTutorApi, assignmentsApi, questionsApi, gradingApi } from '@/services/api'
import { useAuth } from '@/hooks/useAuth'
import type { Submission, HintResponse, Question, TestResult, GradeDetail } from '@/types'

type RunResult = { output?: string; error?: string; test_results?: TestResult[]; execution_time_ms?: number }

type AssignmentDetail = {
  id: string
  course_id: string
  title: string
  description?: string | null
  status: string
  total_points: number
  language?: string
  questions: Question[]
}

const emptyQuestion = { title: '', body: '', points: 10, language: 'python', starter_code: '', question_type: 'code' }

function GradeCard({ grade }: { grade: GradeDetail }) {
  const pct = grade.max_score > 0 ? Math.round((grade.total_score / grade.max_score) * 100) : 0
  const colour = pct >= 80 ? 'text-green-700 bg-green-50 border-green-200'
               : pct >= 50 ? 'text-yellow-700 bg-yellow-50 border-yellow-200'
               :              'text-red-700 bg-red-50 border-red-200'
  const tests = grade.test_results?.deterministic ?? []
  return (
    <div className={`border rounded-xl p-4 space-y-3 ${colour}`}>
      <div className="flex items-center justify-between">
        <strong>Grade: {grade.total_score} / {grade.max_score} ({pct}%)</strong>
        <span className="text-xs px-2 py-0.5 rounded-full bg-white border capitalize">{grade.status.replace('_', ' ')}</span>
      </div>
      {tests.length > 0 && (
        <div className="space-y-1">
          <p className="text-xs font-medium">Test results:</p>
          {tests.map((tr, i) => (
            <div key={i} className={`text-xs px-2 py-1 rounded flex items-center gap-2 ${tr.passed ? 'bg-green-100 text-green-800' : 'bg-red-100 text-red-800'}`}>
              <span>{tr.passed ? '✓' : '✗'} Test {i + 1}</span>
              {!tr.passed && tr.expected !== undefined && (
                <span className="opacity-70">expected {JSON.stringify(tr.expected)}, got {JSON.stringify(tr.output)}</span>
              )}
              <span className="ml-auto">{tr.points_earned} pts</span>
            </div>
          ))}
        </div>
      )}
      {grade.feedback && (
        <div className="text-xs bg-white bg-opacity-60 rounded p-2 whitespace-pre-wrap">{grade.feedback}</div>
      )}
      {grade.manual_comment && (
        <div className="text-xs italic">Instructor note: {grade.manual_comment}</div>
      )}
    </div>
  )
}

export default function AssignmentView() {
  const { assignmentId } = useParams<{ assignmentId: string }>()
  const { user } = useAuth()
  const isProfessor = user?.role === 'professor' || user?.role === 'platform_admin' || user?.role === 'ta'

  const [assignment, setAssignment] = useState<AssignmentDetail | null>(null)
  const [activeQuestion, setActiveQuestion] = useState<Question | null>(null)
  const [code, setCode] = useState('# Write your solution here\n')
  const [language, setLanguage] = useState('python')
  const [runResult, setRunResult] = useState<RunResult | null>(null)
  const [submission, setSubmission] = useState<Submission | null>(null)
  const [grade, setGrade] = useState<GradeDetail | null>(null)
  const [hint, setHint] = useState<HintResponse | null>(null)
  const [hintNumber, setHintNumber] = useState(1)
  const [loading, setLoading] = useState(false)
  const [polling, setPolling] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [msg, setMsg] = useState<string | null>(null)
  const pollRef = useRef<ReturnType<typeof setInterval> | null>(null)

  // Professor: question creation
  const [showAddQuestion, setShowAddQuestion] = useState(false)
  const [qForm, setQForm] = useState({ ...emptyQuestion })
  const [addingQ, setAddingQ] = useState(false)

  const loadAssignment = () => {
    if (!assignmentId) return
    assignmentsApi.get(assignmentId).then((res) => {
      const data = res.data as AssignmentDetail
      setAssignment(data)
      const first = data.questions?.[0] ?? null
      setActiveQuestion(first)
      if (first?.language) setLanguage(first.language)
      setCode(first?.starter_code ?? '# Write your solution here\n')
    }).catch(() => setError('Could not load assignment'))
  }

  // Load previous submission when switching questions
  const loadPreviousSubmission = async (questionId: string) => {
    try {
      const res = await submissionsApi.myForQuestion(questionId)
      const subs = res.data
      if (subs.length > 0) {
        const latest = subs[0]
        setSubmission(latest)
        setCode(latest.code ?? '')
        if (['graded', 'released', 'approved'].includes(latest.state)) {
          fetchGrade(latest.id)
        } else if (['submitted', 'grading', 'in_review'].includes(latest.state)) {
          startPolling(latest.id)
        }
      }
    } catch { /* no previous submission */ }
  }

  useEffect(() => {
    loadAssignment()
    return () => { if (pollRef.current) clearInterval(pollRef.current) }
  }, [assignmentId])

  useEffect(() => {
    if (!isProfessor && activeQuestion?.id) {
      setSubmission(null); setGrade(null); setRunResult(null); setHint(null); setHintNumber(1)
      if (pollRef.current) clearInterval(pollRef.current)
      loadPreviousSubmission(activeQuestion.id)
    }
  }, [activeQuestion?.id, isProfessor])

  const fetchGrade = async (submissionId: string) => {
    try {
      const res = await gradingApi.getSubmissionGrade(submissionId)
      setGrade(res.data)
    } catch { /* grade not ready yet */ }
  }

  const startPolling = (submissionId: string) => {
    setPolling(true)
    if (pollRef.current) clearInterval(pollRef.current)
    pollRef.current = setInterval(async () => {
      try {
        const res = await submissionsApi.get(submissionId)
        const s = res.data
        setSubmission(s)
        if (['graded', 'released', 'approved', 'in_review'].includes(s.state)) {
          clearInterval(pollRef.current!)
          setPolling(false)
          fetchGrade(submissionId)
        }
      } catch {
        clearInterval(pollRef.current!)
        setPolling(false)
      }
    }, 3000)
  }

  const questionId = useMemo(() => activeQuestion?.id, [activeQuestion])

  const handlePublishAssignment = async () => {
    if (!assignment?.course_id || !assignmentId) return
    try {
      await assignmentsApi.publish(assignment.course_id, assignmentId)
      setMsg('Assignment published!')
      loadAssignment()
    } catch { setError('Failed to publish assignment') }
  }

  const handleAddQuestion = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!assignmentId) return
    setAddingQ(true)
    try {
      await questionsApi.create(assignmentId, qForm)
      setShowAddQuestion(false)
      setQForm({ ...emptyQuestion })
      loadAssignment()
      setMsg('Question added!')
    } catch { setError('Failed to add question') }
    finally { setAddingQ(false) }
  }

  const handleRun = async () => {
    if (!questionId) return
    setError(null); setLoading(true); setRunResult(null)
    try {
      const res = await submissionsApi.run(questionId, code, language)
      setRunResult(res.data as RunResult)
    } catch (err: unknown) {
      const data = (err as { response?: { data?: { detail?: unknown; message?: string } } })?.response?.data
      const detail = data?.detail
      setError(typeof detail === 'string' ? detail : data?.message ?? 'Run failed — sandbox may be unavailable')
    } finally { setLoading(false) }
  }

  const handleSubmit = async () => {
    if (!questionId) return
    setError(null); setGrade(null); setLoading(true)
    try {
      const res = await submissionsApi.submit(questionId, code, language)
      setSubmission(res.data)
      setMsg('Submitted! Grading in progress…')
      startPolling(res.data.id)
    } catch (err: unknown) {
      const data = (err as { response?: { data?: { detail?: unknown; message?: string } } })?.response?.data
      const detail = data?.detail
      setError(typeof detail === 'string' ? detail : data?.message ?? 'Submit failed')
    } finally { setLoading(false) }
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
    } catch { setError('Could not get hint — AI tutor may be unavailable') }
  }

  if (!assignment) return <div className="text-gray-400 p-8 text-center">Loading assignment…</div>

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-start justify-between">
        <div>
          <h1 className="text-2xl font-bold">{assignment.title}</h1>
          {assignment.description && <p className="text-gray-600 text-sm mt-1">{assignment.description}</p>}
          <span className={`inline-block mt-1 text-xs px-2 py-0.5 rounded-full font-medium ${
            assignment.status === 'published' ? 'bg-green-100 text-green-700' : 'bg-yellow-100 text-yellow-700'
          }`}>{assignment.status}</span>
        </div>
        {isProfessor && assignment.status !== 'published' && (
          <button onClick={handlePublishAssignment}
            className="bg-green-600 text-white px-4 py-2 rounded text-sm hover:bg-green-700">
            Publish Assignment
          </button>
        )}
      </div>

      {error && <div className="text-red-600 bg-red-50 border border-red-200 p-3 rounded text-sm">{error}</div>}
      {msg && <div className="text-green-700 bg-green-50 border border-green-200 p-3 rounded text-sm">{msg}</div>}

      {/* ── PROFESSOR VIEW ─────────────────────────────────────────── */}
      {isProfessor && (
        <section className="space-y-3">
          <div className="flex items-center justify-between">
            <h2 className="text-lg font-semibold">Questions ({assignment.questions?.length ?? 0})</h2>
            <button onClick={() => setShowAddQuestion(!showAddQuestion)}
              className="bg-blue-700 text-white px-3 py-1.5 rounded text-sm hover:bg-blue-800">
              {showAddQuestion ? 'Cancel' : '+ Add Question'}
            </button>
          </div>

          {showAddQuestion && (
            <form onSubmit={handleAddQuestion} className="bg-white border rounded-xl p-4 space-y-3 max-w-2xl">
              <h3 className="font-semibold text-gray-700">New Question</h3>
              {[{ k: 'title', l: 'Title', rows: 1 }, { k: 'body', l: 'Problem Description', rows: 4 }, { k: 'starter_code', l: 'Starter Code (optional)', rows: 4 }].map(({ k, l, rows }) => (
                <div key={k}>
                  <label className="block text-xs font-medium text-gray-600 mb-1">{l}</label>
                  {rows === 1
                    ? <input required={k === 'title'} value={(qForm as Record<string, unknown>)[k] as string}
                        onChange={(e) => setQForm({ ...qForm, [k]: e.target.value })}
                        className="w-full border rounded px-3 py-2 text-sm focus:ring-2 focus:ring-blue-500 focus:outline-none" />
                    : <textarea value={(qForm as Record<string, unknown>)[k] as string} rows={rows}
                        onChange={(e) => setQForm({ ...qForm, [k]: e.target.value })}
                        className="w-full border rounded px-3 py-2 text-sm font-mono focus:ring-2 focus:ring-blue-500 focus:outline-none" />
                  }
                </div>
              ))}
              <div className="flex gap-3">
                <div>
                  <label className="block text-xs font-medium text-gray-600 mb-1">Points</label>
                  <input type="number" value={qForm.points}
                    onChange={(e) => setQForm({ ...qForm, points: Number(e.target.value) })}
                    className="border rounded px-3 py-2 text-sm w-24" />
                </div>
                <div>
                  <label className="block text-xs font-medium text-gray-600 mb-1">Language</label>
                  <select value={qForm.language} onChange={(e) => setQForm({ ...qForm, language: e.target.value })}
                    className="border rounded px-3 py-2 text-sm">
                    <option value="python">Python</option>
                    <option value="r">R</option>
                  </select>
                </div>
              </div>
              <button type="submit" disabled={addingQ}
                className="bg-blue-700 text-white px-4 py-2 rounded text-sm hover:bg-blue-800 disabled:opacity-60">
                {addingQ ? 'Adding…' : 'Add Question'}
              </button>
            </form>
          )}

          {assignment.questions?.length > 0 ? (
            <div className="space-y-2">
              {assignment.questions.map((q, i) => (
                <div key={q.id} className="bg-white border rounded-lg px-4 py-3 flex items-center gap-3">
                  <span className="text-xs text-gray-400 w-6">Q{i + 1}</span>
                  <div className="flex-1">
                    <div className="font-medium text-sm">{q.title}</div>
                    <div className="text-xs text-gray-400">{q.points} pts · {q.language}</div>
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <p className="text-gray-400 text-sm">No questions yet. Add one above.</p>
          )}
        </section>
      )}

      {/* ── STUDENT VIEW ───────────────────────────────────────────── */}
      {!isProfessor && (
        <>
          {/* Question selector */}
          {(assignment.questions?.length ?? 0) > 1 && (
            <div className="bg-white border rounded-xl p-4 space-y-2">
              <div className="text-sm font-semibold text-gray-700">Questions</div>
              {assignment.questions.map((q, i) => (
                <button key={q.id} type="button"
                  onClick={() => { setActiveQuestion(q); setLanguage(q.language ?? 'python'); setCode(q.starter_code ?? '') }}
                  className={`w-full text-left border rounded-lg p-3 transition ${
                    activeQuestion?.id === q.id ? 'border-blue-600 bg-blue-50' : 'hover:bg-gray-50'
                  }`}>
                  <div className="font-medium text-sm">Q{i + 1}: {q.title}</div>
                  <div className="text-xs text-gray-500">{q.points} pts · {q.language ?? 'python'}</div>
                </button>
              ))}
            </div>
          )}

          {/* Question body */}
          {activeQuestion ? (
            <div className="bg-white border rounded-xl p-4 space-y-2">
              <h2 className="text-lg font-semibold">{activeQuestion.title}</h2>
              <p className="text-sm whitespace-pre-wrap text-gray-700">{activeQuestion.body}</p>
              <span className="text-xs text-gray-400">{activeQuestion.points} pts</span>
            </div>
          ) : (
            <div className="bg-yellow-50 border border-yellow-200 rounded-xl p-4 text-sm text-yellow-800">
              No questions yet — check back later.
            </div>
          )}

          {/* Code editor */}
          <CodeEditor language={language} value={code} onChange={setCode} height="320px" />

          {/* Actions */}
          <div className="flex gap-3 flex-wrap">
            <button onClick={handleRun} disabled={loading || !activeQuestion}
              className="bg-gray-700 text-white px-4 py-2 rounded text-sm hover:bg-gray-800 disabled:opacity-50">
              {loading ? 'Running…' : '▶ Run'}
            </button>
            <button onClick={handleSubmit} disabled={loading || !activeQuestion || polling}
              className="bg-blue-700 text-white px-4 py-2 rounded text-sm hover:bg-blue-800 disabled:opacity-50">
              {loading ? 'Submitting…' : polling ? 'Grading…' : '✓ Submit'}
            </button>
            <button onClick={handleHint} disabled={hintNumber > 3 || !activeQuestion}
              className="bg-yellow-500 text-white px-4 py-2 rounded text-sm hover:bg-yellow-600 disabled:opacity-50">
              💡 Hint ({hintNumber > 3 ? 'none left' : `${4 - hintNumber} left`})
            </button>
          </div>

          {/* Run output */}
          {runResult && (
            <div className="bg-gray-900 rounded-lg p-4 text-sm font-mono space-y-2">
              <div className="text-gray-400 text-xs mb-1">Output</div>
              {runResult.output && <pre className="text-green-300 whitespace-pre-wrap">{runResult.output}</pre>}
              {runResult.error && <pre className="text-red-400 whitespace-pre-wrap">{runResult.error}</pre>}
              {!runResult.output && !runResult.error && <pre className="text-gray-500">(no output)</pre>}
              {runResult.test_results && runResult.test_results.length > 0 && (
                <div className="space-y-1 pt-2 border-t border-gray-700">
                  {runResult.test_results.map((tr, i) => (
                    <div key={i} className={`text-xs px-2 py-1 rounded ${tr.passed ? 'bg-green-900 text-green-200' : 'bg-red-900 text-red-200'}`}>
                      {tr.passed ? '✓' : '✗'} Test {i + 1}
                      {!tr.passed && tr.expected !== undefined && ` — expected: ${JSON.stringify(tr.expected)}, got: ${JSON.stringify(tr.output)}`}
                    </div>
                  ))}
                </div>
              )}
              {runResult.execution_time_ms !== undefined && (
                <div className="text-gray-600 text-xs">{runResult.execution_time_ms}ms</div>
              )}
            </div>
          )}

          {/* Polling indicator */}
          {polling && (
            <div className="flex items-center gap-2 text-sm text-blue-600 bg-blue-50 border border-blue-200 rounded p-3">
              <svg className="animate-spin h-4 w-4" viewBox="0 0 24 24" fill="none">
                <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"/>
                <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8v8H4z"/>
              </svg>
              Grading your submission…
            </div>
          )}

          {/* Submission status (when not polling) */}
          {submission && !polling && !grade && (
            <div className="bg-blue-50 border border-blue-200 rounded p-3 text-sm text-blue-700">
              Submission state: <strong>{submission.state}</strong>
              {submission.state === 'in_review' && ' — awaiting instructor review'}
            </div>
          )}

          {/* Grade result */}
          {grade && <GradeCard grade={grade} />}

          {/* Hint */}
          {hint && (
            <div className="bg-yellow-50 border border-yellow-200 rounded p-4 text-sm">
              <strong>Hint #{hint.hint_number}:</strong>
              <p className="mt-1">{hint.hint}</p>
            </div>
          )}
        </>
      )}
    </div>
  )
}
