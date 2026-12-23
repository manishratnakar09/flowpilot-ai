import React, { useEffect, useState } from 'react'
import { Plus, Trash2, Save, ArrowRight, GripVertical } from 'lucide-react'
import api, { formatApiError } from '../services/api'
import { ErrorAlert, SuccessAlert } from '../components/ErrorAlert'

const PALETTE = [
  { type: 'orchestrator', label: 'Orchestrator Agent', color: 'border-indigo-500/40 bg-indigo-500/10' },
  { type: 'research', label: 'Research Agent', color: 'border-sky-500/40 bg-sky-500/10' },
  { type: 'data_analysis', label: 'Data Analysis Agent', color: 'border-cyan-500/40 bg-cyan-500/10' },
  { type: 'planning', label: 'Planning Agent', color: 'border-violet-500/40 bg-violet-500/10' },
  { type: 'communication', label: 'Communication Agent', color: 'border-emerald-500/40 bg-emerald-500/10' },
  { type: 'monitoring', label: 'Monitoring Agent', color: 'border-orange-500/40 bg-orange-500/10' },
  { type: 'human_approval', label: 'Human Approval Gate', color: 'border-amber-500/40 bg-amber-500/10' },
  { type: 'execution', label: 'Execution Agent', color: 'border-rose-500/40 bg-rose-500/10' }
]

