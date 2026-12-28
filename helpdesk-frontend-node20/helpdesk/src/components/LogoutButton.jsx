import { useNavigate } from 'react-router-dom'
import { clearSession } from '../utils/session'

export default function LogoutButton() {
  const navigate = useNavigate()
  const logout = () => {
    clearSession()
    navigate('/login', { replace: true })
  }

  return (
    <button type="button" onClick={logout} className="btn min-h-9 px-3 text-slate-200 hover:bg-white/10 hover:text-white" aria-label="Sign out of NeuraDesk">
      Sign out
    </button>
  )
}
