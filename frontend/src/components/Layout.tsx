import { Outlet, Link, useLocation } from 'react-router-dom'
import { useAuth } from '@/hooks/useAuth'

export default function Layout() {
  const { user, signOut } = useAuth()
  const location = useLocation()
  const isStaff = user?.role === 'professor' || user?.role === 'ta' || user?.role === 'platform_admin'

  const navLink = (to: string, label: string) => {
    const active = location.pathname === to || location.pathname.startsWith(to + '/')
    return (
      <Link
        to={to}
        className={`text-sm px-3 py-1.5 rounded-full transition-all ${
          active
            ? 'bg-white/20 text-white font-medium'
            : 'text-white/80 hover:text-white hover:bg-white/10'
        }`}
      >
        {label}
      </Link>
    )
  }

  const roleColors: Record<string, string> = {
    professor: 'bg-amber-400 text-amber-900',
    student: 'bg-cyan-400 text-cyan-900',
    ta: 'bg-emerald-400 text-emerald-900',
    platform_admin: 'bg-rose-400 text-rose-900',
  }
  const roleBadge = roleColors[user?.role ?? ''] ?? 'bg-gray-300 text-gray-700'

  return (
    <div className="min-h-screen flex flex-col">
      <nav
        className="text-white px-6 py-3 flex items-center gap-3 shadow-lg"
        style={{ background: 'linear-gradient(90deg, #6D28D9, #4F46E5)' }}
      >
        <Link to="/dashboard" className="font-bold text-xl tracking-tight mr-2 flex items-center gap-2">
          <span className="text-yellow-300">⚡</span>
          AcademiCode
        </Link>

        <div className="flex items-center gap-1">
          {navLink('/courses', 'Courses')}
          {isStaff && navLink('/grading', 'Grading')}
          {user?.role === 'platform_admin' && navLink('/admin', 'Admin')}
        </div>

        <div className="ml-auto flex items-center gap-3">
          <span className={`text-xs px-2.5 py-0.5 rounded-full font-semibold capitalize ${roleBadge}`}>
            {user?.role}
          </span>
          <span className="text-sm text-white/90">{user?.name}</span>
          <button
            onClick={signOut}
            className="text-sm text-white/70 hover:text-white border border-white/30 px-3 py-1 rounded-full hover:bg-white/10 transition-all"
          >
            Log out
          </button>
        </div>
      </nav>

      <main className="flex-1 p-6 max-w-7xl mx-auto w-full">
        <Outlet />
      </main>
    </div>
  )
}
