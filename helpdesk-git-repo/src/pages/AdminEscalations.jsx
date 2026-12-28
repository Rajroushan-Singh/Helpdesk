import { useCallback, useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import {
  assignEscalation,
  createSupportAgent,
  errorMessage,
  listAdminEscalations,
  listSupportAgents,
} from '../services/tickets'
import { Badge, Empty, ErrorBox, Field, Header, Loading } from '../components/ui'

const initialAgent = { employee_id: '', full_name: '', password: '' }

function getPriority(value) {
  if (typeof value === 'string') return value
  return value?.priority || value?.level || 'Not assigned'
}

export default function AdminEscalations() {
  const [tickets, setTickets] = useState([])
  const [agents, setAgents] = useState([])
  const [assignments, setAssignments] = useState({})
  const [agentForm, setAgentForm] = useState(initialAgent)
  const [loading, setLoading] = useState(true)
  const [creatingAgent, setCreatingAgent] = useState(false)
  const [busyTicket, setBusyTicket] = useState('')
  const [error, setError] = useState('')
  const [message, setMessage] = useState('')

  const loadData = useCallback(async () => {
    setLoading(true)
    setError('')
    try {
      const [escalations, supportAgents] = await Promise.all([
        listAdminEscalations(),
        listSupportAgents(),
      ])
      setTickets(escalations)
      setAgents(supportAgents)
    } catch (requestError) {
      setError(errorMessage(requestError))
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => { loadData() }, [loadData])

  const handleCreateAgent = async (event) => {
    event.preventDefault()
    setError('')
    setMessage('')
    const body = {
      employee_id: agentForm.employee_id.trim(),
      full_name: agentForm.full_name.trim(),
      password: agentForm.password,
    }
    if (!body.employee_id || body.full_name.length < 2 || body.password.length < 8) {
      setError('Enter an employee ID, a name of at least 2 characters, and a password of at least 8 characters.')
      return
    }

    setCreatingAgent(true)
    try {
      await createSupportAgent(body)
      setAgentForm(initialAgent)
      setMessage('Support-agent account created. Share the initial password securely with the agent.')
      await loadData()
    } catch (requestError) {
      setError(errorMessage(requestError))
    } finally {
      setCreatingAgent(false)
    }
  }

  const handleAssign = async (ticket) => {
    const selectedAgent = assignments[ticket.ticket_id] ?? ticket.assigned_agent?.id
    if (!selectedAgent) {
      setError('Choose a support agent before assigning this ticket.')
      return
    }
    setError('')
    setMessage('')
    setBusyTicket(ticket.ticket_id)
    try {
      await assignEscalation(ticket.ticket_id, Number(selectedAgent))
      setMessage(`Ticket ${ticket.ticket_id} assigned successfully.`)
      await loadData()
    } catch (requestError) {
      setError(errorMessage(requestError))
    } finally {
      setBusyTicket('')
    }
  }

  return (
    <div className="space-y-6">
      <Header title="Escalation management" eyebrow="Administrator workspace">
        <Link to="/admin" className="btn btn-plain">Back to all tickets</Link>
      </Header>
      <p className="max-w-3xl text-sm leading-6 text-slate-600">Route cases flagged for human support to an active agent. Create accounts here before assigning an escalation.</p>

      {message && <p role="status" className="rounded-xl border border-emerald-200 bg-emerald-50 p-4 text-sm text-emerald-800">{message}</p>}
      {error && <ErrorBox message={error} onRetry={loadData} />}

      <section className="card space-y-5">
        <div>
          <h2 className="text-lg font-semibold">Support agents</h2>
          <p className="mt-1 text-sm text-slate-600">Create a support-agent login and review active accounts.</p>
        </div>

        <form onSubmit={handleCreateAgent} className="grid gap-4 md:grid-cols-2 xl:grid-cols-4">
          <Field label="Employee ID" htmlFor="agent-id">
            <input id="agent-id" className="input" value={agentForm.employee_id} onChange={(event) => setAgentForm((value) => ({ ...value, employee_id: event.target.value }))} autoComplete="off" maxLength={100} required />
          </Field>
          <Field label="Full name" htmlFor="agent-name">
            <input id="agent-name" className="input" value={agentForm.full_name} onChange={(event) => setAgentForm((value) => ({ ...value, full_name: event.target.value }))} autoComplete="name" minLength={2} maxLength={150} required />
          </Field>
          <Field label="Temporary password" htmlFor="agent-password" hint="At least 8 characters; provide it to the agent securely.">
            <input id="agent-password" className="input" type="password" value={agentForm.password} onChange={(event) => setAgentForm((value) => ({ ...value, password: event.target.value }))} autoComplete="new-password" minLength={8} maxLength={128} required />
          </Field>
          <div className="flex items-end">
            <button className="btn btn-primary w-full" type="submit" disabled={creatingAgent || agentForm.password.length < 8}>
              {creatingAgent ? 'Creating account…' : 'Create support agent'}
            </button>
          </div>
        </form>

        {loading ? <Loading text="Loading active support agents…" /> : agents.length === 0 ? (
          <Empty>No support agents yet. Create the first account above.</Empty>
        ) : (
          <ul className="grid gap-2 sm:grid-cols-2 lg:grid-cols-3" aria-label="Active support agents">
            {agents.map((agent) => (
              <li key={agent.id} className="flex items-center gap-3 rounded-xl border border-slate-200 bg-slate-50 p-3">
                <span aria-hidden="true" className="grid size-9 shrink-0 place-items-center rounded-full bg-indigo-100 text-sm font-semibold text-indigo-700">{agent.full_name?.slice(0, 1)?.toUpperCase() || 'A'}</span>
                <span className="min-w-0"><span className="block truncate text-sm font-semibold">{agent.full_name}</span><span className="block truncate text-xs text-slate-500">{agent.employee_id}</span></span>
              </li>
            ))}
          </ul>
        )}
      </section>

      <section className="card space-y-4">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div>
            <h2 className="text-lg font-semibold">Open escalations</h2>
            <p className="mt-1 text-sm text-slate-600">Assign an unresolved ticket to an active support agent.</p>
          </div>
          <button type="button" className="btn btn-plain" onClick={loadData} disabled={loading}>{loading ? 'Refreshing…' : 'Refresh queue'}</button>
        </div>

        {loading ? <Loading text="Loading escalations…" /> : tickets.length === 0 ? (
          <Empty>No escalated tickets are waiting for assignment.</Empty>
        ) : (
          <div className="space-y-3">
            {tickets.map((ticket) => (
              <article key={ticket.ticket_id} className="rounded-xl border border-slate-200 p-4 sm:p-5">
                <div className="flex flex-wrap items-start justify-between gap-3">
                  <div className="min-w-0">
                    <p className="font-mono text-xs text-slate-500">{ticket.ticket_id}</p>
                    <Link to={`/admin/tickets/${encodeURIComponent(ticket.ticket_id)}`} className="mt-1 block font-semibold text-slate-900 hover:text-indigo-700 hover:underline">{ticket.subject}</Link>
                    <p className="mt-1 text-sm text-slate-600">Employee {ticket.employee_id || 'not recorded'} · Priority {getPriority(ticket.priority)}</p>
                  </div>
                  <Badge status={ticket.escalation_status || 'OPEN'} />
                </div>
                {ticket.escalation_result?.handoff_summary && <p className="mt-3 rounded-lg bg-slate-50 p-3 text-sm leading-6 text-slate-600">{ticket.escalation_result.handoff_summary}</p>}
                <div className="mt-4 flex flex-col gap-2 sm:flex-row">
                  <label className="sr-only" htmlFor={`assign-${ticket.ticket_id}`}>Choose a support agent for {ticket.ticket_id}</label>
                  <select id={`assign-${ticket.ticket_id}`} className="input mt-0 flex-1" value={assignments[ticket.ticket_id] ?? ticket.assigned_agent?.id ?? ''} onChange={(event) => setAssignments((previous) => ({ ...previous, [ticket.ticket_id]: event.target.value }))} disabled={!agents.length || ticket.escalation_status === 'RESOLVED'}>
                    <option value="">{agents.length ? 'Select a support agent' : 'Create an agent first'}</option>
                    {agents.map((agent) => <option key={agent.id} value={agent.id}>{agent.full_name} ({agent.employee_id})</option>)}
                  </select>
                  <button type="button" className="btn btn-primary" onClick={() => handleAssign(ticket)} disabled={!agents.length || ticket.escalation_status === 'RESOLVED' || busyTicket === ticket.ticket_id}>
                    {busyTicket === ticket.ticket_id ? 'Assigning…' : ticket.assigned_agent ? 'Reassign ticket' : 'Assign ticket'}
                  </button>
                </div>
                {ticket.assigned_agent && <p className="mt-2 text-xs text-slate-500">Currently assigned to {ticket.assigned_agent.full_name}.</p>}
              </article>
            ))}
          </div>
        )}
      </section>
    </div>
  )
}
