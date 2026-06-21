import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { coursesApi } from '@/services/api'
import type { Course } from '@/types'

export default function CourseList() {
  const [courses, setCourses] = useState<Course[]>([])
  const [enrollCode, setEnrollCode] = useState('')
  const [msg, setMsg] = useState('')

  useEffect(() => {
    coursesApi.list().then((r) => setCourses(r.data))
  }, [])

  const handleEnroll = async () => {
    try {
      await coursesApi.selfEnroll(enrollCode)
      setMsg('Enrolled successfully!')
      const updated = await coursesApi.list()
      setCourses(updated.data)
    } catch {
      setMsg('Invalid code or already enrolled.')
    }
  }

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold">Courses</h1>
      <div className="flex gap-2 items-center">
        <input
          placeholder="Enroll code"
          value={enrollCode}
          onChange={(e) => setEnrollCode(e.target.value)}
          className="border rounded px-3 py-2 text-sm focus:ring-2 focus:ring-blue-500 focus:outline-none"
        />
        <button
          onClick={handleEnroll}
          className="bg-blue-700 text-white px-4 py-2 rounded text-sm hover:bg-blue-800"
        >
          Enroll
        </button>
        {msg && <span className="text-sm text-gray-600">{msg}</span>}
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
        {courses.map((c) => (
          <Link
            key={c.id}
            to={`/courses/${c.id}`}
            className="bg-white border rounded-xl p-4 hover:shadow-md transition"
          >
            <div className="font-semibold text-blue-700">{c.code}</div>
            <div className="text-sm">{c.name}</div>
            <div className="text-xs text-gray-400 mt-1">{c.term} · {c.status}</div>
          </Link>
        ))}
      </div>
    </div>
  )
}
