import { Navigate, Outlet } from 'react-router-dom'
import { useAuthStore } from '@/store/auth'
import { useAuth } from '@/hooks/useAuth'

export default function ProtectedRoute() {
  const token = useAuthStore((s) => s.accessToken)
  const { user, loading } = useAuth()

  if (!token) return <Navigate to="/login" replace />
  if (loading) return null
  if (!user) return <Navigate to="/login" replace />
  return <Outlet />
}
