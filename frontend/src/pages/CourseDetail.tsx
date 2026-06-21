import { useEffect, useState } from 'react'
import { useParams, Link } from 'react-router-dom'
import { coursesApi, assignmentsApi, examsApi } from '@/services/api'
import { useAuth } from '@/hooks/useAuth'
import type { Course, Assignment, Exam } from '@/types'
import CourseContentTab from '@/components/CourseContentTab'

type Tab = 'content' | 'assignments' | 'exams'

export default function CourseDetail() {
  const { courseId } = useParams<{ courseId: string }>()
  const { user } = useAuth()
  const [course, setCourse] = useState<Course | null>(null)
  const [assignments, setAssignments] = useState<Assignment[]>([])
  const [exams, setExams] = useState<Exam[]>([])
  const [tab, setTab] = useState<Tab>('content')
  const [showCreate, setShowCreate] = useState(false)
  const [creating, setCreating] = useState(false)
  const [msg, setMsg] = useState('')
  const [form, setForm] = useState({
    title: '', description: '', due_at: '', total_points: 100, language: 'python',
  })

  const isProfessor = user?.role === 'professor' || user?.role === 'platform_admin'

  useEffect(() => {
    if (!courseId) return
    coursesApi.get(courseId).then((r) => setCourse(r.data))
    assignmentsApi.list(courseId).then((r) => setAssignments(r.data))
    examsApi.list(courseId).then((r) => setExams(r.data))
  }, [courseId])

  const handlePublish = async () => {
    if (!courseId) return
    try {
      await coursesApi.publish(courseId)
      const updated = await coursesApi.get(courseId)
      setCourse(updated.data)
      setMsg('Course published!')
    } catch {
      setMsg('Failed to publish.')
    }
  }

  const handleCreateAssignment = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!courseId) return
    setCreating(true)
    try {
      await assignmentsApi.create(courseId, { ...form, due_at: form.due_at || undefined })
      setShowCreate(false)
      setForm({ title: '', description: '', due_at: '', total_points: 100, language: 'python' })
      const updated = await assignmentsApi.list(courseId)
      setAssignments(updated.data)
    } catch {
      setMsg('Failed to create assignment.')
    } finally {
      setCreating(false)
    }
  }

  if (!course) {
    return (
      <div className="flex items-center justify-center py-24">
        <div className="text-center">
          <div className="w-10 h-10 border-2 border-violet-600 border-t-transparent rounded-full animate-spin mx-auto mb-3" />
          <p className="text-gray-500 text-sm">Loading course…</p>
        </div>
      </div>
    )
  }

  const tabs: { key: Tab; label: string; emoji: string; count?: number }[] = [
    { key: 'content', label: 'Content', emoji: '📖' },
    { key: 'assignments', label: 'Assignments', emoji: '📝', count: assignments.length },
    { key: 'exams', label: 'Exams', emoji: '📋', count: exams.length },
  ]

  return (
    <div className="space-y-6">
      {/* Course header */}
      <div
        className="rounded-2xl p-6 text-white relative overflow-hidden"
        style={{ background: 'linear-gradient(135deg, #6D28D9, #4F46E5)' }}
      >
        <div className="absolute -right-8 -top-8 w-40 h-40 rounded-full bg-white/5" />
        <div className="relative flex items-start justify-between gap-4">
          <div>
            <div className="flex items-center gap-2 mb-2">
              <span className="bg-white/20 text-white text-xs font-bold px-2.5 py-1 rounded-full">{course.code}</span>
              <span className={`text-xs px-2 py-0.5 rounded-full font-medium capitalize ${
                course.status === 'active' ? 'bg-emerald-400/20 text-emerald-200'
                : course.status === 'archived' ? 'bg-gray-400/20 text-gray-200'
                : 'bg-amber-400/20 text-amber-200'
              }`}>
                {course.status}
              </span>
            </div>
            <h1 className="text-2xl font-bold leading-snug">{course.name}</h1>
            <p className="text-white/70 text-sm mt-1">{course.term}</p>
            {course.description && <p className="text-white/80 text-sm mt-2">{course.description}</p>}
            {isProfessor && course.enroll_code && (
              <p className="mt-3 text-xs text-white/60">
                Enroll code:{' '}
                <span className="font-mono font-bold text-yellow-300 bg-white/10 px-2 py-0.5 rounded">
                  {course.enroll_code}
                </span>
              </p>
            )}
          </div>
          <div className="flex flex-col gap-2 flex-shrink-0">
            {isProfessor && course.status === 'draft' && (
              <button
                onClick={handlePublish}
                className="bg-emerald-500 hover:bg-emerald-400 text-white px-4 py-2 rounded-xl text-sm font-bold transition-all shadow"
              >
                Publish →
              </button>
            )}
          </div>
        </div>
      </div>

      {msg && (
        <div className="text-sm text-violet-700 bg-violet-50 border border-violet-200 rounded-xl px-4 py-2">
          {msg}
        </div>
      )}

      {/* Tab bar */}
      <div className="flex gap-1 bg-white rounded-2xl p-1 shadow-sm border border-gray-100">
        {tabs.map((t) => (
          <button
            key={t.key}
            onClick={() => setTab(t.key)}
            className={`flex-1 flex items-center justify-center gap-1.5 px-4 py-2.5 rounded-xl text-sm font-medium transition-all ${
              tab === t.key
                ? 'text-white shadow-sm'
                : 'text-gray-500 hover:text-gray-700 hover:bg-gray-50'
            }`}
            style={tab === t.key ? { background: 'linear-gradient(90deg, #7C3AED, #4F46E5)' } : {}}
          >
            <span>{t.emoji}</span>
            {t.label}
            {t.count !== undefined && t.count > 0 && (
              <span className={`text-xs px-1.5 py-0.5 rounded-full ${
                tab === t.key ? 'bg-white/20 text-white' : 'bg-gray-200 text-gray-600'
              }`}>
                {t.count}
              </span>
            )}
          </button>
        ))}
      </div>

      {/* Tab content */}
      {tab === 'content' && courseId && (
        <CourseContentTab
          courseId={courseId}
          isProfessor={isProfessor}
          language={course.default_language}
        />
      )}

      {tab === 'assignments' && (
        <section className="space-y-4">
          {isProfessor && (
            <div className="flex justify-end">
              <button
                onClick={() => setShowCreate(!showCreate)}
                className="text-white px-5 py-2.5 rounded-xl text-sm font-bold shadow-lg hover:opacity-90 transition-all"
                style={{ background: 'linear-gradient(90deg, #7C3AED, #4F46E5)' }}
              >
                {showCreate ? 'Cancel' : '+ New Assignment'}
              </button>
            </div>
          )}

          {showCreate && (
            <form onSubmit={handleCreateAssignment} className="bg-white border border-gray-100 rounded-2xl p-6 space-y-4 shadow-sm">
              <h3 className="font-bold text-gray-800">New Assignment</h3>
              <div>
                <label className="block text-xs font-semibold text-gray-600 mb-1.5">Title</label>
                <input
                  required
                  value={form.title}
                  onChange={(e) => setForm({ ...form, title: e.target.value })}
                  className="w-full border border-gray-200 rounded-xl px-4 py-2.5 text-sm focus:ring-2 focus:ring-violet-500 focus:outline-none"
                  placeholder="e.g. Lab 1: Variables and Types"
                />
              </div>
              <div>
                <label className="block text-xs font-semibold text-gray-600 mb-1.5">Description</label>
                <textarea
                  value={form.description}
                  onChange={(e) => setForm({ ...form, description: e.target.value })}
                  rows={2}
                  className="w-full border border-gray-200 rounded-xl px-4 py-2.5 text-sm focus:ring-2 focus:ring-violet-500 focus:outline-none resize-none"
                />
              </div>
              <div className="grid grid-cols-3 gap-3">
                <div className="col-span-2">
                  <label className="block text-xs font-semibold text-gray-600 mb-1.5">Due Date</label>
                  <input
                    type="datetime-local"
                    value={form.due_at}
                    onChange={(e) => setForm({ ...form, due_at: e.target.value })}
                    className="w-full border border-gray-200 rounded-xl px-4 py-2.5 text-sm focus:outline-none"
                  />
                </div>
                <div>
                  <label className="block text-xs font-semibold text-gray-600 mb-1.5">Points</label>
                  <input
                    type="number"
                    value={form.total_points}
                    onChange={(e) => setForm({ ...form, total_points: Number(e.target.value) })}
                    className="w-full border border-gray-200 rounded-xl px-4 py-2.5 text-sm focus:outline-none"
                  />
                </div>
              </div>
              <div>
                <label className="block text-xs font-semibold text-gray-600 mb-1.5">Language</label>
                <select
                  value={form.language}
                  onChange={(e) => setForm({ ...form, language: e.target.value })}
                  className="border border-gray-200 rounded-xl px-4 py-2.5 text-sm focus:outline-none"
                >
                  <option value="python">Python</option>
                  <option value="r">R</option>
                </select>
              </div>
              <button
                type="submit"
                disabled={creating}
                className="text-white px-5 py-2.5 rounded-xl text-sm font-bold shadow hover:opacity-90 disabled:opacity-60"
                style={{ background: 'linear-gradient(90deg, #7C3AED, #4F46E5)' }}
              >
                {creating ? 'Creating…' : 'Create Assignment'}
              </button>
            </form>
          )}

          {assignments.length === 0 ? (
            <div className="bg-white border-2 border-dashed border-gray-200 rounded-2xl p-10 text-center">
              <div className="text-4xl mb-3">📝</div>
              <p className="text-gray-500 text-sm">No assignments yet.</p>
            </div>
          ) : (
            <div className="space-y-2">
              {assignments.map((a) => (
                <Link
                  key={a.id}
                  to={`/assignments/${a.id}`}
                  className="flex items-center gap-4 bg-white border border-gray-100 rounded-2xl px-5 py-4 shadow-sm card-hover"
                >
                  <div className="w-10 h-10 rounded-xl bg-violet-100 flex items-center justify-center text-lg flex-shrink-0">
                    📝
                  </div>
                  <div className="flex-1">
                    <div className="font-semibold text-sm text-gray-800">{a.title}</div>
                    <div className="text-xs text-gray-400 mt-0.5">
                      {a.due_at ? `Due ${new Date(a.due_at).toLocaleDateString()}` : 'No deadline'} · {a.total_points} pts
                    </div>
                  </div>
                  <span className={`text-xs px-2.5 py-1 rounded-full font-medium capitalize ${
                    a.status === 'published' ? 'bg-emerald-100 text-emerald-700' : 'bg-amber-100 text-amber-700'
                  }`}>
                    {a.status}
                  </span>
                </Link>
              ))}
            </div>
          )}
        </section>
      )}

      {tab === 'exams' && (
        <section>
          {exams.length === 0 ? (
            <div className="bg-white border-2 border-dashed border-gray-200 rounded-2xl p-10 text-center">
              <div className="text-4xl mb-3">📋</div>
              <p className="text-gray-500 text-sm">No exams scheduled.</p>
            </div>
          ) : (
            <div className="space-y-2">
              {exams.map((e) => (
                <Link
                  key={e.id}
                  to={`/exams/${e.id}`}
                  className="flex items-center gap-4 bg-white border border-gray-100 rounded-2xl px-5 py-4 shadow-sm card-hover"
                >
                  <div className="w-10 h-10 rounded-xl bg-indigo-100 flex items-center justify-center text-lg flex-shrink-0">
                    📋
                  </div>
                  <div className="flex-1">
                    <div className="font-semibold text-sm text-gray-800">{e.title}</div>
                    <div className="text-xs text-gray-400 mt-0.5">
                      {e.starts_at ? `Starts: ${new Date(e.starts_at).toLocaleString()}` : 'TBD'} · {e.duration_minutes} min
                    </div>
                  </div>
                </Link>
              ))}
            </div>
          )}
        </section>
      )}
    </div>
  )
}
