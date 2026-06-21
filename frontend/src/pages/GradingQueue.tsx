import { useState } from 'react'
import { gradingApi } from '@/services/api'
import type { Grade } from '@/types'

export default function GradingQueue() {
  const [courseId, setCourseId] = useState('')
  const [grades, setGrades] = useState<Grade[]>([])
  const [error, setError] = useState<string | null>(null)
  const [overrideReason, setOverrideReason] = useState<Record<string, string>>({})
  const [overrideScore, setOverrideScore] = useState<Record<string, number>>({})

  const load = async () => {
    if (!courseId) return
    try {
      const res = await gradingApi.queue(courseId)
      setGrades(res.data)
    } catch {
      setError('Could not load queue')
    }
  }

  const handleApprove = async (gradeId: string) => {
    await gradingApi.approve(gradeId)
    setGrades((g) => g.filter((x) => x.id !== gradeId))
  }

  const handleOverride = async (gradeId: string) => {
    const reason = overrideReason[gradeId]
    const score = overrideScore[gradeId]
    if (!reason || score == null) return
    await gradingApi.override(gradeId, score, reason)
    setGrades((g) => g.filter((x) => x.id !== gradeId))
  }

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold">Grading Queue</h1>
      <div className="flex gap-2">
        <input
          placeholder="Course ID"
          value={courseId}
          onChange={(e) => setCourseId(e.target.value)}
          className="border rounded px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
        />
        <button onClick={load} className="bg-blue-700 text-white px-4 py-2 rounded text-sm hover:bg-blue-800">
          Load Queue
        </button>
      </div>

      {error && <p className="text-red-600 text-sm">{error}</p>}

      {grades.length === 0 ? (
        <p className="text-gray-400 text-sm">No grades pending review.</p>
      ) : (
        <div className="space-y-4">
          {grades.map((g) => (
            <div key={g.id} className="bg-white border rounded-xl p-4 space-y-3">
              <div className="flex items-center justify-between">
                <span className="text-sm font-medium">Grade {g.id.slice(0, 8)}</span>
                <span className="text-sm text-gray-500">
                  Score: {g.total_score} / {g.max_score}
                  {g.confidence != null && ` · Confidence: ${(g.confidence * 100).toFixed(0)}%`}
                </span>
              </div>
              {g.ai_rationale && (
                <p className="text-xs text-gray-600 italic">{g.ai_rationale}</p>
              )}
              <div className="flex gap-2 items-center flex-wrap">
                <button
                  onClick={() => handleApprove(g.id)}
                  className="bg-green-600 text-white px-3 py-1 rounded text-sm hover:bg-green-700"
                >
                  Approve
                </button>
                <input
                  type="number"
                  placeholder="New score"
                  value={overrideScore[g.id] ?? ''}
                  onChange={(e) => setOverrideScore({ ...overrideScore, [g.id]: Number(e.target.value) })}
                  className="border rounded px-2 py-1 text-sm w-24 focus:outline-none"
                />
                <input
                  placeholder="Override reason (required)"
                  value={overrideReason[g.id] ?? ''}
                  onChange={(e) => setOverrideReason({ ...overrideReason, [g.id]: e.target.value })}
                  className="border rounded px-2 py-1 text-sm flex-1 min-w-40 focus:outline-none"
                />
                <button
                  onClick={() => handleOverride(g.id)}
                  className="bg-orange-500 text-white px-3 py-1 rounded text-sm hover:bg-orange-600"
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
