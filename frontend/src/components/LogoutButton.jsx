
import { useNavigate } from 'react-router-dom'

export default function LogoutButton() {
  const navigate = useNavigate()

  const logout = () => {
    localStorage.removeItem('access_token')
    localStorage.removeItem('user')

    navigate('/login', { replace: true })
  }

  return (
    <button
      onClick={logout}
      className="rounded-lg px-4 py-2 text-sm font-medium text-red-600 hover:bg-red-50"
    >
      Logout
    </button>
  )
}
