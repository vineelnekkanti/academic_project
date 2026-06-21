import { useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import { useAuthStore } from '@/store/auth'
import { authApi } from '@/services/api'

export function useAuth() {
  const { accessToken, user, setUser, logout, isAuthenticated, setTokens } = useAuthStore()
  const navigate = useNavigate()

  useEffect(() => {
    if (accessToken && !user) {
      authApi.me()
        .then((res) => setUser(res.data))
        .catch(() => {
          logout()
          navigate('/login')
        })
    }
  }, [accessToken, user, setUser, logout, navigate])

  const login = async (email: string, password: string) => {
    const res = await authApi.login(email, password)
    setTokens(res.data.access_token, res.data.refresh_token)
    const meRes = await authApi.me()
    setUser(meRes.data)
    navigate('/dashboard')
  }

  const register = async (email: string, name: string, password: string, zid?: string) => {
    await authApi.register(email, name, password, zid)
  }

  const signOut = () => {
    logout()
    navigate('/login')
  }

  return { user, isAuthenticated: isAuthenticated(), login, register, signOut }
}
