import React from 'react'
import {
  BrainCircuit, Search, BarChart3, ListChecks, Mail, Activity, ShieldCheck, Rocket, ChevronRight
} from 'lucide-react'

const STAGES = [
  { id: 'orchestrator', step: 1, label: 'Orchestrator', role: 'Decompose & route', icon: BrainCircuit },
  { id: 'research', step: 2, label: 'Research', role: 'Context & docs', icon: Search },
  { id: 'data_analysis', step: 3, label: 'Data Analysis', role: 'Pandas + insights', icon: BarChart3 },
  { id: 'planning', step: 4, label: 'Planning', role: 'Strategy & DAG', icon: ListChecks },
  { id: 'communication', step: 5, label: 'Communication', role: 'Summary & email', icon: Mail },
  { id: 'monitoring', step: 6, label: 'Monitoring', role: 'Checks & retry', icon: Activity },
  { id: 'human_approval', step: 7, label: 'HITL Gate', role: 'Human approval', icon: ShieldCheck },
  { id: 'execution', step: 8, label: 'Execution', role: 'Report & dispatch', icon: Rocket }
]

export default function AgentGraphCanvas({ currentAgent, runStatus, completedAgents = [] }) {
  const getState = (stageId, idx) => {
    if (runStatus === 'completed') return 'done'
    if (completedAgents.includes(stageId)) return 'done'
    if (currentAgent === stageId) {
      if (runStatus === 'failed') return 'failed'
      if (runStatus === 'awaiting_approval') return 'waiting'
      return 'active'
    }
    const curIdx = STAGES.findIndex((s) => s.id === currentAgent)
    if (curIdx > idx && runStatus !== 'queued') return 'done'
    return 'idle'
  }

  return (
    <div className="overflow-x-auto pb-2">
      <div className="flex items-center gap-2 min-w-[920px]">
        {STAGES.map((stage, idx) => {
          const Icon = stage.icon
          const state = getState(stage.id, idx)
          const cardCls = {
            done: 'border-emerald-500/40 bg-emerald-500/10 text-emerald-700 dark:text-emerald-300',
            active: 'border-indigo-500 bg-indigo-500/15 text-indigo-700 dark:text-indigo-200 ring-2 ring-indigo-500/40',
            waiting: 'border-amber-500 bg-amber-500/15 text-amber-700 dark:text-amber-300 ring-2 ring-amber-500/30',
            failed: 'border-rose-500 bg-rose-500/15 text-rose-700 dark:text-rose-300',
            idle: 'border-slate-200 dark:border-slate-800 bg-slate-50 dark:bg-slate-900/60 text-slate-500 dark:text-slate-400'
          }[state]

          return (
            <React.Fragment key={stage.id}>
              <div className={`flex-1 rounded-xl border p-3 transition-all ${cardCls}`}>
                <div className="flex items-center justify-between mb-1.5">
                  <span className="text-[10px] font-bold uppercase tracking-wider opacity-80">Step {stage.step}</span>
                  <span className={`h-2 w-2 rounded-full ${
                    state === 'done' ? 'bg-emerald-500' :
                    state === 'active' ? 'bg-indigo-500 animate-ping' :
                    state === 'waiting' ? 'bg-amber-500 animate-pulse' :
                    state === 'failed' ? 'bg-rose-500' : 'bg-slate-400/50'
                  }`} />
                </div>
                <div className="flex items-center gap-1.5 font-semibold text-xs">
                  <Icon className="h-3.5 w-3.5 shrink-0" />
                  <span className="truncate">{stage.label}</span>
                </div>
                <p className="text-[10px] mt-1 opacity-75 truncate">{stage.role}</p>
              </div>
              {idx < STAGES.length - 1 && (
                <ChevronRight className={`h-4 w-4 shrink-0 ${state === 'done' ? 'text-emerald-500' : 'text-slate-400/60'}`} />
              )}
            </React.Fragment>
          )
        })}
      </div>
    </div>
  )
}
