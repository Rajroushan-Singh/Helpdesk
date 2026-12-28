import { createRoot } from 'react-dom/client'

import {
  BrowserRouter,
  Navigate,
  Route,
  Routes,
} from 'react-router-dom'

import Login from './pages/Login'
import Employee from './pages/Employee'
import Admin from './pages/Admin'
import AdminEscalations from './pages/AdminEscalations'
import SupportAgent from './pages/SupportAgent'
import TicketPage from './pages/TicketPage'

import ProtectedRoute from './components/ProtectedRoute'
import Layout from './components/Layout'

import './index.css'


const guard = (role, children) => (

  <ProtectedRoute role={role}>
    <Layout />
  </ProtectedRoute>

)


createRoot(document.getElementById('root')).render(

  <BrowserRouter>

    <Routes>

      <Route
        path="/login"
        element={<Login />}
      />

      {/* Employee routes */}

      <Route
        path="/employee"
        element={guard('employee')}
      >
        <Route index element={<Employee />} />

        <Route
          path="tickets/:ticketId"
          element={<TicketPage />}
        />
      </Route>

      {/* Admin routes */}

      <Route
        path="/admin"
        element={guard('admin')}
      >
        <Route index element={<Admin />} />

        <Route
          path="tickets/:ticketId"
          element={<TicketPage admin />}
        />

        <Route
          path="escalations"
          element={<AdminEscalations />}
        />
      </Route>

      {/* Support agent routes */}

      <Route
        path="/support-agent"
        element={guard('support_agent')}
      >
        <Route
          index
          element={<SupportAgent />}
        />
      </Route>

      <Route
        path="*"
        element={<Navigate to="/login" replace />}
      />

    </Routes>

  </BrowserRouter>

)