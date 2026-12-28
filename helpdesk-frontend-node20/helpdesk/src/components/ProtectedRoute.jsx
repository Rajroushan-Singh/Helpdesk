import { useCallback, useEffect, useState } from 'react'
import { Navigate } from 'react-router-dom'
import { errorMessage, getCurrentUser } from '../services/tickets'
import { clearSession, roleHomePath } from '../utils/session'
import { ErrorBox, Loading } from './ui'

const supportedRoles = new Set(['employee', 'admin', 'support_agent'])

export default function ProtectedRoute({ children, role }) {
  const [state, setState] = useState({ status: 'checking', user: null, error: '' })

  const validateSession = useCallback(async () => {
    setState((previous) => ({ ...previous, status: 'checking', error: '' }))
    const token = localStorage.getItem('access_token')
    if (!token) {
      clearSession()
      setState({ status: 'unauthenticated', user: null, error: '' })
      return
    }

    try {
      const user = await getCurrentUser()
      localStorage.setItem('user', JSON.stringify(user))
      setState({ status: 'authenticated', user, error: '' })
    } catch (error) {
      if ([401, 403].includes(error.response?.status)) {
        clearSession()
        setState({ status: 'unauthenticated', user: null, error: '' })
      } else {
        setState({ status: 'error', user: null, error: errorMessage(error) })
      }
    }
  }, [])

  useEffect(() => {
    let active = true
    const run = async () => {
      if (!localStorage.getItem('access_token')) {
        clearSession()
        if (active) setState({ status: 'unauthenticated', user: null, error: '' })
        return
      }
      try {
        const user = await getCurrentUser()
        if (!active) return
        localStorage.setItem('user', JSON.stringify(user))
        setState({ status: 'authenticated', user, error: '' })
      } catch (error) {
        if (!active) return
        if ([401, 403].includes(error.response?.status)) {
          clearSession()
          setState({ status: 'unauthenticated', user: null, error: '' })
        } else {
          setState({ status: 'error', user: null, error: errorMessage(error) })
        }
      }
    }
    run()
    return () => { active = false }
  }, [])

  if (state.status === 'checking') {
    return <div className="grid min-h-screen place-items-center p-6"><Loading text="Checking your session…" /></div>
  }
  if (state.status === 'unauthenticated') return <Navigate to="/login" replace />
  if (state.status === 'error') {
    return (
      <main className="mx-auto max-w-lg space-y-4 px-6 py-20">
        <h1 className="text-xl font-semibold">Could not verify your session</h1>
        <ErrorBox message={state.error} onRetry={validateSession} />
        <button type="button" className="btn btn-plain" onClick={() => { clearSession(); window.location.assign('/login') }}>Sign out</button>
      </main>
    )
  }
  if (!supportedRoles.has(state.user?.role)) return <Navigate to="/login" replace />
  if (role && state.user.role !== role) return <Navigate to={roleHomePath(state.user.role)} replace />

  return children
}
