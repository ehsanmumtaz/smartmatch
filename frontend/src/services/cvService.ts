import api from './api'

export interface EducationEntry {
  degree:      string
  institution: string
  city:        string
  year_start:  string
  year_end:    string
  cgpa:        string
}

export interface ExperienceEntry {
  title:      string
  company:    string
  city:       string
  start_date: string
  end_date:   string
  is_current: boolean
  bullets:    string[]
}

export interface ProjectEntry {
  name:        string
  tech_stack:  string
  description: string
  github_url:  string
}

export interface CertificationEntry {
  name:     string
  platform: string
  year:     string
}

export interface CVProfileData {
  full_name:      string
  email:          string
  phone:          string
  location:       string
  linkedin_url:   string
  github_url:     string
  summary:        string
  education:      EducationEntry[]
  experience:     ExperienceEntry[]
  skills:         string[]
  projects:       ProjectEntry[]
  certifications: CertificationEntry[]
}

const cvService = {

  async getProfile() {
    const res = await api.get('/cv/profile/')
    return res.data
  },

  async saveProfile(data: Partial<CVProfileData>) {
    const res = await api.put('/cv/profile/', data)
    return res.data
  },

  async getTemplates() {
    const res = await api.get('/cv/templates/')
    return res.data
  },

  async generateCV(profileData: CVProfileData, template: string) {
    const res = await api.post('/cv/generate/', {
      template,
      profile_data: profileData,
    })
    return res.data
  },

  async getHistory() {
    const res = await api.get('/cv/history/')
    return res.data
  },

}

export default cvService