export default function WorkflowBuilderPage() {
  const [savedWorkflows, setSavedWorkflows] = useState([])
  const [name, setName] = useState('Custom Multi-Agent Pipeline')
  const [description, setDescription] = useState('Drag agents from the palette or reorder steps visually.')
  const [nodes, setNodes] = useState([
    { id: 'n1', type: 'orchestrator', label: 'Orchestrator Agent' },
    { id: 'n2', type: 'research', label: 'Research Agent' },
    { id: 'n3', type: 'data_analysis', label: 'Data Analysis Agent' },
    { id: 'n4', type: 'communication', label: 'Communication Agent' },
    { id: 'n5', type: 'human_approval', label: 'Human Approval Gate' },
    { id: 'n6', type: 'execution', label: 'Execution Agent' }
  ])
  const [dragIdx, setDragIdx] = useState(null)
  const [error, setError] = useState('')
  const [success, setSuccess] = useState('')

  const loadSaved = async () => {
    try {
      const { data } = await api.get('/workflows/definitions')
      setSavedWorkflows(data)
    } catch (err) {
      setError(formatApiError(err))
    }
  }

  useEffect(() => { loadSaved() }, [])

  const addNodeFromPalette = (tpl) => {
    setNodes((prev) => [...prev, { id: `n${Date.now()}`, type: tpl.type, label: tpl.label }])
  }

  const removeNode = (idx) => {
    setNodes((prev) => prev.filter((_, i) => i !== idx))
  }

  const handleDropReorder = (targetIdx) => {
    if (dragIdx === null || dragIdx === targetIdx) return
    setNodes((prev) => {
      const copy = [...prev]
      const [moved] = copy.splice(dragIdx, 1)
      copy.splice(targetIdx, 0, moved)
      return copy
    })
    setDragIdx(null)
  }

  const handleCanvasDrop = (e) => {
    e.preventDefault()
    const paletteType = e.dataTransfer.getData('palette_type')
    if (paletteType) {
      const found = PALETTE.find((p) => p.type === paletteType)
      if (found) addNodeFromPalette(found)
    }
  }

  const saveWorkflow = async () => {
    setError('')
    setSuccess('')
    if (nodes.length < 2) {
      setError('Add at least two nodes to save a workflow pipeline.')
      return
    }
    const edges = nodes.slice(0, -1).map((n, idx) => ({ source: n.id, target: nodes[idx + 1].id }))
    const positionedNodes = nodes.map((n, idx) => ({ ...n, x: idx * 190 + 40, y: 120 }))
    try {
      await api.post('/workflows/definitions', {
        name,
        description,
        nodes_json: positionedNodes,
        edges_json: edges
      })
      setSuccess(`Saved workflow "${name}" to PostgreSQL.`)
      loadSaved()
    } catch (err) {
      setError(formatApiError(err))
    }
  }

  const deleteSaved = async (id) => {
    try {
      await api.delete(`/workflows/definitions/${id}`)
      loadSaved()
    } catch (err) {
      setError(formatApiError(err))
    }
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold tracking-tight">Drag-and-Drop Workflow Builder</h1>
          <p className="text-sm text-slate-500 dark:text-slate-400">Compose, reorder, and persist custom multi-agent pipelines to the backend.</p>
        </div>
        <button onClick={saveWorkflow} className="btn-primary text-xs"><Save className="h-4 w-4" /> Save Workflow</button>
      </div>

      <ErrorAlert message={error} />
      <SuccessAlert message={success} />

      <div className="grid lg:grid-cols-4 gap-5">
        {/* Palette */}
        <div className="card-surface p-4 space-y-2.5">
          <h3 className="font-semibold text-xs uppercase tracking-wider text-slate-500 mb-2">Agent Palette (Drag or Click)</h3>
          {PALETTE.map((item) => (
            <div
              key={item.type}
              draggable
              onDragStart={(e) => e.dataTransfer.setData('palette_type', item.type)}
              onClick={() => addNodeFromPalette(item)}
              className={`cursor-grab rounded-xl border p-3 text-xs font-semibold flex items-center justify-between hover:opacity-90 transition ${item.color}`}
            >
              <span>{item.label}</span>
              <Plus className="h-3.5 w-3.5" />
            </div>
          ))}
        </div>

        {/* Canvas */}
        <div className="lg:col-span-3 space-y-5">
          <div className="card-surface p-5 space-y-4">
            <div className="grid sm:grid-cols-2 gap-3">
              <input className="input-field font-semibold" value={name} onChange={(e) => setName(e.target.value)} placeholder="Workflow Name" />
              <input className="input-field" value={description} onChange={(e) => setDescription(e.target.value)} placeholder="Description" />
            </div>
            <div
              onDragOver={(e) => e.preventDefault()}
              onDrop={handleCanvasDrop}
              className="min-h-[220px] rounded-2xl border-2 border-dashed border-slate-300 dark:border-slate-700 p-5 bg-slate-50/70 dark:bg-slate-950/60 flex flex-wrap items-center gap-3"
            >
              {nodes.map((node, idx) => {
                const paletteStyle = PALETTE.find((p) => p.type === node.type)?.color || 'border-slate-500/40 bg-slate-500/10'
                return (
                  <React.Fragment key={node.id}>
                    <div
                      draggable
                      onDragStart={() => setDragIdx(idx)}
                      onDragOver={(e) => e.preventDefault()}
                      onDrop={() => handleDropReorder(idx)}
                      className={`rounded-xl border px-3.5 py-3 min-w-[165px] cursor-move shadow-sm ${paletteStyle}`}
                    >
                      <div className="flex items-center justify-between gap-2 mb-1">
                        <span className="text-[10px] font-bold uppercase opacity-75 flex items-center gap-1">
                          <GripVertical className="h-3 w-3" /> Node {idx + 1}
                        </span>
                        <button onClick={() => removeNode(idx)} className="text-slate-400 hover:text-rose-500">
                          <Trash2 className="h-3.5 w-3.5" />
                        </button>
                      </div>
                      <div className="font-semibold text-xs">{node.label}</div>
                    </div>
                    {idx < nodes.length - 1 && <ArrowRight className="h-4 w-4 text-slate-400 shrink-0" />}
                  </React.Fragment>
                )
              })}
              {nodes.length === 0 && (
                <p className="text-sm text-slate-500 mx-auto">Drop agents here to start building your automation DAG.</p>
              )}
            </div>
          </div>

          <div className="card-surface p-5">
            <h3 className="font-semibold text-sm mb-3">Saved Workflow Definitions</h3>
            <div className="grid sm:grid-cols-2 gap-3">
              {savedWorkflows.map((wf) => (
                <div key={wf.id} className="rounded-xl border border-slate-200 dark:border-slate-800 p-4 flex flex-col justify-between gap-3">
                  <div>
                    <div className="font-semibold text-sm">{wf.name}</div>
                    <p className="text-xs text-slate-500 mt-1">{wf.description}</p>
                    <div className="text-[11px] text-indigo-500 font-medium mt-2">{wf.nodes_json?.length || 0} nodes · {wf.edges_json?.length || 0} edges</div>
                  </div>
                  <div className="flex gap-2">
                    <button
                      onClick={() => { setName(wf.name); setDescription(wf.description || ''); setNodes(wf.nodes_json || []) }}
                      className="btn-secondary text-xs py-1.5 px-3"
                    >
                      Load on Canvas
                    </button>
                    <button onClick={() => deleteSaved(wf.id)} className="btn-secondary text-xs py-1.5 px-3 text-rose-500">
                      Delete
                    </button>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
