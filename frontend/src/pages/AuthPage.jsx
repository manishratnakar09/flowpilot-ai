import React, { useState } from 'react'
import { useNavigate, useSearchParams, Link } from 'react-router-dom'
import { Zap, ShieldCheck } from 'lucide-react'
import { useAuth } from '../context/AuthContext'
import { formatApiError } from '../services/api'
import { ErrorAlert } from '../components/ErrorAlert'

export default function AuthPage() {
  const [params] = useSearchParams()
  const [mode, setMode] = useState(params.get('mode') === 'register' ? 'register' : 'login')
  const [form, setForm] = useState({ full_name: '', email: '', password: '', organization: '', role: 'analyst' })
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)
  const { login, register } = useAuth()
  const navigate = useNavigate()

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError('')
    setBusy(true)
    try {
      if (mode === 'login') {
        await login(form.email, form.password)
      } else {
        await register(form)
      }
      navigate('/dashboard')
    } catch (err) {
      setError(formatApiError(err))
    } finally {
      setBusy(false)
    }
  }

  return (
    <div className="min-h-screen flex items-center justify-center p-4 bg-slate-50 dark:bg-slate-950">
      <div className="w-full max-w-md card-surface p-8">
        <Link to="/" className="flex items-center gap-2.5 mb-6 justify-center">
          <div className="h-10 w-10 rounded-xl bg-gradient-to-br from-indigo-500 to-cyan-500 flex items-center justify-center text-white">
            <Zap className="h-5 w-5" />
          </div>
          <div>
            <div className="font-extrabold text-lg leading-none">FlowPilot AI</div>
            <div className="text-[10px] text-indigo-500 font-semibold uppercase tracking-wider mt-0.5">Enterprise Access</div>
          </div>
        </Link>

        <div className="grid grid-cols-2 rounded-xl bg-slate-100 dark:bg-slate-800 p-1 mb-6">
          <button
            type="button"
            onClick={() => { setMode('login'); setError('') }}
            className={`py-2 text-xs font-semibold rounded-lg transition ${mode === 'login' ? 'bg-white dark:bg-slate-900 shadow' : 'text-slate-500'}`}
          >
            Sign In
          </button>
          <button
            type="button"
            onClick={() => { setMode('register'); setError('') }}
            className={`py-2 text-xs font-semibold rounded-lg transition ${mode === 'register' ? 'bg-white dark:bg-slate-900 shadow' : 'text-slate-500'}`}
          >
            Create Account
          </button>
        </div>

        <ErrorAlert message={error} />

        <form onSubmit={handleSubmit} className="space-y-4 mt-4">
          {mode === 'register' && (
            <>
              <div>
                <label className="block text-xs font-semibold mb-1.5">Full Name</label>
                <input className="input-field" required placeholder="Aarav Sharma" value={form.full_name} onChange={(e) => setForm({ ...form, full_name: e.target.value })} />
              </div>
              <div>
                <label className="block text-xs font-semibold mb-1.5">Organization (Optional)</label>
                <input className="input-field" placeholder="Acme Innovations Pvt. Ltd." value={form.organization} onChange={(e) => setForm({ ...form, organization: e.target.value })} />
              </div>
            </>
          )}
          <div>
            <label className="block text-xs font-semibold mb-1.5">Work Email</label>
            <input className="input-field" type="email" required placeholder="name@company.com" value={form.email} onChange={(e) => setForm({ ...form, email: e.target.value })} />
          </div>
          <div>
            <label className="block text-xs font-semibold mb-1.5">Password</label>
            <input className="input-field" type="password" required minLength={8} placeholder="Min. 8 characters" value={form.password} onChange={(e) => setForm({ ...form, password: e.target.value })} />
          </div>
          {mode === 'register' && (
            <div>
              <label className="block text-xs font-semibold mb-1.5">Workspace Role</label>
              <select className="input-field" value={form.role} onChange={(e) => setForm({ ...form, role: e.target.value })}>
                <option value="analyst">Analyst (Run workflows, upload data)</option>
                <option value="manager">Manager (Approve HITL actions)</option>
              </select>
              <p className="text-[11px] text-slate-500 mt-1">First registered account is automatically provisioned as Admin.</p>
            </div>
          )}

          <button type="submit" disabled={busy} className="btn-primary w-full mt-2">
            {busy ? 'Authenticating...' : mode === 'login' ? 'Sign In to FlowPilot' : 'Create Workspace Account'}
          </button>
        </form>

        <div className="mt-5 flex items-center justify-center gap-1.5 text-[11px] text-slate-500">
          <ShieldCheck className="h-3.5 w-3.5 text-emerald-500" />
          Protected with bcrypt hashing, JWT auth & RBAC audit logging
        </div>
      </div>
    </div>
  )
}
