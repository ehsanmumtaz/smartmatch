import api from './api'

const matchingService = {

  async getResults() {
    const res = await api.get('/matching/results/')
    return res.data
  },

  async getJobMatch(jobId: number) {
    const res = await api.get(`/matching/job/${jobId}/`)
    return res.data
  },

  async backfill() {
    const res = await api.post('/matching/backfill/')
    return res.data
  },

  async getWeightsDemo(jobId: number) {
    const res = await api.get(`/matching/weights-demo/${jobId}/`)
    return res.data
  },
}

export default matchingService