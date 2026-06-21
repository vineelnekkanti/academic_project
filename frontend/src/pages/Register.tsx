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
      const detail = (err as { response?: { data?: { detail?: string } } })?.response?.data?.detail
      setError(detail ?? 'Registration failed')
    } finally {
      setLoading(false)
    }
  }

  if (success) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-gray-100">
        <div className="bg-white p-8 rounded-xl shadow-md max-w-sm text-center space-y-4">
          <h2 className="text-xl font-semibold text-green-700">Account created!</h2>
          <p className="text-gray-600 text-sm">Check your email to verify your account before logging in.</p>
          <Link to="/login" className="text-blue-600 hover:underline text-sm">Go to Login</Link>
        </div>
      </div>
    )
  }

  return (
    <div className="min-h-screen flex items-center justify-center bg-gray-100">
      <form onSubmit={handleSubmit} className="bg-white p-8 rounded-xl shadow-md w-full max-w-sm space-y-4">
        <h1 className="text-2xl font-bold text-center text-blue-700">AcademiCode</h1>
        <h2 className="text-lg font-semibold text-center text-gray-700">Create Account</h2>
        {error && <p className="text-red-600 text-sm bg-red-50 p-2 rounded">{error}</p>}
        {['name', 'email', 'zid', 'password'].map((field) => (
          <div key={field}>
            <label className="block text-sm font-medium mb-1 capitalize">
              {field === 'zid' ? 'Student ID (optional)' : field}
            </label>
            <input
              name={field}
              type={field === 'password' ? 'password' : 'text'}
              value={(form as Record<string, string>)[field]}
              onChange={handleChange}
              required={field !== 'zid'}
              className="w-full border rounded px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
            />
          </div>
        ))}
        <p className="text-xs text-gray-400">Password: 12+ characters, upper+lower+digit+special</p>
        <button
          type="submit"
          disabled={loading}
          className="w-full bg-blue-700 text-white py-2 rounded font-semibold hover:bg-blue-800 disabled:opacity-60"
        >
          {loading ? 'Creating account...' : 'Register'}
        </button>
        <p className="text-sm text-center text-gray-500">
          Already have an account?{' '}
          <Link to="/login" className="text-blue-600 hover:underline">Sign In</Link>
        </p>
      </form>
    </div>
  )
}
