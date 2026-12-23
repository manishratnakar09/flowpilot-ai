import React from 'react'

const STYLES = {
  completed: 'bg-emerald-500/15 text-emerald-600 dark:text-emerald-400 border-emerald-500/30',
  approved: 'bg-emerald-500/15 text-emerald-600 dark:text-emerald-400 border-emerald-500/30',
  sent: 'bg-emerald-500/15 text-emerald-600 dark:text-emerald-400 border-emerald-500/30',
  running: 'bg-indigo-500/15 text-indigo-600 dark:text-indigo-400 border-indigo-500/30 animate-pulse',
  in_progress: 'bg-indigo-500/15 text-indigo-600 dark:text-indigo-400 border-indigo-500/30',
  queued: 'bg-sky-500/15 text-sky-600 dark:text-sky-400 border-sky-500/30',
  awaiting_approval: 'bg-amber-500/15 text-amber-600 dark:text-amber-400 border-amber-500/30',
  pending: 'bg-amber-500/15 text-amber-600 dark:text-amber-400 border-amber-500/30',
  smtp_disabled_logged: 'bg-cyan-500/15 text-cyan-600 dark:text-cyan-400 border-cyan-500/30',
  retrying: 'bg-orange-500/15 text-orange-600 dark:text-orange-400 border-orange-500/30',
  failed: 'bg-rose-500/15 text-rose-600 dark:text-rose-400 border-rose-500/30',
  rejected: 'bg-rose-500/15 text-rose-600 dark:text-rose-400 border-rose-500/30',
  draft: 'bg-slate-500/15 text-slate-600 dark:text-slate-300 border-slate-500/30'
}

export default function StatusBadge({ status }) {
  const key = (status || 'draft').toLowerCase()
  const cls = STYLES[key] || STYLES.draft
  const label = key.replace(/_/g, ' ')
  return (
    <span className={`inline-flex items-center rounded-full border px-2.5 py-0.5 text-xs font-semibold capitalize whitespace-nowrap ${cls}`}>
      {label}
    </span>
  )
}
