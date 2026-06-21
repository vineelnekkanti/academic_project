import { useAuth } from '@/hooks/useAuth'
import { useNavigate } from 'react-router-dom'
import { useEffect } from 'react'

export default function AdminPanel() {
  const { user } = useAuth()
  const navigate = useNavigate()

  useEffect(() => {
    if (user && user.role !== 'PLATFORM_ADMIN') navigate('/dashboard')
  }, [user, navigate])

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold">Admin Panel</h1>
      <p className="text-gray-500 text-sm">Platform administration — user management, audit logs, system health.</p>

      <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
        <div className="bg-white border rounded-xl p-5">
          <h2 className="font-semibold text-lg mb-2">Audit Logs</h2>
          <p className="text-sm text-gray-500">Review all platform actions and security events.</p>
          <a href="/api/v1/audit/events" target="_blank" className="text-blue-600 text-sm hover:underline mt-2 block">
            View via API →
          </a>
        </div>
        <div className="bg-white border rounded-xl p-5">
          <h2 className="font-semibold text-lg mb-2">Reports</h2>
          <p className="text-sm text-gray-500">Grade analytics and CSV exports per course.</p>
          <a href="/api/v1/docs" target="_blank" className="text-blue-600 text-sm hover:underline mt-2 block">
            API Docs →
          </a>
        </div>
      </div>
    </div>
  )
}
