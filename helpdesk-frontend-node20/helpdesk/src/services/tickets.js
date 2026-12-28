import axios from 'axios'
import { clearSession } from '../utils/session'

const configuredApiOrigin = import.meta.env.VITE_API_BASE_URL?.trim()
const api = axios.create({
  baseURL: import.meta.env.DEV ? '/api' : (configuredApiOrigin || ''),
  timeout: 180000,
  headers: { Accept: 'application/json' },
})

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('access_token')
  if (token) config.headers.Authorization = `Bearer ${token}`
  return config
})

api.interceptors.response.use(
  (response) => response,
  (error) => {
    const requestUrl = error.config?.url || ''
    if (error.response?.status === 401 && !requestUrl.startsWith('/auth/')) {
      clearSession()
      if (typeof window !== 'undefined' && window.location.pathname !== '/login') {
        window.location.assign('/login')
      }
    }
    return Promise.reject(error)
  },
)

const data = (response) => response.data

export const loginUser = (credentials) => api.post('/auth/login', credentials).then(data)
export const getCurrentUser = () => api.get('/auth/me').then(data)
export const listTickets = () => api.get('/tickets').then(data)
export const getTicket = (id) => api.get(`/tickets/${encodeURIComponent(id)}`).then(data)
export const createTicket = (body) => api.post('/tickets', body).then(data)
export const submitClarification = (id, response) =>
  api.post(`/tickets/${encodeURIComponent(id)}/clarification`, { response }).then(data)
export const decideTicket = (id, body) =>
  api.post(`/tickets/${encodeURIComponent(id)}/approval`, body).then(data)

export const listAdminEscalations = () => api.get('/admin/escalations').then(data)
export const listAgentEscalations = () => api.get('/agent/escalations').then(data)
export const listSupportAgents = () => api.get('/admin/support-agents').then(data)
export const createSupportAgent = (body) => api.post('/admin/support-agents', body).then(data)
export const assignEscalation = (ticketId, agentId) =>
  api.post(`/admin/escalations/${encodeURIComponent(ticketId)}/assign`, { agent_id: agentId }).then(data)
export const updateEscalation = (ticketId, body) =>
  api.patch(`/escalations/${encodeURIComponent(ticketId)}`, body).then(data)

export function errorMessage(error) {
  const detail = error.response?.data?.detail
  if (Array.isArray(detail)) {
    return detail.map((item) => item.msg || item.message || 'Invalid value').join('. ')
  }
  if (typeof detail === 'string' && detail.trim()) return detail
  if (error.code === 'ECONNABORTED') {
    return 'The request took too long. Refresh the ticket before trying the action again.'
  }
  if (error.response) return `The server returned error ${error.response.status}. Please try again or contact an administrator.`
  if (error.request) {
    return 'Cannot reach the Helpdesk API. Check that the FastAPI server is running and the API URL is configured correctly.'
  }
  return error.message || 'Something went wrong. Please try again.'
}
