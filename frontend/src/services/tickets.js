
import axios from 'axios'

const api = axios.create({
  baseURL: import.meta.env.DEV
    ? '/api'
    : import.meta.env.VITE_API_BASE_URL
})

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('access_token')

  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }

  return config
})

// An expired or invalid token sends the user back to the login page.
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (
      error.response?.status === 401 &&
      !error.config?.url?.startsWith('/auth/')
    ) {
      localStorage.removeItem('access_token')
      localStorage.removeItem('user')
      window.location.assign('/login')
    }

    return Promise.reject(error)
  }
)

const data = (response) => response.data

export const loginUser = (credentials) =>
  api.post('/auth/login', credentials).then(data)

export const getCurrentUser = () =>
  api.get('/auth/me').then(data)

export const listTickets = () =>
  api.get('/tickets').then(data)

export const getTicket = (id) =>
  api.get(`/tickets/${encodeURIComponent(id)}`).then(data)

export const createTicket = (body) =>
  api.post('/tickets', body).then(data)

export const submitClarification = (id, response) =>
  api.post(
    `/tickets/${encodeURIComponent(id)}/clarification`,
    { response }
  ).then(data)

export const decideTicket = (id, body) =>
  api.post(
    `/tickets/${encodeURIComponent(id)}/approval`,
    body
  ).then(data)

export function errorMessage(error) {
  const detail = error.response?.data?.detail

  if (Array.isArray(detail)) {
    return detail.map((d) => d.msg).join('. ')
  }

  return detail || error.message || 'Something went wrong. Please try again.'
}
// -----------------------------------------
// HUMAN ESCALATION MANAGEMENT
// -----------------------------------------

export const listAdminEscalations = () =>
  api.get('/admin/escalations').then(data)

export const listAgentEscalations = () =>
  api.get('/agent/escalations').then(data)

export const listSupportAgents = () =>
  api.get('/admin/support-agents').then(data)

export const createSupportAgent = (body) =>
  api.post('/admin/support-agents', body).then(data)

export const assignEscalation = (ticketId, agentId) =>
  api.post(
    `/admin/escalations/${encodeURIComponent(ticketId)}/assign`,
    { agent_id: agentId }
  ).then(data)

export const updateEscalation = (ticketId, body) =>
  api.patch(
    `/escalations/${encodeURIComponent(ticketId)}`,
    body
  ).then(data)