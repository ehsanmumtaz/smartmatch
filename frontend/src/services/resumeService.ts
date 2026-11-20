import api from './api'

const resumeService = {

  async uploadResume(file: File, onProgress?: (pct: number) => void) {
    const formData = new FormData()
    formData.append('resume', file)

    const res = await api.post('/resume/upload/', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
      onUploadProgress: (e) => {
        if (onProgress && e.total) {
          onProgress(Math.round((e.loaded * 100) / e.total))
        }
      },
    })
    return res.data
  },

  async getProfile() {
    const res = await api.get('/resume/profile/')
    return res.data
  },

  async getSkills() {
    const res = await api.get('/resume/skills/')
    return res.data
  },

  async getStatus() {
    const res = await api.get('/resume/status/')
    return res.data
  },

  async deleteResume() {
    const res = await api.delete('/resume/delete/')
    return res.data
  },
}

export default resumeService