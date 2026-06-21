import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { useAuth } from '@/hooks/useAuth'
import { coursesApi } from '@/services/api'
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

function getHour() { return new Date().getHours() }
function greeting() {
  const h = getHour()
  if (h < 12) return 'Good morning'
  if (h < 17) return 'Good afternoon'
  return 'Good evening'
}

export default function Dashboard() {
  const { user } = useAuth()
  const [courses, setCourses] = useState<Course[]>([])
  const [loadError, setLoadError] = useState(false)

  const isProfessor = user?.role === 'professor' || user?.role === 'platform_admin'

  useEffect(() => {
    coursesApi.list()
      .then((r) => setCourses(r.data))
      .catch(() => setLoadError(true))
  }, [])

  const activeCourses = courses.filter((c) => c.status === 'active')
  const draftCourses = courses.filter((c) => c.status === 'draft')

  return (
    <div className="space-y-8">
      {/* Hero card */}
      <div
        className="rounded-2xl p-7 text-white relative overflow-hidden"
        style={{ background: 'linear-gradient(135deg, #6D28D9 0%, #4F46E5 60%, #06B6D4 100%)' }}
      >
        <div className="absolute -right-10 -top-10 w-48 h-48 rounded-full bg-white/5" />
        <div className="absolute -right-4 bottom-0 w-32 h-32 rounded-full bg-white/5" />
        <div className="relative">
          <p className="text-white/70 text-sm font-medium mb-1">{greeting()},</p>
          <h1 className="text-3xl font-bold mb-1">{user?.name?.split(' ')[0]} 👋</h1>
          <p className="text-white/75 text-sm capitalize">{user?.role}</p>
        </div>
      </div>

      {/* Stats row */}
      <div className={`grid ${isProfessor ? 'grid-cols-3' : 'grid-cols-2'} gap-4`}>
        <div className="bg-white rounded-2xl p-5 shadow-sm border border-violet-100">
          <p className="text-3xl font-bold text-violet-600">{courses.length}</p>
          <p className="text-sm text-gray-500 mt-1">{isProfessor ? 'Courses created' : 'Enrolled courses'}</p>
        </div>
        <div className="bg-white rounded-2xl p-5 shadow-sm border border-cyan-100">
          <p className="text-3xl font-bold text-cyan-600">{activeCourses.length}</p>
          <p className="text-sm text-gray-500 mt-1">Active now</p>
        </div>
        {isProfessor && (
          <div className="bg-white rounded-2xl p-5 shadow-sm border border-amber-100">
            <p className="text-3xl font-bold text-amber-500">{draftCourses.length}</p>
            <p className="text-sm text-gray-500 mt-1">Drafts</p>
          </div>
        )}
      </div>

      {/* Quick actions for professor */}
      {isProfessor && (
        <div>
          <h2 className="text-lg font-bold text-gray-800 mb-3">Quick actions</h2>
          <div className="grid grid-cols-2 sm:grid-cols-3 gap-3">
            <Link
              to="/courses"
              className="flex items-center gap-3 bg-white rounded-2xl p-4 border border-violet-100 shadow-sm card-hover group"
            >
              <div className="w-10 h-10 rounded-xl bg-violet-100 flex items-center justify-center text-xl flex-shrink-0 group-hover:scale-110 transition-transform">
                📚
              </div>
              <div>
                <div className="font-semibold text-sm text-gray-800">My Courses</div>
                <div className="text-xs text-gray-400">Create & manage</div>
              </div>
            </Link>
            <Link
              to="/grading"
              className="flex items-center gap-3 bg-white rounded-2xl p-4 border border-emerald-100 shadow-sm card-hover group"
            >
              <div className="w-10 h-10 rounded-xl bg-emerald-100 flex items-center justify-center text-xl flex-shrink-0 group-hover:scale-110 transition-transform">
                ✅
              </div>
              <div>
                <div className="font-semibold text-sm text-gray-800">Grading Queue</div>
                <div className="text-xs text-gray-400">Review submissions</div>
              </div>
            </Link>
            <Link
              to="/courses"
              className="flex items-center gap-3 bg-white rounded-2xl p-4 border border-cyan-100 shadow-sm card-hover group"
            >
              <div className="w-10 h-10 rounded-xl bg-cyan-100 flex items-center justify-center text-xl flex-shrink-0 group-hover:scale-110 transition-transform">
                ✨
              </div>
              <div>
                <div className="font-semibold text-sm text-gray-800">New Course</div>
                <div className="text-xs text-gray-400">Start from scratch</div>
              </div>
            </Link>
          </div>
        </div>
      )}

      {/* Courses */}
      <section>
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-lg font-bold text-gray-800">
            {isProfessor ? 'Your courses' : 'Continue learning'}
          </h2>
          <Link to="/courses" className="text-sm text-violet-600 font-semibold hover:underline">
            {isProfessor ? 'Manage all →' : 'All courses →'}
          </Link>
        </div>

        {loadError && (
          <p className="text-red-500 text-sm">Could not load courses. Try refreshing.</p>
        )}

        {!loadError && courses.length === 0 && (
          <div className="bg-white border-2 border-dashed border-violet-200 rounded-2xl p-10 text-center">
            <div className="text-4xl mb-3">{isProfessor ? '🎓' : '📖'}</div>
            <p className="text-gray-600 font-medium mb-2">
              {isProfessor ? "You haven't created any courses yet." : "You're not enrolled in any courses yet."}
            </p>
            <p className="text-gray-400 text-sm mb-4">
              {isProfessor
                ? 'Build your first course in minutes with AI-generated content or file upload.'
                : 'Join a course using your enrollment code.'}
            </p>
            <Link
              to="/courses"
              className="inline-block text-white px-6 py-2.5 rounded-xl text-sm font-bold shadow-lg hover:opacity-90 transition-all"
              style={{ background: 'linear-gradient(90deg, #7C3AED, #4F46E5)' }}
            >
              {isProfessor ? '+ Create First Course' : 'Browse Courses'}
            </Link>
          </div>
        )}

        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
          {courses.map((c, i) => (
            <Link
              key={c.id}
              to={`/courses/${c.id}`}
              className="block bg-white rounded-2xl border border-gray-100 shadow-sm overflow-hidden card-hover"
            >
              <div className={`bg-gradient-to-br ${COURSE_GRADIENTS[i % COURSE_GRADIENTS.length]} p-4`}>
                <span className={`text-xs font-bold px-2.5 py-1 rounded-full ${COURSE_BADGE_COLORS[i % COURSE_BADGE_COLORS.length]}`}>
                  {c.code}
                </span>
                <h3 className="font-bold text-gray-800 mt-2 text-sm leading-snug">{c.name}</h3>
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
      </section>
    </div>
  )
}
