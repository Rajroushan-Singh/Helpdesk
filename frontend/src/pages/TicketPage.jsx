
import { useCallback, useEffect, useState } from 'react'
import { Link, useParams } from 'react-router-dom'

import { getTicket, errorMessage } from '../services/tickets'

import ApprovalPanel from '../components/ApprovalPanel'
import AiResult from '../components/AiResult'
import ClarificationPanel from '../components/ClarificationPanel'

import { Badge, ErrorBox, Header, Loading } from '../components/ui'

function EscalationPanel({ escalation }) {
  if (!escalation?.escalated) return null

  return (
    <section className="card space-y-4 border border-red-200">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <p className="text-xs font-semibold uppercase tracking-wide text-red-600">
            Human support handoff
          </p>

          <h3 className="mt-1 text-lg font-semibold">
            Ticket requires escalation
          </h3>
        </div>

        <span className="rounded-full bg-red-100 px-3 py-1 text-sm font-semibold text-red-700">
          {escalation.status || 'OPEN'}
        </span>
      </div>

      <div className="grid gap-4 sm:grid-cols-2">
        <div>
          <p className="text-xs text-slate-500">Priority</p>
          <p className="mt-1 font-medium">
            {escalation.priority || 'N/A'}
          </p>
        </div>

        <div>
          <p className="text-xs text-slate-500">Affected system</p>
          <p className="mt-1 font-medium">
            {escalation.affected_system || 'N/A'}
          </p>
        </div>
      </div>

      <div>
        <h4 className="mb-1 font-semibold">Handoff summary</h4>
        <p className="text-sm leading-6 text-slate-600">
          {escalation.handoff_summary}
        </p>
      </div>

      <div>
        <h4 className="mb-2 font-semibold">Escalation reasons</h4>

        <ul className="list-disc space-y-1 pl-5 text-sm text-slate-600">
          {(escalation.escalation_reasons || []).map((reason, index) => (
            <li key={index}>{reason}</li>
          ))}
        </ul>
      </div>

      <div>
        <h4 className="mb-1 font-semibold">Requested action</h4>
        <p className="text-sm text-slate-600">
          {escalation.requested_action || 'Not specified'}
        </p>
      </div>

      <div>
        <h4 className="mb-1 font-semibold">Business impact</h4>
        <p className="text-sm text-slate-600">
          {escalation.business_impact || 'Not specified'}
        </p>
      </div>

      <p className="text-xs text-slate-500">
        This ticket has been flagged for human support. No human resolution
        has been recorded yet.
      </p>
    </section>
  )
}

export default function TicketPage({ admin = false }) {
  const { ticketId } = useParams()

  const [ticket, setTicket] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  const loadTicket = useCallback(async () => {
    setLoading(true)
    setError('')

    try {
      const response = await getTicket(ticketId)
      setTicket(response)
    } catch (err) {
      setError(errorMessage(err))
    } finally {
      setLoading(false)
    }
  }, [ticketId])

  useEffect(() => {
    loadTicket()
  }, [loadTicket])

  const handleDecision = (response) => {
    if (response?.ticket) {
      setTicket((previous) => ({
        ...previous,
        ...response.ticket,
      }))
    } else {
      loadTicket()
    }
  }

  const handleClarification = (response) => {
    setTicket((previous) => ({
      ...previous,
      ...response,
    }))
  }

  const backPath = admin ? '/admin' : '/employee'

  const clarificationMessage =
    ticket?.interrupt?.type === 'clarification_request'
      ? ticket.interrupt.message
      : null

  return (
    <div className="space-y-6">
      <Header title="Ticket details" />

      <Link
        to={backPath}
        className="inline-block text-sm font-medium text-indigo-600 hover:underline"
      >
        ← Back to dashboard
      </Link>

      {loading && <Loading text="Loading ticket details..." />}

      {error && (
        <ErrorBox message={error} onRetry={loadTicket} />
      )}

      {ticket && (
        <>
          <section className="card space-y-4">
            <div className="flex flex-wrap items-center justify-between gap-3">
              <div>
                <p className="text-xs text-slate-500">
                  Ticket ID: {ticket.ticket_id}
                </p>

                <h2 className="mt-2 text-xl font-semibold">
                  {ticket.subject}
                </h2>
              </div>

              <Badge status={ticket.status} />
            </div>

            <div className="grid gap-4 sm:grid-cols-2">
              <div>
                <p className="text-xs text-slate-500">Employee</p>
                <p className="mt-1 font-medium">
                  {ticket.employee_id || 'N/A'}
                </p>
              </div>

              <div>
                <p className="text-xs text-slate-500">Created</p>
                <p className="mt-1 font-medium">
                  {ticket.created_at
                    ? new Date(ticket.created_at).toLocaleString()
                    : 'N/A'}
                </p>
              </div>
            </div>

            <div>
              <h3 className="mb-2 font-semibold">
                Issue Description
              </h3>

              <p className="whitespace-pre-wrap text-sm text-slate-600">
                {ticket.description}
              </p>
            </div>
          </section>

          {/* Clarification request */}
          {ticket.status === 'CLARIFICATION_PENDING' &&
            clarificationMessage &&
            !admin && (
              <ClarificationPanel
                ticketId={ticket.ticket_id}
                message={clarificationMessage}
                onSubmitted={handleClarification}
              />
            )}

          {/* AI processing results */}
          <AiResult ticket={ticket} />

          {/* Escalation */}
          <EscalationPanel
            escalation={ticket.escalation_result}
          />

          {/* Admin approval */}
          {admin && ticket.status === 'APPROVAL_PENDING' && (
            <ApprovalPanel
              ticket={ticket}
              onDecision={handleDecision}
            />
          )}

          {/* Approval history */}
          {ticket.approval_result && (
            <section className="card space-y-2">
              <h3 className="font-semibold">Approval History</h3>

              <p className="text-sm">
                Decision: {ticket.approval_result.status}
              </p>

              <p className="text-sm text-slate-500">
                Approver: {ticket.approval_result.approver || 'N/A'}
              </p>
            </section>
          )}

          <button
            className="btn btn-plain"
            onClick={loadTicket}
            disabled={loading}
          >
            Refresh ticket
          </button>
        </>
      )}
    </div>
  )
}
