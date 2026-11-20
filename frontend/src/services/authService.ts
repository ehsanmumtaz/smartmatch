import api from './api'
import type { User, AuthTokens } from '@/types'

interface RegisterData {
  first_name: string
  last_name:  string
  email:      string
  password:   string
  password2:  string
  role:       'job_seeker' | 'employer'
}

const authService = {

  async register(data: RegisterData) {
    const res = await api.post('/auth/register/', data)
    return res.data
  },

  async login(email: string, password: string) {
    const res = await api.post('/auth/login/', { email, password })
    const { user, tokens } = res.data

    localStorage.setItem('access_token',  tokens.access)
    localStorage.setItem('refresh_token', tokens.refresh)
    localStorage.setItem('user',          JSON.stringify(user))

    return { user: user as User, tokens: tokens as AuthTokens }
  },

  async logout(refreshToken: string) {
    try {
      await api.post('/auth/logout/', { refresh: refreshToken })
    } catch {
      // Ignore logout errors
    } finally {
      localStorage.removeItem('access_token')
      localStorage.removeItem('refresh_token')
      localStorage.removeItem('user')
    }
  },

  async verifyEmail(token: string) {
    const res = await api.post('/auth/verify-email/', { token })
    const { user, tokens } = res.data

    if (tokens) {
      localStorage.setItem('access_token',  tokens.access)
      localStorage.setItem('refresh_token', tokens.refresh)
      localStorage.setItem('user',          JSON.stringify(user))
    }

    return res.data
  },

  async resendVerification(email: string) {
    const res = await api.post('/auth/resend-verification/', { email })
    return res.data
  },

  async requestPasswordReset(email: string) {
    const res = await api.post('/auth/password-reset/', { email })
    return res.data
  },

  async confirmPasswordReset(token: string, new_password: string, new_password2: string) {
    const res = await api.post('/auth/password-reset-confirm/', {
      token,
      new_password,
      new_password2,
    })
    return res.data
  },

  async getMe() {
    const res = await api.get('/auth/me/')
    return res.data as User
  },

  async updateProfile(data: Partial<User>) {
    const res = await api.patch('/auth/profile/update/', data)
    const updated = res.data.user
    localStorage.setItem('user', JSON.stringify(updated))
    return updated as User
  },

  async changePassword(old_password: string, new_password: string, new_password2: string) {
    const res = await api.put('/auth/change-password/', {
      old_password,
      new_password,
      new_password2,
    })
    return res.data
  },

  getStoredUser(): User | null {
    const str = localStorage.getItem('user')
    if (!str) return null
    try { return JSON.parse(str) as User }
    catch { return null }
  },

  getAccessToken(): string | null {
    return localStorage.getItem('access_token')
  },

  getRefreshToken(): string | null {
    return localStorage.getItem('refresh_token')
  },

  isAuthenticated(): boolean {
    return !!localStorage.getItem('access_token')
  },
}

export default authService