const tones = {
  PROCESSING: 'bg-sky-100 text-sky-800',
  APPROVAL_PENDING: 'bg-amber-100 text-amber-800',
  APPROVED: 'bg-emerald-100 text-emerald-800',
  REJECTED: 'bg-rose-100 text-rose-800',
  COMPLETED: 'bg-indigo-100 text-indigo-800',
}
export const STATUSES = Object.keys(tones)
export const label = (s = '') => s.replaceAll('_', ' ').toLowerCase().replace(/^./, (c) => c.toUpperCase())
// SQLite drops the timezone; the backend stores UTC.
export const formatDate = (v) => (v ? new Date(/Z|[+-]\d\d:\d\d$/.test(v) ? v : `${v}Z`).toLocaleString() : 'Not available')

export const Badge = ({ status }) => (
  <span className={`inline-block whitespace-nowrap rounded-full px-2.5 py-0.5 text-xs font-medium ${tones[status] || 'bg-slate-100'}`}>{label(status)}</span>
)
export const Loading = ({ text = 'Loading' }) => (
  <p role="status" className="flex items-center gap-2 text-sm text-slate-600">
    <span className="size-4 animate-spin rounded-full border-2 border-indigo-600 border-t-transparent motion-reduce:animate-none" />{text}
  </p>
)
export const ErrorBox = ({ message, onRetry }) => (
  <div role="alert" className="rounded-lg border border-rose-200 bg-rose-50 p-3 text-sm text-rose-800">
    {message} {onRetry && <button className="cursor-pointer font-medium underline" onClick={onRetry}>Try again</button>}
  </div>
)
export const Empty = ({ children }) => <p className="py-8 text-center text-sm text-slate-500">{children}</p>
export const Header = ({ title, children }) => (
  <header className="flex flex-wrap items-center justify-between gap-3"><h1 className="text-2xl font-semibold">{title}</h1>{children}</header>
)
export const Fields = ({ items }) => (
  <dl className="grid gap-3 text-sm sm:grid-cols-2">
    {items.filter(([, v]) => v).map(([k, v]) => (
      <div key={k}><dt className="text-slate-500">{k}</dt><dd className="break-words">{v}</dd></div>
    ))}
  </dl>
)
