const ROLE_HOME = {
  employee: '/employee',
  admin: '/admin',
  support_agent: '/support-agent',
}

export function roleHomePath(role) {
  return ROLE_HOME[role] || '/login'
}

export function readStoredUser() {
  try {
    return JSON.parse(localStorage.getItem('user') || 'null')
  } catch {
    return null
  }
}

export function saveSession({ access_token: token, user }) {
  if (!token || !user) throw new Error('The login response was incomplete.')
  localStorage.setItem('access_token', token)
  localStorage.setItem('user', JSON.stringify(user))
}

export function clearSession() {
  localStorage.removeItem('access_token')
  localStorage.removeItem('user')
}
