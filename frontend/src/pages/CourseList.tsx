import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { coursesApi } from '@/services/api'
import { useAuth } from '@/hooks/useAuth'
import type { Course } from '@/types'

const COURSE_GRADIENTS = [
  'from-violet-100 to-indigo-100',
  'from-cyan-100 to-sky-100',
  'from-emerald-100 to-teal-100',
  'from-orange-100 to-amber-100',
  'from-rose-100 to-pink-100',
  'from-fuchsia-100 to-purple-100',
]

const COURSE_BADGE_COLORS = [
  'bg-violet-100 text-violet-700',
  'bg-cyan-100 text-cyan-700',
  'bg-emerald-100 text-emerald-700',
  'bg-orange-100 text-orange-700',
  'bg-rose-100 text-rose-700',
  'bg-fuchsia-100 text-fuchsia-700',
]

export default function CourseList() {
  const { user } = useAuth()
  const [courses, setCourses] = useState<Course[]>([])
  const [enrollCode, setEnrollCode] = useState('')
  const [msg, setMsg] = useState('')
  const [showCreate, setShowCreate] = useState(false)
  const [form, setForm] = useState({ code: '', name: '', term: '', default_language: 'python' })
  const [creating, setCreating] = useState(false)

  const isProfessor = user?.role === 'professor' || user?.role === 'platform_admin'

  useEffect(() => {
    coursesApi.list().then((r) => setCourses(r.data))
  }, [])

  const handleEnroll = async () => {
    try {
      await coursesApi.selfEnroll(enrollCode)
      setMsg('Enrolled!')
      setEnrollCode('')
      const updated = await coursesApi.list()
      setCourses(updated.data)
    } catch {
      setMsg('Invalid code or already enrolled.')
    }
  }

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault()
    setCreating(true)
    try {
      await coursesApi.create({
        ...form,
        late_submission_policy: 'penalize',
        late_penalty_percent_per_day: 10,
        resubmission_policy: 'best',
        appeal_window_days: 7,
      })
      setShowCreate(false)
      setForm({ code: '', name: '', term: '', default_language: 'python' })
      const updated = await coursesApi.list()
      setCourses(updated.data)
    } catch {
      setMsg('Failed to create course.')
    } finally {
      setCreating(false)
    }
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold text-gray-900">
          {isProfessor ? 'My Courses' : 'Courses'}
        </h1>
        {isProfessor && (
          <button
            onClick={() => setShowCreate(!showCreate)}
            className="text-white px-5 py-2.5 rounded-xl text-sm font-bold shadow-lg hover:opacity-90 transition-all"
            style={{ background: 'linear-gradient(90deg, #7C3AED, #4F46E5)' }}
          >
            {showCreate ? 'Cancel' : '+ New Course'}
          </button>
        )}
      </div>

      {/* Create course form */}
      {showCreate && (
        <form onSubmit={handleCreate} className="bg-white border border-gray-100 rounded-2xl p-6 space-y-4 shadow-sm max-w-lg">
          <h2 className="font-bold text-gray-800">New Course</h2>
          {[
            { key: 'code', label: 'Course Code', placeholder: 'e.g. COMP1010' },
            { key: 'name', label: 'Course Name', placeholder: 'e.g. Introduction to Python' },
            { key: 'term', label: 'Term', placeholder: 'e.g. 2026T3' },
          ].map(({ key, label, placeholder }) => (
            <div key={key}>
              <label className="block text-xs font-semibold text-gray-700 mb-1.5">{label}</label>
              <input
                required
                placeholder={placeholder}
                value={(form as Record<string, string>)[key]}
                onChange={(e) => setForm({ ...form, [key]: e.target.value })}
                className="w-full border border-gray-200 rounded-xl px-4 py-2.5 text-sm focus:ring-2 focus:ring-violet-500 focus:outline-none transition-all"
              />
            </div>
          ))}
          <div>
            <label className="block text-xs font-semibold text-gray-700 mb-1.5">Default Language</label>
            <select
              value={form.default_language}
              onChange={(e) => setForm({ ...form, default_language: e.target.value })}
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
            {creating ? 'Creating…' : 'Create Course'}
          </button>
        </form>
      )}

      {/* Student enroll section */}
      {!isProfessor && (
        <div className="bg-white border border-gray-100 rounded-2xl p-5 shadow-sm">
          <h3 className="font-bold text-gray-800 mb-3 text-sm">Join a course</h3>
          <div className="flex gap-2 items-center">
            <input
              placeholder="Enter enrollment code"
              value={enrollCode}
              onChange={(e) => setEnrollCode(e.target.value)}
              onKeyDown={(e) => e.key === 'Enter' && handleEnroll()}
              className="border border-gray-200 rounded-xl px-4 py-2.5 text-sm focus:ring-2 focus:ring-violet-500 focus:outline-none flex-1 max-w-xs"
            />
            <button
              onClick={handleEnroll}
              className="text-white px-5 py-2.5 rounded-xl text-sm font-bold shadow hover:opacity-90"
              style={{ background: 'linear-gradient(90deg, #7C3AED, #4F46E5)' }}
            >
              Enroll
            </button>
            {msg && (
              <span className={`text-sm font-medium ${msg.includes('Enrolled') ? 'text-emerald-600' : 'text-red-500'}`}>
                {msg}
              </span>
            )}
          </div>
        </div>
      )}

      {msg && isProfessor && (
        <p className="text-sm text-red-500">{msg}</p>
      )}

      {/* Course grid */}
      {courses.length === 0 ? (
        <div className="bg-white border-2 border-dashed border-violet-200 rounded-2xl p-14 text-center">
          <div className="text-5xl mb-4">{isProfessor ? '🎓' : '📖'}</div>
          <p className="text-gray-600 font-medium mb-2">
            {isProfessor ? "No courses yet." : "You're not enrolled in any courses."}
          </p>
          <p className="text-gray-400 text-sm">
            {isProfessor ? 'Create your first course above.' : 'Ask your professor for an enrollment code.'}
          </p>
        </div>
      ) : (
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
          {courses.map((c, i) => (
            <Link
              key={c.id}
              to={`/courses/${c.id}`}
              className="block bg-white rounded-2xl border border-gray-100 shadow-sm overflow-hidden card-hover"
            >
              <div className={`bg-gradient-to-br ${COURSE_GRADIENTS[i % COURSE_GRADIENTS.length]} p-5`}>
                <span className={`text-xs font-bold px-2.5 py-1 rounded-full ${COURSE_BADGE_COLORS[i % COURSE_BADGE_COLORS.length]}`}>
                  {c.code}
                </span>
                <h3 className="font-bold text-gray-800 mt-3 text-sm leading-snug">{c.name}</h3>
                <p className="text-xs text-gray-500 mt-1">{c.term}</p>
              </div>
              <div className="px-4 py-3 flex items-center justify-between">
                <span className={`text-xs px-2 py-0.5 rounded-full font-medium capitalize ${
                  c.status === 'active' ? 'bg-emerald-100 text-emerald-700'
                  : c.status === 'archived' ? 'bg-gray-100 text-gray-500'
                  : 'bg-amber-100 text-amber-700'
                }`}>
                  {c.status}
                </span>
                <span className="text-xs text-violet-600 font-semibold">Open →</span>
              </div>
            </Link>
          ))}
        </div>
      )}
    </div>
  )
}
