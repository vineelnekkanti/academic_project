import { Outlet, Link } from 'react-router-dom'
import { useAuth } from '@/hooks/useAuth'

export default function Layout() {
  const { user, signOut } = useAuth()

  return (
    <div className="min-h-screen flex flex-col">
      <nav className="bg-blue-700 text-white px-6 py-3 flex items-center gap-6">
        <Link to="/dashboard" className="font-bold text-lg tracking-tight">AcademiCode</Link>
        <Link to="/courses" className="hover:underline text-sm">Courses</Link>
        {user?.role && ['PROFESSOR', 'TA', 'PLATFORM_ADMIN'].includes(user.role) && (
          <Link to="/grading" className="hover:underline text-sm">Grading Queue</Link>
        )}
        {user?.role === 'PLATFORM_ADMIN' && (
          <Link to="/admin" className="hover:underline text-sm">Admin</Link>
        )}
        <div className="ml-auto flex items-center gap-4 text-sm">
          <span>{user?.name}</span>
          <button onClick={signOut} className="hover:underline">Log out</button>
        </div>
      </nav>
      <main className="flex-1 p-6 max-w-7xl mx-auto w-full">
        <Outlet />
      </main>
    </div>
  )
}
