
import { Link } from 'react-router-dom'
import { Badge } from './ui'

function PriorityBadge({ priority }) {
  const styles = {
    P1: 'bg-red-100 text-red-700',
    P2: 'bg-orange-100 text-orange-700',
    P3: 'bg-yellow-100 text-yellow-700',
    P4: 'bg-green-100 text-green-700'
  }

  return (
    <span
      className={`rounded-full px-2.5 py-1 text-xs font-semibold ${
        styles[priority] || 'bg-slate-100 text-slate-600'
      }`}
    >
      {priority || 'N/A'}
    </span>
  )
}

export default function TicketTable({
  tickets = [],
  basePath,
  empty = 'No tickets found.'
}) {
  if (!tickets.length) {
    return (
      <div className="py-10 text-center text-sm text-slate-500">
        {empty}
      </div>
    )
  }

  return (
    <div className="overflow-x-auto">
      <table className="w-full text-left text-sm">
        <thead>
          <tr className="border-b border-slate-200 text-slate-500">
            <th className="px-4 py-3 font-medium">Ticket ID</th>
            <th className="px-4 py-3 font-medium">Subject</th>
            <th className="px-4 py-3 font-medium">Priority</th>
            <th className="px-4 py-3 font-medium">Status</th>
            <th className="px-4 py-3 font-medium">Created</th>
            <th className="px-4 py-3 font-medium">Action</th>
          </tr>
        </thead>

        <tbody>
          {tickets.map((ticket) => {
            const priority =
              ticket.ticket_intelligence?.priority?.priority ||
              ticket.ticket_intelligence?.priority?.level ||
              ticket.priority

            return (
              <tr
                key={ticket.ticket_id}
                className="border-b border-slate-100 hover:bg-slate-50"
              >
                <td className="px-4 py-4 font-mono text-xs">
                  {ticket.ticket_id?.slice(0, 8) || 'N/A'}
                </td>

                <td className="px-4 py-4 font-medium text-slate-800">
                  {ticket.subject}
                </td>

                <td className="px-4 py-4">
                  <PriorityBadge priority={priority} />
                </td>

                <td className="px-4 py-4">
                  <Badge status={ticket.status} />
                </td>

                <td className="px-4 py-4 text-slate-500">
                  {ticket.created_at
                    ? new Date(ticket.created_at).toLocaleDateString()
                    : 'N/A'}
                </td>

                <td className="px-4 py-4">
                  <Link
                    to={`${basePath}/${ticket.ticket_id}`}
                    className="font-medium text-indigo-600 hover:underline"
                  >
                    View details
                  </Link>
                </td>
              </tr>
            )
          })}
        </tbody>
      </table>
    </div>
  )
}
