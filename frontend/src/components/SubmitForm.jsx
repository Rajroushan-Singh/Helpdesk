
import { useState } from 'react'
import { createTicket, errorMessage } from '../services/tickets'

export default function SubmitForm({ onSubmitted }) {
  const [subject, setSubject] = useState('')
  const [description, setDescription] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const handleSubmit = async (event) => {
    event.preventDefault()

    setError('')

    if (subject.trim().length < 3) {
      setError('Subject must contain at least 3 characters.')
      return
    }

    if (description.trim().length < 5) {
      setError('Description must contain at least 5 characters.')
      return
    }

    setLoading(true)

    try {
      const response = await createTicket({
        subject: subject.trim(),
        description: description.trim()
      })

      onSubmitted?.(response)

      setSubject('')
      setDescription('')
    } catch (err) {
      setError(errorMessage(err))
      onSubmitted?.(null)
    } finally {
      setLoading(false)
    }
  }

  return (
    <section className="card space-y-4">
      <div>
        <h2 className="text-lg font-semibold">
          Submit an IT Support Ticket
        </h2>

        <p className="mt-1 text-sm text-slate-500">
          Describe your issue clearly so our AI agents can assist you.
        </p>
      </div>

      <form onSubmit={handleSubmit} className="space-y-4">

        <div>
          <label className="mb-2 block text-sm font-medium">
            Subject
          </label>

          <input
            type="text"
            value={subject}
            onChange={(event) => setSubject(event.target.value)}
            placeholder="Example: Unable to connect to VPN"
            className="input w-full"
            minLength={3}
            maxLength={255}
            required
          />
        </div>

        <div>
          <label className="mb-2 block text-sm font-medium">
            Description
          </label>

          <textarea
            value={description}
            onChange={(event) => setDescription(event.target.value)}
            placeholder="Explain your IT issue in detail..."
            className="input w-full min-h-32 resize-y"
            minLength={5}
            required
          />
        </div>

        {error && (
          <div className="rounded-lg bg-red-50 p-3 text-sm text-red-600">
            {error}
          </div>
        )}

        <button
          type="submit"
          disabled={loading}
          className="btn btn-primary"
        >
          {loading ? 'Processing ticket...' : 'Submit Ticket'}
        </button>

      </form>
    </section>
  )
}
