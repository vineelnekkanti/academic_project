import { useEffect, useState } from 'react'
import { coursesApi, gradingApi } from '@/services/api'
import type { Course, Grade } from '@/types'

export default function GradingQueue() {
  const [courses, setCourses] = useState<Course[]>([])
  const [courseId, setCourseId] = useState('')
  const [grades, setGrades] = useState<Grade[]>([])
  const [error, setError] = useState<string | null>(null)
  const [overrideReason, setOverrideReason] = useState<Record<string, string>>({})
  const [overrideScore, setOverrideScore] = useState<Record<string, number>>({})

  useEffect(() => {
    coursesApi.list().then((r) => {
      setCourses(r.data)
      if (r.data.length > 0) setCourseId(r.data[0].id)
    })
  }, [])

  useEffect(() => {
    if (!courseId) return
    setError(null)
    gradingApi.queue(courseId).then((r) => setGrades(r.data)).catch(() => setError('Could not load queue'))
  }, [courseId])

  const handleApprove = async (gradeId: string) => {
    try {
      await gradingApi.approve(gradeId)
      setGrades((g) => g.filter((x) => x.id !== gradeId))
    } catch {
      setError('Failed to approve grade')
    }
  }

  const handleOverride = async (gradeId: string) => {
    const reason = overrideReason[gradeId]
    const score = overrideScore[gradeId]
    if (!reason || score == null) { setError('Enter a score and reason to override'); return }
    try {
      await gradingApi.override(gradeId, score, reason)
      setGrades((g) => g.filter((x) => x.id !== gradeId))
    } catch {
      setError('Failed to override grade')
    }
  }

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold">Grading Queue</h1>

      {courses.length > 0 && (
        <div className="flex items-center gap-3">
          <label className="text-sm font-medium text-gray-700">Course:</label>
          <select
            value={courseId}
            onChange={(e) => setCourseId(e.target.value)}
            className="border rounded px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
          >
            {courses.map((c) => (
              <option key={c.id} value={c.id}>{c.code} — {c.name}</option>
            ))}
          </select>
        </div>
      )}

      {error && <p className="text-red-600 text-sm bg-red-50 p-2 rounded">{error}</p>}

      {grades.length === 0 ? (
        <p className="text-gray-400 text-sm">No grades pending review for this course.</p>
      ) : (
        <div className="space-y-4">
          {grades.map((g) => (
            <div key={g.id} className="bg-white border rounded-xl p-4 space-y-3">
              <div className="flex items-center justify-between">
                <span className="text-sm font-medium text-gray-700">Submission {g.submission_id.slice(0, 8)}…</span>
                <span className="text-sm text-gray-500">
                  Score: <strong>{g.total_score}</strong> / {g.max_score}
                  {g.confidence != null && ` · AI confidence: ${(g.confidence * 100).toFixed(0)}%`}
                </span>
              </div>
              {g.ai_rationale && (
                <p className="text-xs text-gray-600 italic bg-gray-50 p-2 rounded">{g.ai_rationale}</p>
              )}
              <div className="flex gap-2 items-center flex-wrap">
                <button
                  onClick={() => handleApprove(g.id)}
                  className="bg-green-600 text-white px-3 py-1.5 rounded text-sm hover:bg-green-700"
                >
                  Approve
                </button>
                <input
                  type="number"
                  placeholder="New score"
                  value={overrideScore[g.id] ?? ''}
                  onChange={(e) => setOverrideScore({ ...overrideScore, [g.id]: Number(e.target.value) })}
                  className="border rounded px-2 py-1.5 text-sm w-24 focus:outline-none focus:ring-1 focus:ring-blue-500"
                />
                <input
                  placeholder="Override reason (required)"
                  value={overrideReason[g.id] ?? ''}
                  onChange={(e) => setOverrideReason({ ...overrideReason, [g.id]: e.target.value })}
                  className="border rounded px-2 py-1.5 text-sm flex-1 min-w-40 focus:outline-none focus:ring-1 focus:ring-blue-500"
                />
                <button
                  onClick={() => handleOverride(g.id)}
                  className="bg-orange-500 text-white px-3 py-1.5 rounded text-sm hover:bg-orange-600"
                >
                  Override
                </button>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
