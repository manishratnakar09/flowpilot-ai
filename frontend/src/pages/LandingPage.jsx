import React from 'react'
import { Link } from 'react-router-dom'
import {
  Zap, BrainCircuit, ShieldCheck, BarChart3, Workflow, ArrowRight,
  CheckCircle2, Activity, Mail, Lock
} from 'lucide-react'
import { useTheme } from '../context/ThemeContext'

const AGENTS = [
  { name: 'Orchestrator Agent', desc: 'Parses natural-language goals, decomposes subtasks, and routes execution.' },
  { name: 'Research Agent', desc: 'Identifies required datasets, inspects PDFs/DOCX/CSVs, extracts key context.' },
  { name: 'Data Analysis Agent', desc: 'Runs verified Pandas analytics on CSV/Excel files and synthesizes trends.' },
  { name: 'Planning Agent', desc: 'Builds prioritized DAG execution plans, dependencies, and risk mitigations.' },
  { name: 'Communication Agent', desc: 'Drafts executive summaries, Markdown reports, and board-ready emails.' },
  { name: 'Monitoring Agent', desc: 'Validates stage outputs, flags gaps, logs telemetry, and triggers retries.' },
  { name: 'Execution Agent', desc: 'Executes approved operations safely—report publishing and SMTP dispatch.' }
]

export default function LandingPage() {
  const { dark, toggleTheme } = useTheme()
  return (
    <div className="min-h-screen bg-slate-50 dark:bg-slate-950 text-slate-900 dark:text-slate-100">
      <header className="max-w-7xl mx-auto px-6 py-5 flex items-center justify-between">
        <div className="flex items-center gap-2.5">
          <div className="h-9 w-9 rounded-xl bg-gradient-to-br from-indigo-500 to-cyan-500 flex items-center justify-center text-white">
            <Zap className="h-5 w-5" />
          </div>
          <span className="font-extrabold text-lg tracking-tight">FlowPilot AI</span>
        </div>
        <div className="flex items-center gap-3">
          <button onClick={toggleTheme} className="btn-secondary text-xs py-2 px-3">{dark ? 'Light' : 'Dark'}</button>
          <Link to="/auth" className="btn-secondary text-xs py-2 px-4">Sign In</Link>
          <Link to="/auth?mode=register" className="btn-primary text-xs py-2 px-4">Get Started</Link>
        </div>
      </header>

      <section className="max-w-7xl mx-auto px-6 pt-14 pb-20 text-center">
        <div className="inline-flex items-center gap-2 rounded-full border border-indigo-500/30 bg-indigo-500/10 px-4 py-1.5 text-xs font-semibold text-indigo-600 dark:text-indigo-300 mb-6">
          HACKZENTRA 2026 · Problem Statement 04 · Agentic AI & Intelligent Automation
        </div>
        <h1 className="text-4xl sm:text-6xl font-extrabold tracking-tight max-w-4xl mx-auto leading-tight">
          Autonomous Multi-Agent Automation with{' '}
          <span className="bg-gradient-to-r from-indigo-500 to-cyan-400 bg-clip-text text-transparent">
            Human-in-the-Loop Control
          </span>
        </h1>
        <p className="mt-6 text-base sm:text-lg text-slate-600 dark:text-slate-400 max-w-2xl mx-auto">
          Go beyond chatbots. FlowPilot AI collaborates across 7 specialized LangGraph & Gemini agents to analyze real CSV/Excel reports, plan execution strategies, draft executive emails, monitor reliability, and await your approval before taking action.
        </p>
        <div className="mt-9 flex flex-wrap items-center justify-center gap-4">
          <Link to="/auth?mode=register" className="btn-primary px-6 py-3 text-sm">
            Launch Workspace <ArrowRight className="h-4 w-4" />
          </Link>
          <Link to="/auth" className="btn-secondary px-6 py-3 text-sm">
            Explore Architecture
          </Link>
        </div>

        <div className="mt-16 grid sm:grid-cols-3 gap-5 text-left max-w-5xl mx-auto">
          {[
            { icon: BrainCircuit, title: 'True Multi-Agent Collaboration', desc: 'LangGraph StateGraph coordinates 7 specialized agents with structured Pydantic tool outputs.' },
            { icon: BarChart3, title: 'Deterministic Data Intelligence', desc: 'Pandas + OpenPyXL compute verified revenue, margin, regional shares, and IQR outliers before Gemini interprets.' },
            { icon: ShieldCheck, title: 'Zero Unauthorized Actions', desc: 'Every external email or report release pauses cleanly in PostgreSQL until approved by a human reviewer.' }
          ].map(({ icon: Icon, title, desc }) => (
            <div key={title} className="card-surface p-6">
              <div className="h-10 w-10 rounded-xl bg-indigo-500/15 text-indigo-500 flex items-center justify-center mb-4">
                <Icon className="h-5 w-5" />
              </div>
              <h3 className="font-bold text-base mb-1.5">{title}</h3>
              <p className="text-sm text-slate-600 dark:text-slate-400">{desc}</p>
            </div>
          ))}
        </div>
      </section>

      <section className="max-w-7xl mx-auto px-6 pb-20">
        <div className="card-surface p-8">
          <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 mb-6">
            <div>
              <h2 className="text-2xl font-bold">7 Specialized Autonomous Agents</h2>
              <p className="text-sm text-slate-500 dark:text-slate-400">Built on FastAPI, LangGraph, Gemini API, PostgreSQL & React.</p>
            </div>
            <div className="flex flex-wrap gap-2 text-xs">
              <span className="inline-flex items-center gap-1 px-3 py-1 rounded-full bg-emerald-500/10 text-emerald-500 font-medium"><CheckCircle2 className="h-3.5 w-3.5" /> Real Tool Calling</span>
              <span className="inline-flex items-center gap-1 px-3 py-1 rounded-full bg-amber-500/10 text-amber-500 font-medium"><Lock className="h-3.5 w-3.5" /> RBAC + Audit Logs</span>
              <span className="inline-flex items-center gap-1 px-3 py-1 rounded-full bg-cyan-500/10 text-cyan-500 font-medium"><Activity className="h-3.5 w-3.5" /> Live SSE Telemetry</span>
            </div>
          </div>
          <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-4">
            {AGENTS.map((a, idx) => (
              <div key={a.name} className="rounded-xl border border-slate-200 dark:border-slate-800 p-4 bg-slate-50/70 dark:bg-slate-950/60">
                <div className="text-[11px] font-bold text-indigo-500 uppercase mb-1">Agent 0{idx + 1}</div>
                <div className="font-semibold text-sm mb-1">{a.name}</div>
                <p className="text-xs text-slate-600 dark:text-slate-400">{a.desc}</p>
              </div>
            ))}
            <div className="rounded-xl border border-dashed border-indigo-500/40 p-4 bg-indigo-500/5 flex flex-col justify-center">
              <div className="text-[11px] font-bold text-amber-500 uppercase mb-1">Safety Gate</div>
              <div className="font-semibold text-sm mb-1 flex items-center gap-1.5"><Mail className="h-4 w-4 text-amber-500" /> Human Approval</div>
              <p className="text-xs text-slate-600 dark:text-slate-400">Edit, approve, or reject drafted emails & executive reports before Execution runs.</p>
            </div>
          </div>
        </div>
      </section>

      <footer className="border-t border-slate-200 dark:border-slate-800 py-8 text-center text-xs text-slate-500">
        FlowPilot AI · Built for HACKZENTRA 2026 (Innovation Hacks Global Ecosystem Pvt. Ltd. · HACKSYRA) · Problem Statement 04
      </footer>
    </div>
  )
}
