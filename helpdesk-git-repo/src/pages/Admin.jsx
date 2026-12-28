
import { useMemo, useState } from 'react'
import { Link } from 'react-router-dom'

import useApi from '../hooks/useApi'
import { listTickets } from '../services/tickets'

import {
  Badge,
  ErrorBox,
  Header,
  Loading,
} from '../components/ui'

export default function Admin() {
  const { data, error, loading, reload } = useApi(listTickets)

  const [statusFilter, setStatusFilter] = useState('ALL')
  const [priorityFilter, setPriorityFilter] = useState('ALL')
  const [search, setSearch] = useState('')

  const tickets = data || []

  const getPriority = (ticket) => {
    const priority = ticket.ticket_intelligence?.priority || {}

    if (typeof priority === 'string') {
      return priority
    }

    return (
      priority.priority ||
      priority.level ||
      ticket.priority ||
      'N/A'
    )
  }

  const filteredTickets = useMemo(() => {
    return tickets.filter((ticket) => {
      const matchesStatus =
        statusFilter === 'ALL' ||
        ticket.status === statusFilter

      const matchesPriority =
        priorityFilter === 'ALL' ||
        getPriority(ticket) === priorityFilter

      const searchText = search.toLowerCase()

      const matchesSearch =
        !searchText ||
        ticket.subject?.toLowerCase().includes(searchText) ||
        ticket.ticket_id?.toLowerCase().includes(searchText) ||
        ticket.employee_id?.toLowerCase().includes(searchText)

      return matchesStatus && matchesPriority && matchesSearch
    })
  }, [tickets, statusFilter, priorityFilter, search])

  const pendingCount = tickets.filter(
    (ticket) => ticket.status === 'APPROVAL_PENDING'
  ).length

  const completedCount = tickets.filter(
    (ticket) => ['COMPLETED', 'APPROVED'].includes(ticket.status)
  ).length

  const rejectedCount = tickets.filter(
    (ticket) => ticket.status === 'REJECTED'
  ).length

  const escalatedCount = tickets.filter(
    (ticket) => ticket.status === 'ESCALATED'
  ).length

  return (
    <div className="space-y-6">

      <div className="flex flex-wrap items-center justify-between gap-3">
        <Header title="Administrator dashboard" />

        <Link to="/admin/escalations" className="btn btn-primary">
          Manage Escalations
        </Link>
      </div>

      <section className="grid gap-4 sm:grid-cols-2 lg:grid-cols-5">

        <div className="card">
          <p className="text-sm text-slate-500">Total Tickets</p>
          <p className="mt-2 text-3xl font-bold">{tickets.length}</p>
        </div>

        <div className="card">
          <p className="text-sm text-slate-500">Pending Approval</p>
          <p className="mt-2 text-3xl font-bold text-orange-600">
            {pendingCount}
          </p>
        </div>

        <div className="card">
          <p className="text-sm text-slate-500">Escalated</p>
          <p className="mt-2 text-3xl font-bold text-red-600">
            {escalatedCount}
          </p>
        </div>

        <div className="card">
          <p className="text-sm text-slate-500">Completed / Approved</p>
          <p className="mt-2 text-3xl font-bold text-green-600">
            {completedCount}
          </p>
        </div>

        <div className="card">
          <p className="text-sm text-slate-500">Rejected</p>
          <p className="mt-2 text-3xl font-bold text-red-600">
            {rejectedCount}
          </p>
        </div>

      </section>

      <section className="card space-y-4">

        <div className="flex flex-wrap items-center justify-between gap-3">
          <div>
            <h2 className="font-semibold">All Employee Tickets</h2>
            <p className="text-sm text-slate-500">
              Review and manage submitted IT support requests.
            </p>
          </div>

          <button
            className="btn btn-plain"
            onClick={reload}
            disabled={loading}
          >
            Refresh
          </button>
        </div>

        <div className="grid gap-3 md:grid-cols-3">

          <div>
            <label htmlFor="ticket-search" className="sr-only">Search by ticket ID, subject, or employee</label>
            <input
              id="ticket-search"
              type="search"
              className="input w-full"
              placeholder="Search ticket, subject or employee..."
              value={search}
              onChange={(e) => setSearch(e.target.value)}
            />
          </div>

          <div>
            <label htmlFor="ticket-status-filter" className="sr-only">Filter tickets by status</label>
            <select
              id="ticket-status-filter"
              className="input w-full"
              value={statusFilter}
              onChange={(e) => setStatusFilter(e.target.value)}
            >
              <option value="ALL">All statuses</option>
              <option value="PROCESSING">Processing</option>
              <option value="APPROVAL_PENDING">Approval pending</option>
              <option value="CLARIFICATION_PENDING">Clarification pending</option>
              <option value="ESCALATED">Escalated</option>
              <option value="APPROVED">Approved</option>
              <option value="REJECTED">Rejected</option>
              <option value="COMPLETED">Completed</option>
              <option value="FAILED">Failed</option>
            </select>
          </div>

          <div>
            <label htmlFor="ticket-priority-filter" className="sr-only">Filter tickets by priority</label>
            <select
              id="ticket-priority-filter"
              className="input w-full"
              value={priorityFilter}
              onChange={(e) => setPriorityFilter(e.target.value)}
            >
              <option value="ALL">All priorities</option>
              <option value="P1">P1 - Critical</option>
              <option value="P2">P2 - High</option>
              <option value="P3">P3 - Medium</option>
              <option value="P4">P4 - Low</option>
            </select>
          </div>

        </div>

        {error && (
          <ErrorBox message={error} onRetry={reload} />
        )}

        {loading && (
          <Loading text="Loading employee tickets..." />
        )}

        {data && (
          <>
            <p className="text-sm text-slate-500">
              Showing {filteredTickets.length} of {tickets.length} tickets
            </p>

            {filteredTickets.length === 0 ? (
              <div className="py-10 text-center text-sm text-slate-500">
                No tickets match your filters.
              </div>
            ) : (
              <div className="overflow-x-auto">
                <table className="w-full text-left text-sm">

                  <thead>
                    <tr className="border-b text-slate-500">
                      <th className="px-3 py-3">Ticket ID</th>
                      <th className="px-3 py-3">Employee</th>
                      <th className="px-3 py-3">Subject</th>
                      <th className="px-3 py-3">Priority</th>
                      <th className="px-3 py-3">Status</th>
                      <th className="px-3 py-3">Created</th>
                      <th className="px-3 py-3">Action</th>
                    </tr>
                  </thead>

                  <tbody>
                    {filteredTickets.map((ticket) => (
                      <tr
                        key={ticket.ticket_id}
                        className="border-b border-slate-100 hover:bg-slate-50"
                      >
                        <td className="px-3 py-4 font-mono text-xs">
                          {ticket.ticket_id?.slice(0, 8)}
                        </td>

                        <td className="px-3 py-4">
                          {ticket.employee_id || 'N/A'}
                        </td>

                        <td className="px-3 py-4 font-medium">
                          {ticket.subject}
                        </td>

                        <td className="px-3 py-4">
                          {getPriority(ticket)}
                        </td>

                        <td className="px-3 py-4">
                          <Badge status={ticket.status} />
                        </td>

                        <td className="px-3 py-4 text-slate-500">
                          {ticket.created_at
                            ? new Date(ticket.created_at).toLocaleDateString()
                            : 'N/A'}
                        </td>

                        <td className="px-3 py-4">
                          <Link
                            to={`/admin/tickets/${ticket.ticket_id}`}
                            className="font-medium text-indigo-600 hover:underline"
                          >
                            View
                          </Link>
                        </td>
                      </tr>
                    ))}
                  </tbody>

                </table>
              </div>
            )}
          </>
        )}

      </section>
    </div>
  )
}
