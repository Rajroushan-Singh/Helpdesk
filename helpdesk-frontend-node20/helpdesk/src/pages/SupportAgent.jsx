import { useCallback, useEffect, useState } from 'react'
import { errorMessage, listAgentEscalations, updateEscalation } from '../services/tickets'
import { Badge, Empty, ErrorBox, Header, Loading } from '../components/ui'

function priorityLabel(value) {
  if (typeof value === 'string') return value
  return value?.priority || value?.level || 'Not assigned'
}

export default function SupportAgent() {
  const [tickets, setTickets] = useState([])
  const [notes, setNotes] = useState({})
  const [loading, setLoading] = useState(true)
  const [busyTicket, setBusyTicket] = useState('')
  const [error, setError] = useState('')
  const [message, setMessage] = useState('')

  const loadTickets = useCallback(async () => {
    setLoading(true)
    setError('')
    try {
      setTickets(await listAgentEscalations())
    } catch (requestError) {
      setError(errorMessage(requestError))
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => { loadTickets() }, [loadTickets])

  const handleUpdate = async (ticket, status) => {
    const resolutionNotes = (notes[ticket.ticket_id] ?? ticket.resolution_notes ?? '').trim()
    if (status === 'RESOLVED' && !resolutionNotes) {
      setError('Add investigation or resolution notes before resolving this ticket.')
      return
    }
    setError('')
    setMessage('')
    setBusyTicket(ticket.ticket_id)
    try {
      await updateEscalation(ticket.ticket_id, { status, resolution_notes: resolutionNotes })
      setMessage(status === 'RESOLVED' ? 'Escalation resolved and notes saved.' : 'Escalation marked in progress.')
      await loadTickets()
    } catch (requestError) {
      setError(errorMessage(requestError))
    } finally {
      setBusyTicket('')
    }
  }

  return (
    <div className="space-y-6">
      <Header title="My assigned escalations" eyebrow="Support workspace">
        <button type="button" className="btn btn-plain" onClick={loadTickets} disabled={loading}>{loading ? 'Refreshing…' : 'Refresh queue'}</button>
      </Header>
      <p className="max-w-3xl text-sm leading-6 text-slate-600">Review the AI handoff, document your investigation, and record the outcome. Resolution notes are required before a ticket can be closed.</p>

      {message && <p role="status" className="rounded-xl border border-emerald-200 bg-emerald-50 p-4 text-sm text-emerald-800">{message}</p>}
      {error && <ErrorBox message={error} onRetry={loadTickets} />}
      {loading && <Loading text="Loading assigned escalations…" />}
      {!loading && !error && tickets.length === 0 && <section className="card"><Empty>You have no assigned escalations at the moment.</Empty></section>}

      {!loading && tickets.map((ticket) => {
        const escalation = ticket.escalation_result || {}
        const resolved = ticket.escalation_status === 'RESOLVED'
        return (
          <article key={ticket.ticket_id} className="card space-y-5">
            <div className="flex flex-wrap items-start justify-between gap-3">
              <div className="min-w-0">
                <p className="font-mono text-xs text-slate-500">{ticket.ticket_id}</p>
                <h2 className="mt-1 text-lg font-semibold">{ticket.subject}</h2>
                <p className="mt-1 text-sm text-slate-600">Employee {ticket.employee_id || 'not recorded'} · Priority {priorityLabel(ticket.priority)}</p>
              </div>
              <Badge status={ticket.escalation_status || 'OPEN'} />
            </div>

            <section>
              <h3 className="text-sm font-semibold">Issue description</h3>
              <p className="mt-1 whitespace-pre-wrap text-sm leading-6 text-slate-700">{ticket.description}</p>
            </section>

            {escalation.handoff_summary && (
              <section className="rounded-xl border border-indigo-100 bg-indigo-50/60 p-4">
                <h3 className="text-sm font-semibold text-indigo-950">AI handoff summary</h3>
                <p className="mt-1 text-sm leading-6 text-indigo-950/80">{escalation.handoff_summary}</p>
                {Array.isArray(escalation.escalation_reasons) && escalation.escalation_reasons.length > 0 && (
                  <ul className="mt-3 list-disc space-y-1 pl-5 text-sm text-indigo-950/80">
                    {escalation.escalation_reasons.map((reason, index) => <li key={`${reason}-${index}`}>{reason}</li>)}
                  </ul>
                )}
              </section>
            )}

            <div>
              <label className="label" htmlFor={`resolution-${ticket.ticket_id}`}>Investigation and resolution notes</label>
              <textarea id={`resolution-${ticket.ticket_id}`} className="input min-h-28 resize-y" maxLength={5000} placeholder="Record what you checked, actions taken, and the outcome…" value={notes[ticket.ticket_id] ?? ticket.resolution_notes ?? ''} onChange={(event) => setNotes((previous) => ({ ...previous, [ticket.ticket_id]: event.target.value }))} disabled={resolved || busyTicket === ticket.ticket_id} />
              <p className="mt-1.5 text-xs text-slate-500">{(notes[ticket.ticket_id] ?? ticket.resolution_notes ?? '').length}/5,000 characters</p>
            </div>

            {resolved ? (
              <p className="rounded-lg bg-emerald-50 p-3 text-sm text-emerald-800">This escalation is resolved. The saved notes are shown above.</p>
            ) : (
              <div className="flex flex-wrap gap-2">
                {ticket.escalation_status === 'OPEN' && <button type="button" className="btn btn-plain" onClick={() => handleUpdate(ticket, 'IN_PROGRESS')} disabled={busyTicket === ticket.ticket_id}>{busyTicket === ticket.ticket_id ? 'Saving…' : 'Start working'}</button>}
                <button type="button" className="btn btn-primary" onClick={() => handleUpdate(ticket, 'RESOLVED')} disabled={busyTicket === ticket.ticket_id || !(notes[ticket.ticket_id] ?? ticket.resolution_notes ?? '').trim()}>{busyTicket === ticket.ticket_id ? 'Saving…' : 'Resolve ticket'}</button>
              </div>
            )}
          </article>
        )
      })}
    </div>
  )
}
