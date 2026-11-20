import axios from 'axios'

// ── Use environment variable — falls back to localhost for dev ──
const API_BASE = import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000/api'

const api = axios.create({
  baseURL: API_BASE,
  headers: { 'Content-Type': 'application/json' },
})

// ── Request interceptor: attach JWT token ──────────────────────
api.interceptors.request.use(
  config => {
    const token = localStorage.getItem('access_token')
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  error => Promise.reject(error),
)

// ── Response interceptor: auto-refresh on 401 ─────────────────
api.interceptors.response.use(
  response => response,
  async error => {
    const original = error.config

    // Do NOT intercept 401s from auth endpoints themselves
    // A 401 from login = wrong password — show error to user
    const skipUrls = ['/auth/login/', '/auth/verify-email/', '/auth/password-reset']
    const isSkipped = skipUrls.some(url => original?.url?.includes(url))

    if (isSkipped) {
      return Promise.reject(error)
    }

    if (error.response?.status === 401 && !original._retry) {
      original._retry = true
      try {
        const refresh = localStorage.getItem('refresh_token')
        if (!refresh) throw new Error('No refresh token')

        const { data } = await axios.post(`${API_BASE}/auth/token/refresh/`, {
          refresh,
        })

        localStorage.setItem('access_token', data.access)
        original.headers.Authorization = `Bearer ${data.access}`
        return api(original)
      } catch {
        // Refresh failed — clear tokens and redirect to login
        localStorage.removeItem('access_token')
        localStorage.removeItem('refresh_token')
        localStorage.removeItem('user')
        window.location.href = '/login'
      }
    }

    return Promise.reject(error)
  },
)

export default api