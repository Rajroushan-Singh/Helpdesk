import { useEffect, useState } from 'react'

import {
  listAdminEscalations,
  listSupportAgents,
  assignEscalation,
  errorMessage,
} from '../services/tickets'

import { Header, Badge, Loading, ErrorBox } from '../components/ui'


export default function AdminEscalations() {

  const [tickets, setTickets] = useState([])
  const [agents, setAgents] = useState([])
  const [assignments, setAssignments] = useState({})

  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [message, setMessage] = useState('')

  async function loadData() {

    setLoading(true)
    setError('')

    try {

      const [escalations, supportAgents] = await Promise.all([
        listAdminEscalations(),
        listSupportAgents(),
      ])

      setTickets(escalations)
      setAgents(supportAgents)

    } catch (err) {

      setError(errorMessage(err))

    } finally {

      setLoading(false)
    }
  }

  useEffect(() => {
    loadData()
  }, [])

  async function handleAssign(ticketId) {

    const agentId = assignments[ticketId]

    if (!agentId) {
      setError('Please select a support agent.')
      return
    }

    try {

      setError('')
      setMessage('')

      await assignEscalation(ticketId, Number(agentId))

      setMessage('Escalation assigned successfully.')

      await loadData()

    } catch (err) {

      setError(errorMessage(err))
    }
  }

  return (
    <div className="space-y-6">

      <Header title="Human Escalation Queue" />

      <section className="card">

        <div className="flex justify-between items-center mb-4">

          <div>
            <h2 className="font-semibold">
              Escalated Tickets
            </h2>

            <p className="text-sm text-slate-500">
              Assign unresolved AI-escalated tickets to support agents.
            </p>
          </div>

          <button
            className="btn btn-plain"
            onClick={loadData}
            disabled={loading}
          >
            Refresh
          </button>

        </div>

        {message && (
          <p className="text-sm text-green-600 mb-3">
            {message}
          </p>
        )}

        {error && <ErrorBox message={error} onRetry={loadData} />}

        {loading && <Loading text="Loading escalations..." />}

        {!loading && tickets.length === 0 && (
          <p className="text-sm text-slate-500 py-8 text-center">
            No escalated tickets found.
          </p>
        )}

        {!loading && tickets.length > 0 && (

          <div className="overflow-x-auto">

            <table className="w-full text-sm text-left">

              <thead>
                <tr className="border-b text-slate-500">
                  <th className="p-3">Ticket</th>
                  <th className="p-3">Subject</th>
                  <th className="p-3">Priority</th>
                  <th className="p-3">Agent</th>
                  <th className="p-3">Status</th>
                  <th className="p-3">Assign</th>
                </tr>
              </thead>

              <tbody>

                {tickets.map((ticket) => (

                  <tr
                    key={ticket.ticket_id}
                    className="border-b"
                  >

                    <td className="p-3 font-mono text-xs">
                      {ticket.ticket_id}
                    </td>

                    <td className="p-3 font-medium">
                      {ticket.subject}
                    </td>

                    <td className="p-3">
                      {typeof ticket.priority === 'object'
                        ? ticket.priority?.priority ||
                          ticket.priority?.level ||
                          'N/A'
                        : ticket.priority || 'N/A'}
                    </td>

                    <td className="p-3">
                      {ticket.assigned_agent?.full_name || 'Unassigned'}
                    </td>

                    <td className="p-3">
                      <Badge status={ticket.escalation_status} />
                    </td>

                    <td className="p-3">

                      {ticket.escalation_status !== 'RESOLVED' && (

                        <div className="flex gap-2">

                          <select
                            className="input"
                            value={assignments[ticket.ticket_id] || ''}
                            onChange={(e) =>
                              setAssignments((prev) => ({
                                ...prev,
                                [ticket.ticket_id]: e.target.value,
                              }))
                            }
                          >

                            <option value="">
                              Select agent
                            </option>

                            {agents.map((agent) => (

                              <option
                                key={agent.id}
                                value={agent.id}
                              >
                                {agent.full_name}
                              </option>

                            ))}

                          </select>

                          <button
                            className="btn btn-primary"
                            onClick={() => handleAssign(ticket.ticket_id)}
                          >
                            Assign
                          </button>

                        </div>

                      )}

                    </td>

                  </tr>

                ))}

              </tbody>

            </table>

          </div>

        )}

      </section>

    </div>
  )
}