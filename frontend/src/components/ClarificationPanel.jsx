
import { useState } from 'react'
import {
  submitClarification,
  errorMessage,
} from '../services/tickets'

export default function ClarificationPanel({
  ticketId,
  message,
  onSubmitted,
}) {
  const [response, setResponse] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const handleSubmit = async (event) => {
    event.preventDefault()

    if (response.trim().length < 2) {
      setError('Please provide a little more information.')
      return
    }

    setLoading(true)
    setError('')

    try {
      const result = await submitClarification(
        ticketId,
        response.trim()
      )

      setResponse('')

      if (onSubmitted) {
        onSubmitted(result)
      }
    } catch (err) {
      setError(errorMessage(err))
    } finally {
      setLoading(false)
    }
  }

  return (
    <section className="card space-y-4 border border-amber-200">
      <div>
        <p className="text-xs font-semibold uppercase tracking-wide text-amber-700">
          Additional information required
        </p>

        <h3 className="mt-1 text-lg font-semibold">
          The AI needs clarification
        </h3>

        <p className="mt-2 text-sm leading-6 text-slate-600">
          Please answer the following question so NeuraDesk
          can understand your issue and continue processing
          your ticket.
        </p>
      </div>

      <div className="rounded-lg bg-amber-50 p-4">
        <p className="text-sm font-medium text-amber-900">
          {message || 'Could you provide more details about your issue?'}
        </p>
      </div>

      <form onSubmit={handleSubmit} className="space-y-3">
        <label
          htmlFor={`clarification-${ticketId}`}
          className="block text-sm font-medium text-slate-700"
        >
          Your response
        </label>

        <textarea
          id={`clarification-${ticketId}`}
          value={response}
          onChange={(event) => setResponse(event.target.value)}
          placeholder="Enter the additional details here..."
          rows={4}
          maxLength={2000}
          disabled={loading}
          required
          className="input min-h-28 w-full resize-y"
        />

        <div className="flex flex-wrap items-center justify-between gap-3">
          <p className="text-xs text-slate-500">
            {response.length}/2000 characters
          </p>

          <button
            type="submit"
            disabled={loading || response.trim().length < 2}
            className="btn btn-primary"
          >
            {loading ? 'Submitting...' : 'Submit clarification'}
          </button>
        </div>

        {error && (
          <p role="alert" className="text-sm text-red-600">
            {error}
          </p>
        )}
      </form>
    </section>
  )
}
