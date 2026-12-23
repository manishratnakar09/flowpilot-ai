import React, { useEffect, useState } from 'react'
import { ShieldCheck, Server } from 'lucide-react'
import api, { formatApiError } from '../services/api'
import { useAuth } from '../context/AuthContext'
import { useTheme } from '../context/ThemeContext'
import { ErrorAlert } from '../components/ErrorAlert'

export default function SettingsPage() {
  const { user } = useAuth()
  const { dark, toggleTheme } = useTheme()
  const [health, setHealth] = useState(null)
  const [auditLogs, setAuditLogs] = useState([])
  const [error, setError] = useState('')

  useEffect(() => {
    Promise.all([api.get('/health'), api.get('/admin/audit-logs')])
      .then(([h, a]) => { setHealth(h.data); setAuditLogs(a.data) })
      .catch((err) => setError(formatApiError(err)))
  }, [])

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold tracking-tight">Settings, Security & Audit Logs</h1>
        <p className="text-sm text-slate-500 dark:text-slate-400">Inspect system readiness, RBAC identity, theme preferences, and immutable audit trails.</p>
      </div>
      <ErrorAlert message={error} />

      <div className="grid md:grid-cols-2 gap-5">
        <div className="card-surface p-5 space-y-3">
          <h3 className="font-semibold text-sm flex items-center gap-2"><ShieldCheck className="h-4 w-4 text-emerald-500" /> Account & Access Control</h3>
          <div className="text-sm space-y-1.5">
            <div><span className="text-slate-500">Name:</span> <strong>{user?.full_name}</strong></div>
            <div><span className="text-slate-500">Email:</span> {user?.email}</div>
            <div><span className="text-slate-500">Role:</span> <span className="uppercase font-bold text-indigo-500 text-xs">{user?.role}</span></div>
            <div><span className="text-slate-500">Organization:</span> {user?.organization || '—'}</div>
          </div>
          <button onClick={toggleTheme} className="btn-secondary text-xs mt-2">
            Switch to {dark ? 'Light' : 'Dark'} Theme
          </button>
        </div>

        <div className="card-surface p-5 space-y-3">
          <h3 className="font-semibold text-sm flex items-center gap-2"><Server className="h-4 w-4 text-indigo-500" /> Backend & AI Service Status</h3>
          {health ? (
            <div className="text-xs space-y-2">
              <div className="flex justify-between"><span>Database Connected</span><strong className={health.database_connected ? 'text-emerald-500' : 'text-rose-500'}>{health.database_connected ? 'YES' : 'NO'}</strong></div>
              <div className="flex justify-between"><span>Gemini API Key Configured</span><strong className={health.gemini_configured ? 'text-emerald-500' : 'text-amber-500'}>{health.gemini_configured ? 'YES' : 'MISSING'}</strong></div>
              <div className="flex justify-between"><span>Active Gemini Model</span><strong>{health.gemini_model}</strong></div>
              <div className="flex justify-between"><span>External SMTP Dispatch</span><strong>{health.smtp_enabled ? 'Enabled (HITL Gated)' : 'Safe Log-Only Mode'}</strong></div>
              <div className="flex justify-between"><span>Environment</span><strong className="uppercase">{health.environment}</strong></div>
            </div>
          ) : (
            <p className="text-xs text-slate-500">Checking service health...</p>
          )}
        </div>
      </div>

      <div className="card-surface p-5">
        <h3 className="font-semibold text-sm mb-3">Recent Security Audit Trail</h3>
        <div className="overflow-x-auto">
          <table className="w-full text-xs">
            <thead className="text-left text-slate-500 border-b border-slate-200 dark:border-slate-800">
              <tr>
                <th className="pb-2 pr-4">Timestamp</th>
                <th className="pb-2 pr-4">Actor</th>
                <th className="pb-2 pr-4">Action</th>
                <th className="pb-2 pr-4">Resource</th>
                <th className="pb-2">IP Address</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-200 dark:divide-slate-800">
              {auditLogs.map((log) => (
                <tr key={log.id}>
                  <td className="py-2.5 pr-4 text-slate-500 whitespace-nowrap">{new Date(log.created_at).toLocaleString()}</td>
                  <td className="py-2.5 pr-4">{log.actor_email}</td>
                  <td className="py-2.5 pr-4 font-mono text-indigo-500">{log.action}</td>
                  <td className="py-2.5 pr-4">{log.resource_type}</td>
                  <td className="py-2.5 text-slate-500">{log.ip_address || '—'}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  )
}
