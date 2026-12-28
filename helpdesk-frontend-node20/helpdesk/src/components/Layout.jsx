import { Link, NavLink, Outlet, useLocation } from 'react-router-dom'
import LogoutButton from './LogoutButton'
import { readStoredUser, roleHomePath } from '../utils/session'

const navClass = ({ isActive }) =>
  `flex shrink-0 items-center rounded-lg px-3 py-2.5 text-sm font-medium transition-colors focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-indigo-300 ${isActive ? 'bg-indigo-600 text-white' : 'text-slate-300 hover:bg-slate-800 hover:text-white'}`

function linksForRole(role) {
  if (role === 'admin') return [
    { to: '/admin', label: 'All tickets', end: true },
    { to: '/admin/escalations', label: 'Escalations' },
  ]
  if (role === 'support_agent') return [{ to: '/support-agent', label: 'My assigned tickets', end: true }]
  return [{ to: '/employee', label: 'My tickets', end: true }]
}

export default function Layout() {
  const user = readStoredUser() || {}
  const location = useLocation()
  const dashboard = roleHomePath(user.role)

  return (
    <div className="min-h-screen bg-slate-50 md:flex">
      <aside className="bg-slate-950 text-white md:sticky md:top-0 md:flex md:h-screen md:w-64 md:shrink-0 md:flex-col">
        <div className="flex items-center justify-between gap-3 border-b border-white/10 px-5 py-4 md:block md:px-5 md:py-6">
          <Link to={dashboard} className="flex items-center gap-3 rounded-md focus-visible:outline-2 focus-visible:outline-indigo-300">
            <span aria-hidden="true" className="grid size-9 place-items-center rounded-xl bg-indigo-500 text-sm font-bold">N</span>
            <span>
              <span className="block text-sm font-semibold tracking-wide">NeuraDesk</span>
              <span className="block text-xs text-slate-400">IT support workspace</span>
            </span>
          </Link>
          <div className="md:hidden"><LogoutButton /></div>
        </div>

        <div className="px-4 py-4 md:px-3">
          <p className="px-3 pb-2 text-[11px] font-semibold uppercase tracking-[0.16em] text-slate-500">Workspace</p>
          <nav aria-label="Main navigation" className="flex gap-2 overflow-x-auto md:flex-col">
            {linksForRole(user.role).map((item) => (
              <NavLink key={item.to} to={item.to} end={item.end} className={navClass}>{item.label}</NavLink>
            ))}
          </nav>
        </div>

        <div className="mt-auto hidden border-t border-white/10 p-4 md:block">
          <p className="truncate text-sm font-medium">{user.full_name || 'Signed-in user'}</p>
          <p className="mt-1 truncate text-xs capitalize text-slate-400">{user.employee_id || ''}{user.role ? ` · ${user.role.replace('_', ' ')}` : ''}</p>
          <div className="mt-4"><LogoutButton /></div>
        </div>

        <div className="sr-only" aria-live="polite">Current page: {location.pathname}</div>
      </aside>

      <main className="mx-auto w-full max-w-7xl min-w-0 space-y-6 px-4 py-5 sm:px-6 md:px-8 md:py-8">
        <div className="flex justify-end md:hidden"><span className="truncate text-xs text-slate-500">{user.full_name || user.employee_id}</span></div>
        <Outlet />
      </main>
    </div>
  )
}
