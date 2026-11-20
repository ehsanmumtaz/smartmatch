import {
  createContext,
  useContext,
  useState,
  useEffect,
  type ReactNode,
} from 'react'
import authService from '@/services/authService'
import type { User } from '@/types'

interface AuthContextType {
  user:            User | null
  isAuthenticated: boolean
  isLoading:       boolean
  login:           (email: string, password: string) => Promise<User>
  logout:          () => Promise<void>
  updateUser:      (user: User) => void
}

const AuthContext = createContext<AuthContextType | undefined>(undefined)

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user,      setUser]      = useState<User | null>(null)
  const [isLoading, setIsLoading] = useState(true)

  // Restore user from localStorage on app load
  useEffect(() => {
    const stored = authService.getStoredUser()
    const token  = authService.getAccessToken()

    if (stored && token) {
      setUser(stored)
      // Silently refresh user data in background
      authService.getMe()
        .then(fresh => {
          setUser(fresh)
          localStorage.setItem('user', JSON.stringify(fresh))
        })
        .catch(() => {
          // Token invalid — clear everything
          localStorage.removeItem('access_token')
          localStorage.removeItem('refresh_token')
          localStorage.removeItem('user')
          setUser(null)
        })
    }

    setIsLoading(false)
  }, [])

  const login = async (email: string, password: string): Promise<User> => {
    const { user } = await authService.login(email, password)
    setUser(user)
    return user
  }

  const logout = async () => {
    const refresh = authService.getRefreshToken()
    if (refresh) {
      await authService.logout(refresh)
    }
    setUser(null)
  }

  const updateUser = (updated: User) => {
    setUser(updated)
    localStorage.setItem('user', JSON.stringify(updated))
  }

  return (
    <AuthContext.Provider value={{
      user,
      isAuthenticated: !!user,
      isLoading,
      login,
      logout,
      updateUser,
    }}>
      {children}
    </AuthContext.Provider>
  )
}

export function useAuth() {
  const ctx = useContext(AuthContext)
  if (!ctx) throw new Error('useAuth must be inside AuthProvider')
  return ctx
}