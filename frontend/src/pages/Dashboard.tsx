import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { useAuth } from '@/hooks/useAuth'
import { coursesApi } from '@/services/api'
import type { Course } from '@/types'

export default function Dashboard() {
  const { user } = useAuth()
  const [courses, setCourses] = useState<Course[]>([])

  useEffect(() => {
    coursesApi.list().then((r) => setCourses(r.data)).catch(() => {})
  }, [])

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold">Welcome, {user?.name}</h1>
      <p className="text-gray-500 text-sm">Role: {user?.role}</p>

      <section>
        <div className="flex items-center justify-between mb-3">
          <h2 className="text-lg font-semibold">Your Courses</h2>
          <Link to="/courses" className="text-blue-600 text-sm hover:underline">View all</Link>
        </div>
        {courses.length === 0 ? (
          <p className="text-gray-400 text-sm">No courses yet.</p>
        ) : (
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
            {courses.slice(0, 6).map((c) => (
              <Link
                key={c.id}
                to={`/courses/${c.id}`}
                className="block bg-white p-4 rounded-xl border hover:shadow-md transition"
              >
                <div className="font-semibold text-blue-700">{c.code}</div>
                <div className="text-sm text-gray-700">{c.name}</div>
                <div className="text-xs text-gray-400 mt-1">{c.term} · {c.status}</div>
              </Link>
            ))}
          </div>
        )}
      </section>
    </div>
  )
}
