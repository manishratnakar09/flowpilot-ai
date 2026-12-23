import React, { useEffect, useState } from 'react'
import { Upload, Trash2, BarChart3, FileText } from 'lucide-react'
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer } from 'recharts'
import api, { formatApiError, formatINR } from '../services/api'
import { ErrorAlert, SuccessAlert } from '../components/ErrorAlert'

export default function DocumentsPage() {
  const [docs, setDocs] = useState([])
  const [uploading, setUploading] = useState(false)
  const [analysis, setAnalysis] = useState(null)
  const [selectedDoc, setSelectedDoc] = useState(null)
  const [error, setError] = useState('')
  const [success, setSuccess] = useState('')

  const load = async () => {
    try {
      const { data } = await api.get('/documents')
      setDocs(data)
    } catch (err) {
      setError(formatApiError(err))
    }
  }

  useEffect(() => { load() }, [])

  const handleUpload = async (e) => {
    const file = e.target.files?.[0]
    if (!file) return
    setUploading(true)
    setError('')
    setSuccess('')
    const fd = new FormData()
    fd.append('file', file)
    try {
      const { data } = await api.post('/documents/upload', fd, {
        headers: { 'Content-Type': 'multipart/form-data' }
      })
      setSuccess(`Uploaded and indexed "${data.filename}" (${data.file_type.toUpperCase()}).`)
      load()
    } catch (err) {
      setError(formatApiError(err))
    } finally {
      setUploading(false)
      e.target.value = ''
    }
  }

  const runPreview = async (doc) => {
    setError('')
    setSelectedDoc(doc)
    setAnalysis(null)
    if (!['csv', 'xlsx'].includes(doc.file_type)) return
    try {
      const { data } = await api.get(`/documents/${doc.id}/analyze`)
      setAnalysis(data)
    } catch (err) {
      setError(formatApiError(err))
    }
  }

  const removeDoc = async (id) => {
    try {
      await api.delete(`/documents/${id}`)
      if (selectedDoc?.id === id) { setSelectedDoc(null); setAnalysis(null) }
      load()
    } catch (err) {
      setError(formatApiError(err))
    }
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold tracking-tight">Document & Data Intelligence</h1>
          <p className="text-sm text-slate-500 dark:text-slate-400">Upload CSV, Excel (.xlsx), PDF, DOCX, or TXT files for instant Pandas profiling and agent grounding.</p>
        </div>
        <label className="btn-primary cursor-pointer text-xs">
          <Upload className="h-4 w-4" />
          {uploading ? 'Processing...' : 'Upload File'}
          <input type="file" accept=".csv,.xlsx,.pdf,.docx,.txt,.md" className="hidden" onChange={handleUpload} disabled={uploading} />
        </label>
      </div>

      <ErrorAlert message={error} />
      <SuccessAlert message={success} />

      <div className="grid lg:grid-cols-3 gap-5">
        <div className="card-surface p-5 space-y-3">
          <h3 className="font-semibold text-sm">Uploaded Files ({docs.length})</h3>
          {docs.map((d) => (
            <div key={d.id} className={`rounded-xl border p-3.5 transition ${selectedDoc?.id === d.id ? 'border-indigo-500 bg-indigo-500/5' : 'border-slate-200 dark:border-slate-800'}`}>
              <div className="flex items-start justify-between gap-2">
                <div className="min-w-0">
                  <div className="font-semibold text-xs truncate flex items-center gap-1.5">
                    <FileText className="h-3.5 w-3.5 text-indigo-500 shrink-0" /> {d.filename}
                  </div>
                  <div className="text-[11px] text-slate-500 mt-1">
                    {d.file_type.toUpperCase()} · {(d.size_bytes / 1024).toFixed(1)} KB {d.row_count ? `· ${d.row_count} rows` : ''}
                  </div>
                </div>
                <button onClick={() => removeDoc(d.id)} className="text-slate-400 hover:text-rose-500"><Trash2 className="h-3.5 w-3.5" /></button>
              </div>
              <button onClick={() => runPreview(d)} className="mt-2.5 text-[11px] font-semibold text-indigo-500 hover:underline flex items-center gap-1">
                <BarChart3 className="h-3 w-3" /> {['csv', 'xlsx'].includes(d.file_type) ? 'Run Pandas Analysis' : 'Inspect Extract'}
              </button>
            </div>
          ))}
          {docs.length === 0 && (
            <p className="text-xs text-slate-500 py-6 text-center">No files uploaded yet. Try uploading <code>sample_data/q4_2026_sales_report.csv</code>.</p>
          )}
        </div>

        <div className="lg:col-span-2 card-surface p-5 space-y-4">
          <h3 className="font-semibold text-sm">
            {selectedDoc ? `Analysis Preview: ${selectedDoc.filename}` : 'Select a file to inspect'}
          </h3>
          {analysis ? (
            <div className="space-y-5">
              <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
                <div className="rounded-xl bg-slate-100 dark:bg-slate-800 p-3">
                  <div className="text-[10px] text-slate-500">Net Revenue</div>
                  <div className="font-bold text-sm">{formatINR(analysis.kpis?.total_revenue)}</div>
                </div>
                <div className="rounded-xl bg-slate-100 dark:bg-slate-800 p-3">
                  <div className="text-[10px] text-slate-500">Net Profit</div>
                  <div className="font-bold text-sm">{formatINR(analysis.kpis?.total_profit)}</div>
                </div>
                <div className="rounded-xl bg-slate-100 dark:bg-slate-800 p-3">
                  <div className="text-[10px] text-slate-500">Profit Margin</div>
                  <div className="font-bold text-sm">{analysis.kpis?.profit_margin_pct ?? 0}%</div>
                </div>
                <div className="rounded-xl bg-slate-100 dark:bg-slate-800 p-3">
                  <div className="text-[10px] text-slate-500">Units Sold</div>
                  <div className="font-bold text-sm">{analysis.kpis?.total_units_sold ?? 0}</div>
                </div>
              </div>

              {analysis.top_products?.length > 0 && (
                <div>
                  <h4 className="text-xs font-semibold mb-2">Top-Performing Products (Verified Pandas Output)</h4>
                  <div className="h-60">
                    <ResponsiveContainer width="100%" height="100%">
                      <BarChart data={analysis.top_products.slice(0, 6)} layout="vertical" margin={{ left: 20 }}>
                        <XAxis type="number" tick={{ fontSize: 10 }} />
                        <YAxis dataKey="product" type="category" width={145} tick={{ fontSize: 10 }} />
                        <Tooltip formatter={(val) => formatINR(val)} />
                        <Bar dataKey="revenue" fill="#6366f1" radius={[0, 6, 6, 0]} />
                      </BarChart>
                    </ResponsiveContainer>
                  </div>
                </div>
              )}

              {analysis.anomalies?.length > 0 && (
                <div className="rounded-xl border border-amber-500/30 bg-amber-500/10 p-3.5 text-xs space-y-1">
                  <div className="font-semibold text-amber-600 dark:text-amber-400">Detected Anomalies & Data Quality Notes</div>
                  <ul className="list-disc pl-4 space-y-0.5 text-slate-700 dark:text-slate-300">
                    {analysis.anomalies.map((a, i) => <li key={i}>{a}</li>)}
                  </ul>
                </div>
              )}
            </div>
          ) : selectedDoc ? (
            <pre className="text-xs bg-slate-100 dark:bg-slate-950 p-4 rounded-xl overflow-x-auto max-h-96 whitespace-pre-wrap">
              {selectedDoc.extracted_preview}
            </pre>
          ) : (
            <p className="text-sm text-slate-500 py-14 text-center">Upload a CSV or Excel sales report to see real-time revenue KPIs, top products, and anomalies.</p>
          )}
        </div>
      </div>
    </div>
  )
}
