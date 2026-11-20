import api from './api'

const dashboardService = {

  async getSeekerDashboard() {
    const res = await api.get('/dashboard/seeker/')
    return res.data
  },

  async getSeekerStats() {
    const res = await api.get('/dashboard/seeker/stats/')
    return res.data
  },

  async getEmployerDashboard() {
    const res = await api.get('/dashboard/employer/')
    return res.data
  },

  async getEmployerStats() {
    const res = await api.get('/dashboard/employer/stats/')
    return res.data
  },

  async getApplications(statusFilter?: string, sort?: string) {
    const res = await api.get('/dashboard/applications/', {
      params: {
        ...(statusFilter ? { status: statusFilter } : {}),
        ...(sort ? { sort } : {}),
      },
    })
    return res.data
  },

  async getNotifications(unreadOnly = false) {
    const res = await api.get('/dashboard/notifications/', {
      params: unreadOnly ? { unread_only: 'true' } : {},
    })
    return res.data
  },

  async markNotificationRead(id: number) {
    const res = await api.patch(`/dashboard/notifications/${id}/read/`)
    return res.data
  },

  async markAllNotificationsRead() {
    const res = await api.post('/dashboard/notifications/read-all/')
    return res.data
  },

  async deleteNotification(id: number) {
    const res = await api.delete(`/dashboard/notifications/${id}/`)
    return res.data
  },
}

export default dashboardService