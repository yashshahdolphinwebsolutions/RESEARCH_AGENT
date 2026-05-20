import axios from 'axios'
import { useAuthStore } from '@/store/authStore'

const api = axios.create({ baseURL: '/api' })

// Attach JWT to every request
api.interceptors.request.use((config) => {
  const token = useAuthStore.getState().token
  if (token) config.headers.Authorization = `Bearer ${token}`
  return config
})

// Handle 401 globally
api.interceptors.response.use(
  (res) => res,
  (err) => {
    if (err.response?.status === 401) {
      // Don't reload the page if the 401 was from the login endpoint itself or if already on login page
      const isLoginRequest = err.config?.url?.includes('/auth/login')
      const isOnLoginPage = window.location.pathname === '/login' || window.location.pathname === '/signup'
      
      if (!isLoginRequest && !isOnLoginPage) {
        useAuthStore.getState().logout()
        window.location.href = '/login'
      }
    }
    return Promise.reject(err)
  }
)

// ── Auth ──────────────────────────────────────────────────────────
export const authApi = {
  register: (data) => api.post('/auth/register', data),
  login:    (data) => api.post('/auth/login', data),
  me:       ()     => api.get('/auth/me'),
}

// ── Upload ────────────────────────────────────────────────────────
export const uploadApi = {
  uploadFile: (file) => {
    const fd = new FormData()
    fd.append('file', file)
    return api.post('/upload/', fd, { headers: { 'Content-Type': 'multipart/form-data' } })
  },
  uploadText:     (text)      => api.post('/upload/', { text }),
  getSessionText: (sessionId) => api.get(`/upload/${sessionId}`),
  download:       (sessionId) => api.get(`/upload/${sessionId}/download`, { responseType: 'blob' }),
}

// ── Analysis ──────────────────────────────────────────────────────
export const analyzeApi = {
  analyze:         (sessionId) => api.post('/analyze/', { session_id: sessionId }),
  getAnalysis:     (sessionId) => api.get(`/analyze/${sessionId}`),
  confidenceCheck: (sessionId) => api.post('/analyze/confidence/check', { session_id: sessionId }),
}

// ── Questions ─────────────────────────────────────────────────────
export const questionApi = {
  generate:     (sessionId)              => api.post('/questions/generate', { session_id: sessionId }),
  getQuestions: (sessionId)              => api.get(`/questions/${sessionId}`),
  updateAnswer: (questionId, answer)     => api.put(`/questions/${questionId}/answer`, { answer }),
}

// ── Approvals ─────────────────────────────────────────────────────
export const approvalApi = {
  create:      (data)               => api.post('/approval/', data),
  listPending: ()                   => api.get('/approval/pending'),
  listHistory: ()                   => api.get('/approval/history'),
  getDetail:   (approvalId)         => api.get(`/approval/${approvalId}`),
  approve:     (approvalId, data)   => api.post(`/approval/${approvalId}/approve`, data),
  reject:      (approvalId, data)   => api.post(`/approval/${approvalId}/reject`, data),
}

// ── Export ────────────────────────────────────────────────────────
export const exportApi = {
  downloadPdf:  (sessionId) => api.get(`/export/pdf/${sessionId}`,  { responseType: 'blob' }),
  downloadDocx: (sessionId) => api.get(`/export/docx/${sessionId}`, { responseType: 'blob' }),
}

export default api
