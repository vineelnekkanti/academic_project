import { useState, type FormEvent } from 'react'
import { Link } from 'react-router-dom'
import { useAuth } from '@/hooks/useAuth'

export default function Login() {
  const { login } = useAuth()
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState<string | null>(null)
  const [loading, setLoading] = useState(false)

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault()
    setError(null)
    setLoading(true)
    try {
      await login(email, password)
    } catch (err: unknown) {
      const data = (err as { response?: { data?: { detail?: unknown; message?: string } } })?.response?.data
      const detail = data?.detail
      const msg = Array.isArray(detail)
        ? detail.map((d: unknown) => (d as { msg?: string })?.msg ?? String(d)).join('; ')
        : typeof detail === 'string' ? detail : (data?.message ?? 'Login failed. Please check your credentials.')
      setError(msg)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div
      className="min-h-screen flex items-center justify-center p-4"
      style={{ background: 'linear-gradient(135deg, #6D28D9 0%, #4F46E5 50%, #06B6D4 100%)' }}
    >
      <div className="w-full max-w-sm">
        {/* Logo */}
        <div className="text-center mb-8">
          <div className="text-5xl mb-3">⚡</div>
          <h1 className="text-3xl font-bold text-white">AcademiCode</h1>
          <p className="text-white/70 text-sm mt-1">Your AI-powered learning platform</p>
        </div>

        <form
          onSubmit={handleSubmit}
          className="bg-white rounded-2xl shadow-2xl p-8 space-y-5"
        >
          <h2 className="text-xl font-bold text-gray-800">Welcome back</h2>

          {error && (
            <div className="bg-red-50 border border-red-200 text-red-700 text-sm p-3 rounded-xl">
              {error}
            </div>
          )}

          <div>
            <label className="block text-sm font-semibold text-gray-700 mb-1.5">Email</label>
            <input
              type="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              required
              placeholder="you@university.edu"
              className="w-full border border-gray-200 rounded-xl px-4 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-violet-500 focus:border-transparent transition-all"
            />
          </div>

          <div>
            <label className="block text-sm font-semibold text-gray-700 mb-1.5">Password</label>
            <input
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              required
              placeholder="••••••••"
              className="w-full border border-gray-200 rounded-xl px-4 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-violet-500 focus:border-transparent transition-all"
            />
          </div>

          <button
            type="submit"
            disabled={loading}
            className="w-full text-white py-3 rounded-xl font-bold text-sm hover:opacity-90 disabled:opacity-60 transition-all shadow-lg"
            style={{ background: 'linear-gradient(90deg, #7C3AED, #4F46E5)' }}
          >
            {loading ? 'Signing in…' : 'Sign In →'}
          </button>

          <p className="text-sm text-center text-gray-500">
            New here?{' '}
            <Link to="/register" className="text-violet-600 font-semibold hover:underline">
              Create account
            </Link>
          </p>
        </form>
      </div>
    </div>
  )
}
