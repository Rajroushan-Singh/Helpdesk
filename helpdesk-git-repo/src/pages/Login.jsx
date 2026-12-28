import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { errorMessage, getCurrentUser, loginUser } from '../services/tickets'
import { clearSession, roleHomePath, saveSession } from '../utils/session'

export default function Login() {
  const navigate = useNavigate()
  const [employeeId, setEmployeeId] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)

  useEffect(() => {
    let active = true
    if (!localStorage.getItem('access_token')) return () => { active = false }
    setLoading(true)
    getCurrentUser()
      .then((user) => {
        if (!active) return
        localStorage.setItem('user', JSON.stringify(user))
        navigate(roleHomePath(user.role), { replace: true })
      })
      .catch((requestError) => {
        if (!active) return
        if ([401, 403].includes(requestError.response?.status)) clearSession()
        else setError(errorMessage(requestError))
      })
      .finally(() => { if (active) setLoading(false) })
    return () => { active = false }
  }, [navigate])

  const handleSubmit = async (event) => {
    event.preventDefault()
    setError('')
    setLoading(true)
    try {
      const response = await loginUser({ employee_id: employeeId.trim(), password })
      saveSession(response)
      navigate(roleHomePath(response.user.role), { replace: true })
    } catch (requestError) {
      setError(errorMessage(requestError))
    } finally {
      setLoading(false)
    }
  }

  return (
    <main className="min-h-screen bg-slate-950 md:grid md:grid-cols-[minmax(0,1fr)_minmax(380px,0.8fr)]">
      <section className="hidden flex-col justify-between p-10 text-white md:flex lg:p-16">
        <div className="flex items-center gap-3">
          <span className="grid size-10 place-items-center rounded-xl bg-indigo-500 font-bold">N</span>
          <span className="font-semibold tracking-wide">NeuraDesk</span>
        </div>
        <div className="max-w-xl pb-12">
          <p className="text-sm font-semibold uppercase tracking-[0.2em] text-indigo-300">IT support workspace</p>
          <h1 className="mt-5 text-4xl font-semibold leading-tight lg:text-5xl">Support that follows the issue through.</h1>
          <p className="mt-5 max-w-lg text-base leading-7 text-slate-300">Submit a request, get guidance grounded in IT policy, and keep track of the people working on it.</p>
        </div>
        <p className="text-xs text-slate-500">Employee · Administrator · Support agent</p>
      </section>

      <section className="grid min-h-screen place-items-center bg-slate-50 px-5 py-10 sm:px-8">
        <form onSubmit={handleSubmit} className="w-full max-w-md space-y-6 rounded-2xl border border-slate-200 bg-white p-6 shadow-xl shadow-slate-950/5 sm:p-9">
          <div>
            <div className="mb-6 flex items-center gap-3 md:hidden">
              <span className="grid size-9 place-items-center rounded-xl bg-indigo-600 text-sm font-bold text-white">N</span>
              <span className="font-semibold text-slate-900">NeuraDesk</span>
            </div>
            <p className="text-sm font-semibold text-indigo-600">Sign in</p>
            <h2 className="mt-2 text-2xl font-semibold tracking-tight">Open your support workspace</h2>
            <p className="mt-2 text-sm leading-6 text-slate-500">Use the employee ID and password provided by your administrator.</p>
          </div>

          <div className="space-y-4">
            <div>
              <label htmlFor="employee-id" className="label">Employee ID</label>
              <input id="employee-id" name="employee_id" autoComplete="username" autoCapitalize="none" value={employeeId} onChange={(event) => setEmployeeId(event.target.value)} className="input" required maxLength={100} />
            </div>
            <div>
              <label htmlFor="password" className="label">Password</label>
              <input id="password" name="password" type="password" autoComplete="current-password" value={password} onChange={(event) => setPassword(event.target.value)} className="input" required />
            </div>
          </div>

          {error && <p role="alert" className="rounded-lg border border-rose-200 bg-rose-50 p-3 text-sm text-rose-800">{error}</p>}
          <button type="submit" disabled={loading || !employeeId.trim() || !password} className="btn btn-primary w-full justify-center py-3">
            {loading ? 'Signing in…' : 'Sign in securely'}
          </button>
          <p className="text-center text-xs leading-5 text-slate-500">Need an account? Contact your Helpdesk administrator.</p>
        </form>
      </section>
    </main>
  )
}
