const statusStyles = {
  PROCESSING: 'bg-sky-50 text-sky-700 ring-sky-600/15',
  APPROVAL_PENDING: 'bg-amber-50 text-amber-800 ring-amber-600/20',
  CLARIFICATION_PENDING: 'bg-violet-50 text-violet-800 ring-violet-600/20',
  APPROVED: 'bg-emerald-50 text-emerald-800 ring-emerald-600/20',
  REJECTED: 'bg-rose-50 text-rose-800 ring-rose-600/20',
  COMPLETED: 'bg-indigo-50 text-indigo-800 ring-indigo-600/20',
  ESCALATED: 'bg-red-50 text-red-800 ring-red-600/20',
  FAILED: 'bg-rose-50 text-rose-800 ring-rose-600/20',
  OPEN: 'bg-amber-50 text-amber-800 ring-amber-600/20',
  IN_PROGRESS: 'bg-blue-50 text-blue-800 ring-blue-600/20',
  RESOLVED: 'bg-emerald-50 text-emerald-800 ring-emerald-600/20',
}

export const label = (value = '') => String(value).replaceAll('_', ' ').toLowerCase().replace(/^./, (char) => char.toUpperCase())

export function formatDate(value, options = {}) {
  if (!value) return 'Not available'
  const normalized = /Z|[+-]\d\d:\d\d$/.test(value) ? value : `${value}Z`
  const date = new Date(normalized)
  return Number.isNaN(date.getTime()) ? 'Not available' : date.toLocaleString(undefined, options)
}

export function Badge({ status }) {
  const tone = statusStyles[status] || 'bg-slate-100 text-slate-700 ring-slate-500/15'
  return <span className={`inline-flex items-center whitespace-nowrap rounded-full px-2.5 py-1 text-xs font-semibold ring-1 ring-inset ${tone}`}>{label(status || 'Unknown')}</span>
}

export function Loading({ text = 'Loading' }) {
  return (
    <p role="status" className="flex items-center gap-2 text-sm text-slate-600">
      <span aria-hidden="true" className="size-4 animate-spin rounded-full border-2 border-indigo-600 border-t-transparent motion-reduce:animate-none" />
      {text}
    </p>
  )
}

export function ErrorBox({ message, onRetry }) {
  return (
    <div role="alert" className="flex flex-wrap items-center justify-between gap-3 rounded-xl border border-rose-200 bg-rose-50 p-4 text-sm text-rose-800">
      <span>{message}</span>
      {onRetry && <button type="button" className="font-semibold underline underline-offset-2" onClick={onRetry}>Try again</button>}
    </div>
  )
}

export function Empty({ children }) {
  return <p className="py-10 text-center text-sm text-slate-500">{children}</p>
}

export function Header({ title, children, eyebrow }) {
  return (
    <header className="flex flex-wrap items-end justify-between gap-4">
      <div>
        {eyebrow && <p className="mb-1 text-xs font-semibold uppercase tracking-[0.16em] text-indigo-600">{eyebrow}</p>}
        <h1 className="text-2xl font-semibold tracking-tight text-slate-950 sm:text-3xl">{title}</h1>
      </div>
      {children}
    </header>
  )
}

export function PageIntro({ children }) {
  return <p className="max-w-3xl text-sm leading-6 text-slate-600">{children}</p>
}

export function Field({ label: fieldLabel, htmlFor, hint, children }) {
  return (
    <div>
      <label htmlFor={htmlFor} className="label">{fieldLabel}</label>
      {children}
      {hint && <p className="mt-1.5 text-xs text-slate-500">{hint}</p>}
    </div>
  )
}
