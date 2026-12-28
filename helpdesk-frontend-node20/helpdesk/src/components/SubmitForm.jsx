import { useState } from 'react'
import { createTicket, errorMessage } from '../services/tickets'
import { Field } from './ui'

export default function SubmitForm({ onSubmitted }) {
  const [subject, setSubject] = useState('')
  const [description, setDescription] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const handleSubmit = async (event) => {
    event.preventDefault()
    setError('')
    const trimmedSubject = subject.trim()
    const trimmedDescription = description.trim()
    if (trimmedSubject.length < 3 || trimmedSubject.length > 255) {
      setError('Subject must be between 3 and 255 characters.')
      return
    }
    if (trimmedDescription.length < 5 || trimmedDescription.length > 5000) {
      setError('Description must be between 5 and 5,000 characters.')
      return
    }

    setLoading(true)
    try {
      const result = await createTicket({ subject: trimmedSubject, description: trimmedDescription })
      onSubmitted?.(result)
      setSubject('')
      setDescription('')
    } catch (requestError) {
      setError(errorMessage(requestError))
      onSubmitted?.(null)
    } finally {
      setLoading(false)
    }
  }

  return (
    <section className="card space-y-5">
      <div>
        <p className="text-xs font-semibold uppercase tracking-[0.16em] text-indigo-600">New request</p>
        <h2 className="mt-1 text-lg font-semibold">Submit an IT support ticket</h2>
        <p className="mt-1 text-sm leading-6 text-slate-600">Describe what happened, which service or device is affected, and what you were trying to do.</p>
      </div>

      <form onSubmit={handleSubmit} className="space-y-4">
        <Field label="Subject" htmlFor="ticket-subject" hint={`${subject.length}/255 characters`}>
          <input id="ticket-subject" name="subject" value={subject} onChange={(event) => setSubject(event.target.value)} placeholder="Example: Unable to connect to VPN" className="input" minLength={3} maxLength={255} required />
        </Field>
        <Field label="Description" htmlFor="ticket-description" hint={`${description.length}/5,000 characters`}>
          <textarea id="ticket-description" name="description" value={description} onChange={(event) => setDescription(event.target.value)} placeholder="Explain the issue and how it affects your work…" className="input min-h-32 resize-y" minLength={5} maxLength={5000} required />
        </Field>
        {error && <p role="alert" className="rounded-lg border border-rose-200 bg-rose-50 p-3 text-sm text-rose-800">{error}</p>}
        <div className="flex flex-wrap items-center justify-between gap-3">
          <p className="text-xs text-slate-500">The helpdesk workflow may take a short time to analyze a request.</p>
          <button type="submit" disabled={loading || subject.trim().length < 3 || description.trim().length < 5} className="btn btn-primary">
            {loading ? 'Processing ticket…' : 'Submit ticket'}
          </button>
        </div>
      </form>
    </section>
  )
}
