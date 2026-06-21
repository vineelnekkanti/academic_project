import { useEffect, useState } from 'react'
import { useParams, Link } from 'react-router-dom'
import { coursesApi, assignmentsApi, examsApi } from '@/services/api'
import type { Course, Assignment, Exam } from '@/types'

export default function CourseDetail() {
  const { courseId } = useParams<{ courseId: string }>()
  const [course, setCourse] = useState<Course | null>(null)
  const [assignments, setAssignments] = useState<Assignment[]>([])
  const [exams, setExams] = useState<Exam[]>([])

  useEffect(() => {
    if (!courseId) return
    coursesApi.get(courseId).then((r) => setCourse(r.data))
    assignmentsApi.list(courseId).then((r) => setAssignments(r.data))
    examsApi.list(courseId).then((r) => setExams(r.data))
  }, [courseId])

  if (!course) return <div className="text-gray-500">Loading...</div>

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-2xl font-bold">{course.code}: {course.name}</h1>
        <p className="text-gray-500 text-sm">{course.term} · {course.status}</p>
        {course.description && <p className="mt-2 text-gray-700">{course.description}</p>}
      </div>

      <section>
        <h2 className="text-lg font-semibold mb-3">Assignments</h2>
        {assignments.length === 0 ? (
          <p className="text-gray-400 text-sm">No assignments published yet.</p>
        ) : (
          <div className="space-y-2">
            {assignments.map((a) => (
              <Link
                key={a.id}
                to={`/assignments/${a.id}`}
                className="block bg-white border rounded-lg px-4 py-3 hover:shadow-sm transition"
              >
                <div className="font-medium">{a.title}</div>
                <div className="text-xs text-gray-400">
                  {a.due_at ? `Due: ${new Date(a.due_at).toLocaleString()}` : 'No deadline'} · {a.total_points} pts
                </div>
              </Link>
            ))}
          </div>
        )}
      </section>

      <section>
        <h2 className="text-lg font-semibold mb-3">Exams</h2>
        {exams.length === 0 ? (
          <p className="text-gray-400 text-sm">No exams scheduled.</p>
        ) : (
          <div className="space-y-2">
            {exams.map((e) => (
              <Link
                key={e.id}
                to={`/exams/${e.id}`}
                className="block bg-white border rounded-lg px-4 py-3 hover:shadow-sm transition"
              >
                <div className="font-medium">{e.title}</div>
                <div className="text-xs text-gray-400">
                  {e.starts_at ? `Starts: ${new Date(e.starts_at).toLocaleString()}` : 'TBD'} · {e.duration_minutes} min
                </div>
              </Link>
            ))}
          </div>
        )}
      </section>
    </div>
  )
}
