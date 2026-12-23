import React, { useEffect, useState } from 'react'
import { Plus, Trash2 } from 'lucide-react'
import api, { formatApiError } from '../services/api'
import StatusBadge from '../components/StatusBadge'
import { ErrorAlert } from '../components/ErrorAlert'

export default function TasksPage() {
  const [tasks, setTasks] = useState([])
  const [filterStatus, setFilterStatus] = useState('')
  const [form, setForm] = useState({ title: '', agent_name: 'research', priority: 'medium', description: '' })
  const [error, setError] = useState('')

  const load = async (status = filterStatus) => {
    try {
      const { data } = await api.get('/tasks', { params: status ? { status } : {} })
      setTasks(data)
    } catch (err) {
      setError(formatApiError(err))
    }
  }

  useEffect(() => { load(filterStatus) }, [filterStatus])

  const createTask = async (e) => {
    e.preventDefault()
    setError('')
    try {
      await api.post('/tasks', form)
      setForm({ title: '', agent_name: 'research', priority: 'medium', description: '' })
      load(filterStatus)
    } catch (err) {
      setError(formatApiError(err))
    }
  }

  const updateStatus = async (id, status) => {
    try {
      await api.patch(`/tasks/${id}`, { status })
      load(filterStatus)
    } catch (err) {
      setError(formatApiError(err))
    }
  }

  const removeTask = async (id) => {
    try {
      await api.delete(`/tasks/${id}`)
      load(filterStatus)
    } catch (err) {
      setError(formatApiError(err))
    }
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold tracking-tight">Task Management</h1>
          <p className="text-sm text-slate-500 dark:text-slate-400">Track autonomous agent subtasks and manually queued operational work.</p>
        </div>
        <select className="input-field w-44" value={filterStatus} onChange={(e) => setFilterStatus(e.target.value)}>
          <option value="">All Statuses</option>
          <option value="pending">Pending</option>
          <option value="in_progress">In Progress</option>
          <option value="completed">Completed</option>
          <option value="failed">Failed</option>
        </select>
      </div>

      <ErrorAlert message={error} />

      <form onSubmit={createTask} className="card-surface p-5 grid sm:grid-cols-4 gap-3 items-end">
        <div className="sm:col-span-2">
          <label className="block text-xs font-semibold mb-1">Task Title</label>
          <input className="input-field" required placeholder="Audit Q4 West Region discount anomaly" value={form.title} onChange={(e) => setForm({ ...form, title: e.target.value })} />
        </div>
        <div>
          <label className="block text-xs font-semibold mb-1">Assigned Agent</label>
          <select className="input-field" value={form.agent_name} onChange={(e) => setForm({ ...form, agent_name: e.target.value })}>
            <option value="orchestrator">Orchestrator</option>
            <option value="research">Research</option>
            <option value="data_analysis">Data Analysis</option>
            <option value="planning">Planning</option>
            <option value="communication">Communication</option>
            <option value="monitoring">Monitoring</option>
            <option value="execution">Execution</option>
          </select>
        </div>
        <button type="submit" className="btn-primary h-[42px]"><Plus className="h-4 w-4" /> Add Task</button>
      </form>

      <div className="card-surface p-5 overflow-x-auto">
        {tasks.length > 0 ? (
          <table className="w-full text-sm">
            <thead className="text-left text-xs text-slate-500 border-b border-slate-200 dark:border-slate-800">
              <tr>
                <th className="pb-2.5 pr-4">Task</th>
                <th className="pb-2.5 pr-4">Agent</th>
                <th className="pb-2.5 pr-4">Priority</th>
                <th className="pb-2.5 pr-4">Status</th>
                <th className="pb-2.5 pr-4">Duration</th>
                <th className="pb-2.5 text-right">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-200 dark:divide-slate-800">
              {tasks.map((t) => (
                <tr key={t.id}>
                  <td className="py-3 pr-4">
                    <div className="font-medium">{t.title}</div>
                    {t.description && <div className="text-xs text-slate-500 max-w-md truncate">{t.description}</div>}
                  </td>
                  <td className="py-3 pr-4 text-xs capitalize font-medium text-indigo-500">{t.agent_name.replace('_', ' ')}</td>
                  <td className="py-3 pr-4 text-xs capitalize">{t.priority}</td>
                  <td className="py-3 pr-4"><StatusBadge status={t.status} /></td>
                  <td className="py-3 pr-4 text-xs text-slate-500">{t.duration_ms ? `${(t.duration_ms / 1000).toFixed(2)}s` : '—'}</td>
                  <td className="py-3 text-right flex items-center justify-end gap-2">
                    <select className="rounded-lg border border-slate-300 dark:border-slate-700 bg-transparent text-xs py-1 px-2" value={t.status} onChange={(e) => updateStatus(t.id, e.target.value)}>
                      <option value="pending">Pending</option>
                      <option value="in_progress">In Progress</option>
                      <option value="completed">Completed</option>
                      <option value="failed">Failed</option>
                    </select>
                    <button onClick={() => removeTask(t.id)} className="text-slate-400 hover:text-rose-500 p-1"><Trash2 className="h-4 w-4" /></button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        ) : (
          <div className="py-10 text-center text-sm text-slate-500">No tasks recorded yet. Create one above or run a multi-agent workflow.</div>
        )}
      </div>
    </div>
  )
}
