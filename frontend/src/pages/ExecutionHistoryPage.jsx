import React, { useEffect, useState } from 'react'
import api, { formatApiError } from '../services/api'
import StatusBadge from '../components/StatusBadge'
import { ErrorAlert } from '../components/ErrorAlert'

export default function ExecutionHistoryPage() {
  const [runs, setRuns] = useState([])
  const [detail, setDetail] = useState(null)
  const [error, setError] = useState('')

  useEffect(() => {
    api.get('/workflows/runs')
      .then((res) => setRuns(res.data))
      .catch((err) => setError(formatApiError(err)))
  }, [])

  const inspectRun = async (id) => {
    try {
      const { data } = await api.get(`/workflows/runs/${id}`)
      setDetail(data)
    } catch (err) {
      setError(formatApiError(err))
    }
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold tracking-tight">Execution History</h1>
        <p className="text-sm text-slate-500 dark:text-slate-400">Drill into every multi-agent run, checkpoint log, latency figure, and HITL decision.</p>
      </div>
      <ErrorAlert message={error} />

      <div className="grid lg:grid-cols-5 gap-5">
        <div className="lg:col-span-2 card-surface p-4 space-y-2.5 max-h-[600px] overflow-y-auto">
          {runs.map((r) => (
            <button
              key={r.id}
              onClick={() => inspectRun(r.id)}
              className={`w-full text-left rounded-xl border p-3.5 transition ${detail?.id === r.id ? 'border-indigo-500 bg-indigo-500/5' : 'border-slate-200 dark:border-slate-800 hover:bg-slate-50 dark:hover:bg-slate-800/50'}`}
            >
              <div className="flex items-center justify-between gap-2 mb-1.5">
                <StatusBadge status={r.status} />
                <span className="text-[10px] text-slate-500">{r.total_duration_ms ? `${(r.total_duration_ms / 1000).toFixed(1)}s` : '—'}</span>
              </div>
              <div className="text-xs font-medium line-clamp-2">{r.user_instruction}</div>
              <div className="text-[10px] text-slate-500 mt-1">{new Date(r.started_at).toLocaleString()}</div>
            </button>
          ))}
          {runs.length === 0 && <p className="text-xs text-slate-500 text-center py-8">No historical workflow runs yet.</p>}
        </div>

        <div className="lg:col-span-3 card-surface p-5 space-y-4">
          {detail ? (
            <>
              <div className="flex items-start justify-between gap-3 border-b border-slate-200 dark:border-slate-800 pb-3">
                <div>
                  <h3 className="font-bold text-sm">{detail.user_instruction}</h3>
                  <div className="text-xs text-slate-500 mt-1">Run ID: {detail.id}</div>
                </div>
                <StatusBadge status={detail.status} />
              </div>
              {detail.error_message && <ErrorAlert message={detail.error_message} />}
              <div className="space-y-2 max-h-[430px] overflow-y-auto pr-1">
                {(detail.logs || []).map((l) => (
                  <div key={l.id} className="rounded-xl border border-slate-200 dark:border-slate-800 p-3 text-xs">
                    <div className="flex items-center justify-between mb-1">
                      <span className="font-bold capitalize text-indigo-500">{l.agent_name.replace('_', ' ')}</span>
                      <span className="text-[10px] text-slate-400">Step {l.step_number} · {l.level} · {new Date(l.created_at).toLocaleTimeString()}</span>
                    </div>
                    <p className="text-slate-700 dark:text-slate-300">{l.message}</p>
                  </div>
                ))}
              </div>
            </>
          ) : (
            <div className="py-20 text-center text-sm text-slate-500">Select a run on the left to inspect its complete audit logs.</div>
          )}
        </div>
      </div>
    </div>
  )
}
