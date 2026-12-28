import { NavLink, Outlet } from 'react-router-dom'
import LogoutButton from './LogoutButton'

const link = ({ isActive }) =>
  `rounded-lg px-3 py-2 text-sm font-medium ${isActive ? 'bg-indigo-600 text-white' : 'text-slate-300 hover:bg-slate-800'}`

export default function Layout() {
  const user = JSON.parse(localStorage.getItem('user') || '{}')

  return (
    <div className="min-h-screen md:flex">
      <aside className="bg-slate-900 p-4 md:sticky md:top-0 md:h-screen md:w-60 md:shrink-0">
        <p className="mb-4 px-3 text-lg font-semibold text-white">IT HelpDesk</p>
        <nav className="flex gap-2 md:flex-col">
          <NavLink to={user.role === 'admin' ? '/admin' : '/employee'} end className={link}>Dashboard</NavLink>
          <LogoutButton />
        </nav>
        <p className="mt-4 px-3 text-sm text-slate-400">{user.full_name}</p>
      </aside>
      <main className="mx-auto w-full max-w-5xl min-w-0 space-y-6 p-4 md:p-8"><Outlet /></main>
    </div>
  )
}