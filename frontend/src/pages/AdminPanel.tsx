import { useAuth } from '@/hooks/useAuth'
import { useNavigate } from 'react-router-dom'
import { useEffect, useState } from 'react'
import { auditApi } from '@/services/api'
import type { AuditEvent } from '@/types'

export default function AdminPanel() {
  const { user } = useAuth()
  const navigate = useNavigate()
  const [events, setEvents] = useState<AuditEvent[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    if (user && user.role !== 'platform_admin') navigate('/dashboard')
  }, [user, navigate])

  useEffect(() => {
    auditApi.list(undefined, 50).then((r) => {
      setEvents(r.data)
    }).catch(() => {}).finally(() => setLoading(false))
  }, [])

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold">Admin Panel</h1>
      <p className="text-gray-500 text-sm">Platform administration — audit logs and system links.</p>

      <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
        <a href="/api/v1/docs" target="_blank" className="bg-white border rounded-xl p-5 hover:shadow-md transition block">
          <h2 className="font-semibold text-lg mb-1">API Docs</h2>
          <p className="text-sm text-gray-500">Browse all FastAPI endpoints interactively.</p>
        </a>
        <a href="/api/v1/audit/events" target="_blank" className="bg-white border rounded-xl p-5 hover:shadow-md transition block">
          <h2 className="font-semibold text-lg mb-1">Raw Audit Log</h2>
          <p className="text-sm text-gray-500">Full JSON audit events via API.</p>
        </a>
        <div className="bg-white border rounded-xl p-5">
          <h2 className="font-semibold text-lg mb-1">Logged in as</h2>
          <p className="text-sm text-gray-700">{user?.name}</p>
          <p className="text-xs text-gray-400">{user?.email}</p>
          <span className="inline-block mt-1 text-xs bg-purple-100 text-purple-700 px-2 py-0.5 rounded-full">platform_admin</span>
        </div>
      </div>

      <section className="bg-white border rounded-xl p-5">
        <h2 className="font-semibold text-lg mb-3">Recent Audit Events</h2>
        {loading ? (
          <p className="text-sm text-gray-400">Loading…</p>
        ) : events.length === 0 ? (
          <p className="text-sm text-gray-400">No audit events recorded yet.</p>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead>
                <tr className="text-left text-xs text-gray-500 border-b">
                  <th className="pb-2 pr-4">Action</th>
                  <th className="pb-2 pr-4">Resource</th>
                  <th className="pb-2 pr-4">Actor</th>
                  <th className="pb-2">Time</th>
                </tr>
              </thead>
              <tbody className="divide-y">
                {events.map((e) => (
                  <tr key={e.id} className="text-gray-700">
                    <td className="py-2 pr-4">
                      <span className="bg-gray-100 text-gray-700 text-xs px-1.5 py-0.5 rounded font-mono">{e.action}</span>
                    </td>
                    <td className="py-2 pr-4 text-xs text-gray-500">
                      {e.resource_type}<br />
                      <span className="font-mono text-gray-400">{e.resource_id.slice(0, 8)}…</span>
                    </td>
                    <td className="py-2 pr-4 text-xs font-mono text-gray-400">
                      {e.actor_id ? e.actor_id.slice(0, 8) + '…' : 'system'}
                    </td>
                    <td className="py-2 text-xs text-gray-400">
                      {new Date(e.created_at).toLocaleString()}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>
    </div>
  )
}
