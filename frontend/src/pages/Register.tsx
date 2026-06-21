import { useState, type ChangeEvent, type FormEvent } from 'react'
import { Link } from 'react-router-dom'
import { useAuth } from '@/hooks/useAuth'

export default function Register() {
  const { register } = useAuth()
  const [form, setForm] = useState({ email: '', name: '', password: '', zid: '' })
  const [error, setError] = useState<string | null>(null)
  const [success, setSuccess] = useState(false)
  const [loading, setLoading] = useState(false)

  const handleChange = (e: ChangeEvent<HTMLInputElement>) =>
    setForm({ ...form, [e.target.name]: e.target.value })

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault()
    setError(null)
    setLoading(true)
    try {
      await register(form.email, form.name, form.password, form.zid || undefined)
      setSuccess(true)
    } catch (err: unknown) {
      const data = (err as { response?: { data?: { detail?: unknown; message?: string } } })?.response?.data
      const detail = data?.detail
      const errorMsg = Array.isArray(detail)
        ? detail.map((d: unknown) => (d as { msg?: string })?.msg ?? String(d)).join('; ')
        : typeof detail === 'string'
        ? detail
        : (data?.message ?? 'Registration failed')
      setError(errorMsg)
    } finally {
      setLoading(false)
    }
  }

  if (success) {
    return (
      <div
        className="min-h-screen flex items-center justify-center p-4"
        style={{ background: 'linear-gradient(135deg, #6D28D9 0%, #4F46E5 50%, #06B6D4 100%)' }}
      >
        <div className="bg-white rounded-2xl shadow-2xl p-8 max-w-sm text-center space-y-4">
          <div className="text-5xl">🎉</div>
          <h2 className="text-xl font-bold text-gray-800">Account created!</h2>
          <p className="text-gray-500 text-sm">Check your email to verify your account before logging in.</p>
          <Link
            to="/login"
            className="inline-block text-white px-6 py-2.5 rounded-xl text-sm font-bold shadow-lg hover:opacity-90"
            style={{ background: 'linear-gradient(90deg, #7C3AED, #4F46E5)' }}
          >
            Go to Login →
          </Link>
        </div>
      </div>
    )
  }

  const fieldLabels: Record<string, string> = {
    name: 'Full name',
    email: 'Email',
    zid: 'Student ID (optional)',
    password: 'Password',
  }

  return (
    <div
      className="min-h-screen flex items-center justify-center p-4"
      style={{ background: 'linear-gradient(135deg, #6D28D9 0%, #4F46E5 50%, #06B6D4 100%)' }}
    >
      <div className="w-full max-w-sm">
        <div className="text-center mb-8">
          <div className="text-5xl mb-3">⚡</div>
          <h1 className="text-3xl font-bold text-white">AcademiCode</h1>
          <p className="text-white/70 text-sm mt-1">Your AI-powered learning platform</p>
        </div>

        <form onSubmit={handleSubmit} className="bg-white rounded-2xl shadow-2xl p-8 space-y-4">
          <h2 className="text-xl font-bold text-gray-800">Create account</h2>

          {error && (
            <div className="bg-red-50 border border-red-200 text-red-700 text-sm p-3 rounded-xl">
              {error}
            </div>
          )}

          {['name', 'email', 'zid', 'password'].map((field) => (
            <div key={field}>
              <label className="block text-sm font-semibold text-gray-700 mb-1.5">
                {fieldLabels[field]}
              </label>
              <input
                name={field}
                type={field === 'password' ? 'password' : field === 'email' ? 'email' : 'text'}
                value={(form as Record<string, string>)[field]}
                onChange={handleChange}
                required={field !== 'zid'}
                placeholder={field === 'password' ? '••••••••' : field === 'email' ? 'you@university.edu' : ''}
                className="w-full border border-gray-200 rounded-xl px-4 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-violet-500 focus:border-transparent transition-all"
              />
            </div>
          ))}

          <p className="text-xs text-gray-400">
            Password requires 12+ chars with uppercase, lowercase, digit, and special character.
          </p>

          <button
            type="submit"
            disabled={loading}
            className="w-full text-white py-3 rounded-xl font-bold text-sm hover:opacity-90 disabled:opacity-60 transition-all shadow-lg"
            style={{ background: 'linear-gradient(90deg, #7C3AED, #4F46E5)' }}
          >
            {loading ? 'Creating account…' : 'Create Account →'}
          </button>

          <p className="text-sm text-center text-gray-500">
            Already have an account?{' '}
            <Link to="/login" className="text-violet-600 font-semibold hover:underline">
              Sign in
            </Link>
          </p>
        </form>
      </div>
    </div>
  )
}
