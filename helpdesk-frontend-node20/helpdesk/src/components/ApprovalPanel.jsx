
import { useState } from 'react'
import { decideTicket, errorMessage } from '../services/tickets'

export default function ApprovalPanel({ ticket, onDecision }) {
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [confirmation, setConfirmation] = useState('')

  const request = ticket.approval_request || ticket.action_result || {}

  const handleDecision = async (decision) => {
    const action = decision === 'approve' ? 'approve' : 'reject'

    const confirmed = window.confirm(
      `Are you sure you want to ${action} this request?`
    )

    if (!confirmed) return

    setLoading(true)
    setError('')
    setConfirmation('')

    try {
      const response = await decideTicket(ticket.ticket_id, {
        decision
      })

      setConfirmation(
        decision === 'approve'
          ? 'Administrator approval recorded successfully.'
          : 'Request rejected successfully.'
      )

      onDecision?.(response)
    } catch (err) {
      setError(errorMessage(err))
    } finally {
      setLoading(false)
    }
  }

  return (
    <section className="card space-y-4">
      <div>
        <h2 className="text-lg font-semibold">
          Administrator Approval
        </h2>

        <p className="mt-1 text-sm text-slate-500">
          This sensitive IT operation requires an administrator decision.
        </p>
      </div>

      <div className="rounded-lg bg-slate-50 p-4 space-y-2">
        <p className="text-sm">
          <span className="font-medium">Requested operation:</span>{' '}
          {request.tool || request.action || 'IT operation'}
        </p>

        <p className="text-sm">
          <span className="font-medium">Employee:</span>{' '}
          {request.employee_id || ticket.employee_id || 'N/A'}
        </p>

        <p className="text-sm">
          <span className="font-medium">Request ID:</span>{' '}
          {request.request_id || 'N/A'}
        </p>

        <p className="text-sm text-slate-600">
          {request.message ||
            'Review the ticket before making your decision.'}
        </p>
      </div>

      {error && (
        <div role="alert" className="rounded-lg bg-red-50 p-3 text-sm text-red-600">
          {error}
        </div>
      )}

      {confirmation && (
        <div role="status" aria-live="polite" className="rounded-lg bg-green-50 p-3 text-sm text-green-700">
          {confirmation}
        </div>
      )}

      {ticket.status === 'APPROVAL_PENDING' && (
        <div className="flex flex-wrap gap-3">
          <button
            type="button"
            disabled={loading}
            onClick={() => handleDecision('approve')}
            className="btn btn-primary"
          >
            {loading ? 'Processing...' : 'Approve Request'}
          </button>

          <button
            type="button"
            disabled={loading}
            onClick={() => handleDecision('reject')}
            className="btn border border-red-300 text-red-600 hover:bg-red-50"
          >
            Reject Request
          </button>
        </div>
      )}

      {ticket.status !== 'APPROVAL_PENDING' && (
        <p className="text-sm text-slate-500">
          This ticket is no longer awaiting approval.
        </p>
      )}
    </section>
  )
}
