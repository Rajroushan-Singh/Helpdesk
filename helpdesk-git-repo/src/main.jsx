import { createRoot } from 'react-dom/client'
import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom'

import Admin from './pages/Admin'
import AdminEscalations from './pages/AdminEscalations'
import Employee from './pages/Employee'
import Login from './pages/Login'
import SupportAgent from './pages/SupportAgent'
import TicketPage from './pages/TicketPage'
import Layout from './components/Layout'
import ProtectedRoute from './components/ProtectedRoute'
import './index.css'

function ProtectedLayout({ role }) {
  return (
    <ProtectedRoute role={role}>
      <Layout />
    </ProtectedRoute>
  )
}

function NotFound() {
  return (
    <main className="mx-auto max-w-xl px-6 py-20 text-center">
      <p className="text-sm font-semibold uppercase tracking-wider text-indigo-600">404</p>
      <h1 className="mt-2 text-2xl font-semibold">Page not found</h1>
      <p className="mt-2 text-sm text-slate-600">The page may have moved or the link may be incorrect.</p>
      <a href="/login" className="btn btn-primary mt-6 inline-flex">Go to sign in</a>
    </main>
  )
}

createRoot(document.getElementById('root')).render(
  <BrowserRouter>
    <Routes>
      <Route path="/" element={<Navigate to="/login" replace />} />
      <Route path="/login" element={<Login />} />

      <Route path="/employee" element={<ProtectedLayout role="employee" />}>
        <Route index element={<Employee />} />
        <Route path="tickets/:ticketId" element={<TicketPage />} />
      </Route>

      <Route path="/admin" element={<ProtectedLayout role="admin" />}>
        <Route index element={<Admin />} />
        <Route path="tickets/:ticketId" element={<TicketPage admin />} />
        <Route path="escalations" element={<AdminEscalations />} />
      </Route>

      <Route path="/support-agent" element={<ProtectedLayout role="support_agent" />}>
        <Route index element={<SupportAgent />} />
      </Route>

      <Route path="*" element={<NotFound />} />
    </Routes>
  </BrowserRouter>,
)
