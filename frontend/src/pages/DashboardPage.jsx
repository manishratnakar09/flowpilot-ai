import React, { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import {
  BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, PieChart, Pie, Cell
} from 'recharts'
import {
  Activity, CheckCircle2, ShieldAlert, FileSpreadsheet, Play, ArrowRight, RefreshCw
} from 'lucide-react'
import api, { formatApiError } from '../services/api'
import StatusBadge from '../components/StatusBadge'
import { ErrorAlert } from '../components/ErrorAlert'

const COLORS = ['#6366f1', '#10b981', '#f59e0b', '#06b6d4', '#f43f5e', '#8b5cf6']

export default function DashboardPage() {
  const [overview, setOverview] = useState(null)
  const [runs, setRuns] = useState([])
  const [health, setHealth] = useState(null)
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(true)

  const load = async () => {
    setLoading(true)
    setError('')
    try {
      const [ovRes, runsRes, hRes] = await Promise.all([
        api.get('/analytics/overview'),
        api.get('/workflows/runs'),
        api.get('/health')
      ])
      setOverview(ovRes.data)
      setRuns(runsRes.data.slice(0, 6))
      setHealth(hRes.data)
    } catch (err) {
      setError(formatApiError(err))
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => { load() }, [])

  const kpis = overview?.kpis || {}

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold tracking-tight">Command Dashboard</h1>
          <p className="text-sm text-slate-500 dark:text-slate-400">Real-time multi-agent performance, approvals, and workflow telemetry.</p>
        </div>
        <div className="flex items-center gap-2.5">
          <button onClick={load} className="btn-secondary text-xs py-2"><RefreshCw className="h-3.5 w-3.5" /> Refresh</button>
          <Link to="/workspace" className="btn-primary text-xs py-2"><Play className="h-3.5 w-3.5" /> New Agent Run</Link>
        </div>
      </div>

      {health && !health.gemini_configured && (
        <div className="rounded-xl border border-amber-500/40 bg-amber-500/10 p-4 text-sm text-amber-700 dark:text-amber-300">
          <strong>Gemini API Key Required:</strong> Backend is running cleanly, and CSV/Excel Pandas analytics work right now, but live LangGraph multi-agent runs require setting <code>GEMINI_API_KEY</code> in your <code>.env</code> file (no mock AI responses are used).
        </div>
      )}

      <ErrorAlert message={error} />

      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        {[
          { label: 'Total Workflow Runs', value: kpis.total_runs ?? 0, icon: Activity, color: 'text-indigo-500 bg-indigo-500/10' },
          { label: 'Completed Successfully', value: `${kpis.completed_runs ?? 0} (${kpis.success_rate_pct ?? 0}%)`, icon: CheckCircle2, color: 'text-emerald-500 bg-emerald-500/10' },
          { label: 'Pending HITL Approvals', value: kpis.pending_approvals ?? 0, icon: ShieldAlert, color: 'text-amber-500 bg-amber-500/10' },
          { label: 'Uploaded Datasets', value: kpis.total_documents ?? 0, icon: FileSpreadsheet, color: 'text-cyan-500 bg-cyan-500/10' }
        ].map(({ label, value, icon: Icon, color }) => (
          <div key={label} className="card-surface p-5">
            <div className={`h-9 w-9 rounded-xl ${color} flex items-center justify-center mb-3`}>
              <Icon className="h-4 w-4" />
            </div>
            <div className="text-2xl font-extrabold">{loading ? '—' : value}</div>
            <div className="text-xs text-slate-500 dark:text-slate-400 mt-1">{label}</div>
          </div>
        ))}
      </div>

      <div className="grid lg:grid-cols-2 gap-5">
        <div className="card-surface p-5">
          <h3 className="font-semibold text-sm mb-4">Agent Task Executions</h3>
          {overview?.agent_metrics?.length > 0 ? (
            <div className="h-64">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={overview.agent_metrics}>
                  <XAxis dataKey="agent" tick={{ fontSize: 11 }} />
                  <YAxis allowDecimals={false} tick={{ fontSize: 11 }} />
                  <Tooltip />
                  <Bar dataKey="tasks" fill="#6366f1" radius={[6, 6, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          ) : (
            <div className="h-64 flex flex-col items-center justify-center text-sm text-slate-500">
              No agent executions yet. Run your first workflow in the AI Agent Workspace.
            </div>
          )}
        </div>

        <div className="card-surface p-5">
          <h3 className="font-semibold text-sm mb-4">Workflow Run Status Distribution</h3>
          {overview?.run_status_breakdown?.length > 0 ? (
            <div className="h-64">
              <ResponsiveContainer width="100%" height="100%">
                <PieChart>
                  <Pie data={overview.run_status_breakdown} dataKey="count" nameKey="status" cx="50%" cy="50%" outerRadius={85} label>
                    {overview.run_status_breakdown.map((_, i) => <Cell key={i} fill={COLORS[i % COLORS.length]} />)}
                  </Pie>
                  <Tooltip />
                </PieChart>
              </ResponsiveContainer>
            </div>
          ) : (
            <div className="h-64 flex items-center justify-center text-sm text-slate-500">No workflow run statuses recorded yet.</div>
          )}
        </div>
      </div>

      <div className="card-surface p-5">
        <div className="flex items-center justify-between mb-4">
          <h3 className="font-semibold text-sm">Recent Workflow Runs</h3>
          <Link to="/history" className="text-xs font-semibold text-indigo-500 flex items-center gap-1">View all <ArrowRight className="h-3.5 w-3.5" /></Link>
        </div>
        {runs.length > 0 ? (
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead className="text-left text-xs text-slate-500 border-b border-slate-200 dark:border-slate-800">
                <tr>
                  <th className="pb-2.5 pr-4">Instruction</th>
                  <th className="pb-2.5 pr-4">Status</th>
                  <th className="pb-2.5 pr-4">Current Stage</th>
                  <th className="pb-2.5 pr-4">Progress</th>
                  <th className="pb-2.5">Duration</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-200 dark:divide-slate-800">
                {runs.map((r) => (
                  <tr key={r.id}>
                    <td className="py-3 pr-4 max-w-md truncate font-medium">{r.user_instruction}</td>
                    <td className="py-3 pr-4"><StatusBadge status={r.status} /></td>
                    <td className="py-3 pr-4 text-xs capitalize text-slate-500">{(r.current_agent || '—').replace('_', ' ')}</td>
                    <td className="py-3 pr-4 text-xs">{r.progress_pct}%</td>
                    <td className="py-3 text-xs text-slate-500">{r.total_duration_ms ? `${(r.total_duration_ms / 1000).toFixed(1)}s` : '—'}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : (
          <div className="py-8 text-center text-sm text-slate-500">
            Ready to test the HACKZENTRA 2026 demo? Upload <code>sample_data/q4_2026_sales_report.csv</code> in Document Analysis, then run it from AI Agent Workspace.
          </div>
        )}
      </div>
    </div>
  )
}
