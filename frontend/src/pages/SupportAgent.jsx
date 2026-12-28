import { useEffect, useState } from 'react'

import {
  listAgentEscalations,
  updateEscalation,
  errorMessage,
} from '../services/tickets'

import {
  Header,
  Badge,
  Loading,
  ErrorBox,
} from '../components/ui'


export default function SupportAgent() {

  const [tickets, setTickets] = useState([])
  const [notes, setNotes] = useState({})
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [message, setMessage] = useState('')

  async function loadTickets() {

    setLoading(true)
    setError('')

    try {

      const result = await listAgentEscalations()

      setTickets(result)

    } catch (err) {

      setError(errorMessage(err))

    } finally {

      setLoading(false)
    }
  }

  useEffect(() => {
    loadTickets()
  }, [])

  async function handleUpdate(ticketId, status) {

    const resolutionNotes = notes[ticketId] || ''

    if (status === 'RESOLVED' && !resolutionNotes.trim()) {
      setError('Please enter resolution notes before resolving.')
      return
    }

    try {

      setError('')
      setMessage('')

      await updateEscalation(ticketId, {
        status,
        resolution_notes: resolutionNotes,
      })

      setMessage('Escalation updated successfully.')

      await loadTickets()

    } catch (err) {

      setError(errorMessage(err))
    }
  }

  return (
    <div className="space-y-6">

      <Header title="Support Agent Dashboard" />

      <section className="card">

        <div className="flex justify-between items-center mb-4">

          <div>
            <h2 className="font-semibold">
              My Assigned Escalations
            </h2>

            <p className="text-sm text-slate-500">
              Review and resolve tickets assigned to you.
            </p>
          </div>

          <button
            className="btn btn-plain"
            onClick={loadTickets}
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

        {error && <ErrorBox message={error} onRetry={loadTickets} />}

        {loading && <Loading text="Loading assigned escalations..." />}

        {!loading && tickets.length === 0 && (
          <p className="text-center text-sm text-slate-500 py-8">
            You currently have no assigned escalations.
          </p>
        )}

        {!loading && tickets.map((ticket) => (

          <article
            key={ticket.ticket_id}
            className="border rounded-xl p-5 mb-4 space-y-4"
          >

            <div className="flex flex-wrap justify-between gap-3">

              <div>
                <p className="font-mono text-xs text-slate-500">
                  {ticket.ticket_id}
                </p>

                <h3 className="font-semibold mt-1">
                  {ticket.subject}
                </h3>
              </div>

              <Badge status={ticket.escalation_status} />

            </div>

            <div>
              <p className="text-sm text-slate-500">
                Employee: {ticket.employee_id}
              </p>

              <p className="text-sm text-slate-500">
                Priority: {typeof ticket.priority === 'object'
                  ? ticket.priority?.priority ||
                    ticket.priority?.level ||
                    'N/A'
                  : ticket.priority || 'N/A'}
              </p>
            </div>

            <div>
              <h4 className="font-medium text-sm mb-1">
                Issue Description
              </h4>

              <p className="text-sm text-slate-600 whitespace-pre-wrap">
                {ticket.description}
              </p>
            </div>

            {ticket.escalation_result?.handoff_summary && (

              <div className="bg-slate-50 rounded-lg p-3">

                <h4 className="font-medium text-sm mb-1">
                  AI Handoff Summary
                </h4>

                <p className="text-sm text-slate-600">
                  {ticket.escalation_result.handoff_summary}
                </p>

              </div>

            )}

            <div>
              <label className="block text-sm font-medium mb-2">
                Investigation / Resolution Notes
              </label>

              <textarea
                className="input w-full min-h-24"
                placeholder="Record investigation findings and resolution..."
                value={notes[ticket.ticket_id] ?? ticket.resolution_notes ?? ''}
                onChange={(e) =>
                  setNotes((prev) => ({
                    ...prev,
                    [ticket.ticket_id]: e.target.value,
                  }))
                }
              />
            </div>

            <div className="flex flex-wrap gap-3">

              {ticket.escalation_status === 'OPEN' && (

                <button
                  className="btn btn-primary"
                  onClick={() =>
                    handleUpdate(ticket.ticket_id, 'IN_PROGRESS')
                  }
                >
                  Start Working
                </button>

              )}

              <button
                className="btn btn-primary"
                onClick={() =>
                  handleUpdate(ticket.ticket_id, 'RESOLVED')
                }
              >
                Resolve Ticket
              </button>

            </div>

          </article>

        ))}

      </section>

    </div>
  )
}