import React, { useEffect, useRef, useState } from 'react'
import {
  Send, Paperclip, ShieldCheck, CheckCircle2, XCircle, Loader2, Sparkles, Mail, BarChart3
} from 'lucide-react'
import api, { formatApiError, formatINR } from '../services/api'
import AgentGraphCanvas from '../components/AgentGraphCanvas'
import StatusBadge from '../components/StatusBadge'
import { ErrorAlert, SuccessAlert } from '../components/ErrorAlert'

const DEMO_PROMPT =
  'Analyze my sales report, identify the top-performing products, prepare a business summary, and draft an email for management.'

export default function AgentWorkspacePage() {
  const [instruction, setInstruction] = useState(DEMO_PROMPT)
  const [recipientEmail, setRecipientEmail] = useState('management@company.com')
  const [documents, setDocuments] = useState([])
  const [selectedDocId, setSelectedDocId] = useState('')
  const [activeRun, setActiveRun] = useState(null)
  const [submitting, setSubmitting] = useState(false)
  const [error, setError] = useState('')
  const [success, setSuccess] = useState('')
  const [approvalForm, setApprovalForm] = useState({ subject: '', body: '', recipient: '', note: '' })
  const pollRef = useRef(null)

  useEffect(() => {
    api.get('/documents').then((res) => {
      setDocuments(res.data)
      if (res.data.length > 0) setSelectedDocId(res.data[0].id)
    }).catch(() => {})
    return () => clearInterval(pollRef.current)
  }, [])

  const hydrateApprovalForm = (runData) => {
    const prev = runData?.approval?.payload_preview
    if (prev) {
      setApprovalForm({
        subject: prev.email_subject || '',
        body: prev.email_body || '',
        recipient: prev.recipient || recipientEmail,
        note: ''
      })
    }
  }

  const startPolling = (runId) => {
    clearInterval(pollRef.current)
    const tick = async () => {
      try {
        const { data } = await api.get(`/workflows/runs/${runId}`)
        setActiveRun(data)
        if (['awaiting_approval', 'completed', 'failed', 'rejected'].includes(data.status)) {
          clearInterval(pollRef.current)
          if (data.status === 'awaiting_approval') hydrateApprovalForm(data)
        }
      } catch (err) {
        setError(formatApiError(err))
        clearInterval(pollRef.current)
      }
    }
    tick()
    pollRef.current = setInterval(tick, 1800)
  }

  const handleRun = async (e) => {
    e.preventDefault()
    setError('')
    setSuccess('')
    setSubmitting(true)
    try {
      const { data } = await api.post('/workflows/run', {
        instruction,
        document_id: selectedDocId || null,
        recipient_email: recipientEmail
      })
      startPolling(data.run_id)
    } catch (err) {
      setError(formatApiError(err))
    } finally {
      setSubmitting(false)
    }
  }

  const handleDecision = async (decision) => {
    if (!activeRun?.approval?.id) return
    setError('')
    setSuccess('')
    try {
      await api.post(`/approvals/${activeRun.approval.id}/decide`, {
        decision,
        reviewer_note: approvalForm.note || undefined,
        recipient_override: approvalForm.recipient || undefined,
        edited_subject: approvalForm.subject || undefined,
        edited_body: approvalForm.body || undefined
      })
      setSuccess(
        decision === 'approved'
          ? 'Approved! Execution Agent finalized the report and processed the email action.'
          : 'Output rejected safely. No external email or action was executed.'
      )
      startPolling(activeRun.id)
    } catch (err) {
      setError(formatApiError(err))
    }
  }

  const completedAgents = (activeRun?.logs || [])
    .filter((l) => l.level === 'SUCCESS')
    .map((l) => l.agent_name)

  const analysis = activeRun?.state_snapshot?.data_analysis_result
  const comm = activeRun?.state_snapshot?.communication_output

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold tracking-tight flex items-center gap-2">
          <Sparkles className="h-6 w-6 text-indigo-500" /> AI Agent Workspace
        </h1>
        <p className="text-sm text-slate-500 dark:text-slate-400">
          Issue a natural-language business objective. Watch all 7 specialized Gemini + LangGraph agents collaborate live.
        </p>
      </div>

      <ErrorAlert message={error} />
      <SuccessAlert message={success} />

      <form onSubmit={handleRun} className="card-surface p-6 space-y-4">
        <div>
          <label className="block text-xs font-semibold mb-1.5">Business Instruction</label>
          <textarea
            className="input-field min-h-[88px]"
            required
            value={instruction}
            onChange={(e) => setInstruction(e.target.value)}
            placeholder="Describe the end-to-end business workflow to automate..."
          />
        </div>
        <div className="grid sm:grid-cols-2 gap-4">
          <div>
            <label className="block text-xs font-semibold mb-1.5 flex items-center gap-1.5">
              <Paperclip className="h-3.5 w-3.5" /> Attached Data / Document
            </label>
            <select className="input-field" value={selectedDocId} onChange={(e) => setSelectedDocId(e.target.value)}>
              <option value="">No file attached</option>
              {documents.map((d) => (
                <option key={d.id} value={d.id}>{d.filename} ({d.file_type.toUpperCase()}{d.row_count ? ` · ${d.row_count} rows` : ''})</option>
              ))}
            </select>
          </div>
          <div>
            <label className="block text-xs font-semibold mb-1.5 flex items-center gap-1.5">
              <Mail className="h-3.5 w-3.5" /> Management Recipient Email
            </label>
            <input className="input-field" type="email" required value={recipientEmail} onChange={(e) => setRecipientEmail(e.target.value)} />
          </div>
        </div>
        <div className="flex items-center justify-between pt-1">
          <span className="text-[11px] text-slate-500">All external emails strictly require Human-in-the-Loop approval before Execution runs.</span>
          <button type="submit" disabled={submitting} className="btn-primary">
            {submitting ? <Loader2 className="h-4 w-4 animate-spin" /> : <Send className="h-4 w-4" />}
            Run Multi-Agent Workflow
          </button>
        </div>
      </form>

      {/* Live 8-Step Visual Pipeline */}
      <div className="card-surface p-6 space-y-4">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3">
            <h2 className="font-bold text-sm">Live 8-Step Execution Graph</h2>
            {activeRun && <StatusBadge status={activeRun.status} />}
          </div>
          {activeRun && <span className="text-xs font-semibold text-indigo-500">{activeRun.progress_pct}% Complete</span>}
        </div>
        <AgentGraphCanvas
          currentAgent={activeRun?.current_agent}
          runStatus={activeRun?.status}
          completedAgents={completedAgents}
        />
        {activeRun?.error_message && <ErrorAlert message={activeRun.error_message} />}
      </div>

      {/* HITL Approval Gate */}
      {activeRun?.status === 'awaiting_approval' && activeRun?.approval && (
        <div className="rounded-2xl border-2 border-amber-500/50 bg-amber-500/5 p-6 space-y-4">
          <div className="flex items-center gap-2 text-amber-600 dark:text-amber-400 font-bold">
            <ShieldCheck className="h-5 w-5" /> Step 7: Human-in-the-Loop Review & Approval Required
          </div>
          <p className="text-sm text-slate-600 dark:text-slate-300">{activeRun.approval.summary}</p>
          <div className="grid sm:grid-cols-2 gap-4">
            <div>
              <label className="block text-xs font-semibold mb-1">Recipient Email</label>
              <input className="input-field" value={approvalForm.recipient} onChange={(e) => setApprovalForm({ ...approvalForm, recipient: e.target.value })} />
            </div>
            <div>
              <label className="block text-xs font-semibold mb-1">Email Subject</label>
              <input className="input-field" value={approvalForm.subject} onChange={(e) => setApprovalForm({ ...approvalForm, subject: e.target.value })} />
            </div>
          </div>
          <div>
            <label className="block text-xs font-semibold mb-1">Drafted Email Body (Editable before approval)</label>
            <textarea className="input-field min-h-[160px] font-mono text-xs" value={approvalForm.body} onChange={(e) => setApprovalForm({ ...approvalForm, body: e.target.value })} />
          </div>
          <div>
            <label className="block text-xs font-semibold mb-1">Reviewer Note (Logged in Audit Trail)</label>
            <input className="input-field" placeholder="Approved for leadership review..." value={approvalForm.note} onChange={(e) => setApprovalForm({ ...approvalForm, note: e.target.value })} />
          </div>
          <div className="flex flex-wrap gap-3">
            <button onClick={() => handleDecision('approved')} className="btn-primary bg-emerald-600 hover:bg-emerald-500">
              <CheckCircle2 className="h-4 w-4" /> Approve & Execute Step 8
            </button>
            <button onClick={() => handleDecision('rejected')} className="btn-secondary text-rose-500 border-rose-500/40 hover:bg-rose-500/10">
              <XCircle className="h-4 w-4" /> Reject Safely
            </button>
          </div>
        </div>
      )}

      {/* Results & Live Logs Grid */}
      {activeRun && (
        <div className="grid lg:grid-cols-2 gap-5">
          <div className="card-surface p-5 space-y-3">
            <h3 className="font-semibold text-sm flex items-center gap-2"><BarChart3 className="h-4 w-4 text-indigo-500" /> Agent Output Snapshot</h3>
            {analysis?.kpis?.total_revenue && (
              <div className="grid grid-cols-3 gap-2">
                <div className="rounded-xl bg-slate-100 dark:bg-slate-800 p-3">
                  <div className="text-[10px] text-slate-500">Net Revenue</div>
                  <div className="font-bold text-sm">{formatINR(analysis.kpis.total_revenue)}</div>
                </div>
                <div className="rounded-xl bg-slate-100 dark:bg-slate-800 p-3">
                  <div className="text-[10px] text-slate-500">Net Profit</div>
                  <div className="font-bold text-sm">{formatINR(analysis.kpis.total_profit)}</div>
                </div>
                <div className="rounded-xl bg-slate-100 dark:bg-slate-800 p-3">
                  <div className="text-[10px] text-slate-500">Margin</div>
                  <div className="font-bold text-sm">{analysis.kpis.profit_margin_pct ?? 0}%</div>
                </div>
              </div>
            )}
            {comm?.executive_summary ? (
              <div className="text-sm text-slate-700 dark:text-slate-300 space-y-2">
                <div className="font-semibold">{comm.report_title}</div>
                <p className="whitespace-pre-wrap leading-relaxed">{comm.executive_summary}</p>
              </div>
            ) : (
              <p className="text-xs text-slate-500">Waiting for Communication Agent to finish generating executive summary...</p>
            )}
          </div>

          <div className="card-surface p-5 space-y-3">
            <h3 className="font-semibold text-sm">Transparent Execution Logs</h3>
            <div className="max-h-80 overflow-y-auto space-y-2 pr-1">
              {(activeRun.logs || []).map((l) => (
                <div key={l.id} className="rounded-lg border border-slate-200 dark:border-slate-800 p-2.5 text-xs">
                  <div className="flex items-center justify-between mb-1">
                    <span className="font-bold capitalize text-indigo-500">{l.agent_name.replace('_', ' ')}</span>
                    <span className="text-[10px] text-slate-400">Step {l.step_number} · {l.level}</span>
                  </div>
                  <p className="text-slate-700 dark:text-slate-300">{l.message}</p>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
