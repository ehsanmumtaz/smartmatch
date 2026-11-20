import api from './api'
import type { Job, JobFormData, Application } from '@/types'

const jobService = {

  async getJobs(params?: {
    search?: string
    job_type?: string
    experience_level?: string
    location?: string
    page?: number
  }) {
    const res = await api.get('/jobs/', { params })
    return res.data
  },

  async getJobById(id: number) {
    const res = await api.get(`/jobs/${id}/`)
    return res.data as Job
  },

  async postJob(data: JobFormData) {
    const res = await api.post('/jobs/', data)
    return res.data as Job
  },

  async updateJob(id: number, data: Partial<JobFormData>) {
    const res = await api.patch(`/jobs/${id}/`, data)
    return res.data as Job
  },

  async deleteJob(id: number) {
    const res = await api.delete(`/jobs/${id}/`)
    return res.data
  },

  async toggleJobStatus(id: number) {
    const res = await api.patch(`/jobs/${id}/toggle-status/`)
    return res.data
  },

  async getMyJobs() {
    const res = await api.get('/jobs/my-jobs/')
    return res.data as Job[]
  },

  async getEmployerStats() {
    const res = await api.get('/jobs/stats/')
    return res.data
  },

  async applyToJob(jobId: number) {
    const res = await api.post(`/jobs/${jobId}/apply/`)
    return res.data as Application
  },

  async saveJob(jobId: number) {
    const res = await api.post(`/jobs/${jobId}/save/`)
    return res.data
  },

  async getMyApplications(statusFilter?: string) {
    const res = await api.get('/jobs/applications/my/', {
      params: statusFilter ? { status: statusFilter } : {},
    })
    return res.data
  },

  async withdrawApplication(appId: number) {
    const res = await api.delete(`/jobs/applications/${appId}/withdraw/`)
    return res.data
  },

  async getCandidates(jobId: number, statusFilter?: string) {
    const res = await api.get(`/jobs/${jobId}/candidates/`, {
      params: statusFilter ? { status: statusFilter } : {},
    })
    return res.data
  },

  async updateApplicationStatus(appId: number, status: string) {
    const res = await api.patch(`/jobs/applications/${appId}/status/`, { status })
    return res.data
  },
}

export default jobService