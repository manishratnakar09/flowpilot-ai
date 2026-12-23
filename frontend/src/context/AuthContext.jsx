import React, { createContext, useContext, useEffect, useState } from 'react'
import api from '../services/api'

const AuthContext = createContext()

export function AuthProvider({ children }) {
  const [user, setUser] = useState(() => {
    const saved = localStorage.getItem('flowpilot_user')
    return saved ? JSON.parse(saved) : null
  })
  const [token, setToken] = useState(() => localStorage.getItem('flowpilot_token'))
  const [loading, setLoading] = useState(!!localStorage.getItem('flowpilot_token'))

  useEffect(() => {
    if (!token) {
      setLoading(false)
      return
    }
    api.get('/auth/me')
      .then((res) => {
        setUser(res.data)
        localStorage.setItem('flowpilot_user', JSON.stringify(res.data))
      })
      .catch(() => logout())
      .finally(() => setLoading(false))
  }, [token])

  const persistAuth = (data) => {
    localStorage.setItem('flowpilot_token', data.access_token)
    localStorage.setItem('flowpilot_user', JSON.stringify(data.user))
    setToken(data.access_token)
    setUser(data.user)
  }

  const login = async (email, password) => {
    const { data } = await api.post('/auth/login', { email, password })
    persistAuth(data)
    return data.user
  }

  const register = async (payload) => {
    const { data } = await api.post('/auth/register', payload)
    persistAuth(data)
    return data.user
  }

  const logout = () => {
    localStorage.removeItem('flowpilot_token')
    localStorage.removeItem('flowpilot_user')
    setToken(null)
    setUser(null)
  }

  return (
    <AuthContext.Provider value={{ user, token, loading, login, register, logout, isAuthenticated: !!token && !!user }}>
      {children}
    </AuthContext.Provider>
  )
}

export const useAuth = () => useContext(AuthContext)
