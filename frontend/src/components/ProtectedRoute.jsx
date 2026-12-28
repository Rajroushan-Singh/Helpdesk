
import { useEffect, useState } from 'react'
import { Navigate } from 'react-router-dom'
import { getCurrentUser } from '../services/tickets'

export default function ProtectedRoute({ children, role }) {
  const [status, setStatus] = useState('checking')
  const [user, setUser] = useState(null)

  useEffect(() => {
    let active = true

    const validateSession = async () => {
      const token = localStorage.getItem('access_token')

      if (!token) {
        if (active) setStatus('unauthenticated')
        return
      }

      try {
        const profile = await getCurrentUser()

        if (!active) return

        localStorage.setItem('user', JSON.stringify(profile))
        setUser(profile)
        setStatus('authenticated')
      } catch (error) {
        if (!active) return

        if ([401, 403].includes(error.response?.status)) {
          localStorage.removeItem('access_token')
          localStorage.removeItem('user')
          setStatus('unauthenticated')
        } else {
          setStatus('error')
        }
      }
    }

    validateSession()

    return () => {
      active = false
    }
  }, [])

  if (status === 'checking') {
    return (
      <div className="min-h-screen flex items-center justify-center">
        Checking your session...
      </div>
    )
  }

  if (status === 'unauthenticated') {
    return <Navigate to="/login" replace />
  }

  if (role && user?.role !== role) {
    return (
      <Navigate
        to={user?.role === 'admin' ? '/admin' : '/employee'}
        replace
      />
    )
  }

  if (status === 'error') {
    return <p className="p-8 text-center">Could not reach the server. Refresh to try again.</p>
  }

  return children
}