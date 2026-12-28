
import { useState } from 'react'
import { Link } from 'react-router-dom'

import useApi from '../hooks/useApi'
import { listTickets } from '../services/tickets'

import SubmitForm from '../components/SubmitForm'
import TicketTable from '../components/TicketTable'
import AiResult from '../components/AiResult'
import ClarificationPanel from '../components/ClarificationPanel'

import { Badge, ErrorBox, Header, Loading } from '../components/ui'

export default function Employee() {
  const { data, error, loading, reload } = useApi(listTickets)

  const [result, setResult] = useState(null)

  let user = null

  try {
    user = JSON.parse(localStorage.getItem('user') || 'null')
  } catch {
    user = null
  }

  const tickets = data || []

  const handleSubmission = (res) => {
    setResult(res)

    if (res) {
      reload()
    }
  }

  const handleClarification = (res) => {
    setResult((previous) => ({
      ...previous,
      ...res,
    }))

    reload()
  }

  const clarificationMessage =
    result?.interrupt?.type === 'clarification_request'
      ? result.interrupt.message
      : null

  return (
    <div className="space-y-6">

      <Header title="Employee dashboard" />

      {/* Employee welcome section */}
      <section className="card">
        <h2 className="text-lg font-semibold">
          Welcome, {user?.full_name || 'Employee'}
        </h2>

        <p className="mt-1 text-sm text-slate-500">
          Employee ID: {user?.employee_id || 'N/A'}
        </p>

        <p className="mt-2 text-sm text-slate-600">
          Submit IT support requests and track their progress here.
        </p>
      </section>

      {/* Ticket submission */}
      <SubmitForm onSubmitted={handleSubmission} />

      {/* Newly submitted ticket result */}
      {result && (
        <div className="space-y-4" aria-live="polite">

          <div className="card flex flex-wrap items-center gap-3 text-sm">

            <Badge status={result.status} />

            <span>{result.message}</span>

            {result.ticket_id && (
              <Link
                className="font-medium text-indigo-700 underline"
                to={`/employee/tickets/${result.ticket_id}`}
              >
                View ticket
              </Link>
            )}

          </div>

          {/* Clarification request */}
          {clarificationMessage && result.status === 'CLARIFICATION_PENDING' && (
            <ClarificationPanel
              ticketId={result.ticket_id}
              message={clarificationMessage}
              onSubmitted={handleClarification}
            />
          )}

          {/* Updated AI results */}
          <AiResult ticket={result} />

          {/* Next workflow state */}
          {result.status === 'APPROVAL_PENDING' && (
            <p className="rounded-lg bg-amber-50 p-3 text-sm text-amber-800">
              Your ticket is waiting for administrator approval.
            </p>
          )}

          {result.status === 'ESCALATED' && (
            <p className="rounded-lg bg-red-50 p-3 text-sm text-red-700">
              Your ticket has been escalated to human support.
            </p>
          )}

        </div>
      )}

      {/* Ticket history */}
      <section className="card space-y-3">

        <div className="flex flex-wrap items-end justify-between gap-3">

          <div>
            <h2 className="font-semibold">
              Ticket history
            </h2>

            <p className="text-sm text-slate-500">
              Track your previously submitted tickets.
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

        {error && (
          <ErrorBox
            message={error}
            onRetry={reload}
          />
        )}

        {loading && (
          <Loading text="Loading tickets" />
        )}

        {data && (
          <TicketTable
            tickets={tickets}
            basePath="/employee/tickets"
            empty="No tickets yet. Submit one above."
          />
        )}

      </section>

    </div>
  )
}
