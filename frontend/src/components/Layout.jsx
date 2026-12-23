import React, { useState } from 'react'
import { NavLink, Outlet, useNavigate } from 'react-router-dom'
import {
  LayoutDashboard, Bot, Workflow, CheckSquare, FileSpreadsheet,
  BarChart3, History, Settings, Sun, Moon, LogOut, Menu, X, Zap
} from 'lucide-react'
import { useAuth } from '../context/AuthContext'
import { useTheme } from '../context/ThemeContext'

const NAV_ITEMS = [
  { to: '/dashboard', label: 'Dashboard', icon: LayoutDashboard },
  { to: '/workspace', label: 'AI Agent Workspace', icon: Bot },
  { to: '/builder', label: 'Workflow Builder', icon: Workflow },
  { to: '/tasks', label: 'Task Management', icon: CheckSquare },
  { to: '/documents', label: 'Document Analysis', icon: FileSpreadsheet },
  { to: '/analytics', label: 'Analytics & Reports', icon: BarChart3 },
  { to: '/history', label: 'Execution History', icon: History },
  { to: '/settings', label: 'Settings', icon: Settings }
]

export default function Layout() {
  const { user, logout } = useAuth()
  const { dark, toggleTheme } = useTheme()
  const [sidebarOpen, setSidebarOpen] = useState(false)
  const navigate = useNavigate()

  const handleLogout = () => {
    logout()
    navigate('/auth')
  }

  return (
    <div className="min-h-screen flex bg-slate-50 dark:bg-slate-950 text-slate-900 dark:text-slate-100">
      {/* Mobile overlay */}
      {sidebarOpen && (
        <div className="fixed inset-0 bg-black/50 z-30 lg:hidden" onClick={() => setSidebarOpen(false)} />
      )}

      {/* Sidebar */}
      <aside className={`fixed lg:static inset-y-0 left-0 z-40 w-64 border-r border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 flex flex-col transition-transform ${sidebarOpen ? 'translate-x-0' : '-translate-x-full lg:translate-x-0'}`}>
        <div className="h-16 px-5 flex items-center justify-between border-b border-slate-200 dark:border-slate-800">
          <div className="flex items-center gap-2.5">
            <div className="h-9 w-9 rounded-xl bg-gradient-to-br from-indigo-500 to-cyan-500 flex items-center justify-center text-white shadow">
              <Zap className="h-5 w-5" />
            </div>
            <div>
              <div className="font-bold text-sm leading-tight">FlowPilot AI</div>
              <div className="text-[10px] text-indigo-500 font-semibold uppercase tracking-wider">HACKZENTRA 2026</div>
            </div>
          </div>
          <button onClick={() => setSidebarOpen(false)} className="lg:hidden p-1 text-slate-400">
            <X className="h-5 w-5" />
          </button>
        </div>

        <nav className="flex-1 p-3 space-y-1 overflow-y-auto">
          {NAV_ITEMS.map(({ to, label, icon: Icon }) => (
            <NavLink
              key={to}
              to={to}
              onClick={() => setSidebarOpen(false)}
              className={({ isActive }) =>
                `flex items-center gap-3 px-3.5 py-2.5 rounded-xl text-sm font-medium transition ${
                  isActive
                    ? 'bg-indigo-600 text-white shadow-sm'
                    : 'text-slate-600 dark:text-slate-300 hover:bg-slate-100 dark:hover:bg-slate-800'
                }`
              }
            >
              <Icon className="h-4 w-4 shrink-0" />
              <span>{label}</span>
            </NavLink>
          ))}
        </nav>

        <div className="p-3 border-t border-slate-200 dark:border-slate-800">
          <div className="rounded-xl bg-slate-100 dark:bg-slate-800/80 p-3 mb-2">
            <div className="text-xs font-semibold truncate">{user?.full_name}</div>
            <div className="text-[11px] text-slate-500 dark:text-slate-400 truncate">{user?.email}</div>
            <span className="inline-block mt-1 text-[10px] font-bold uppercase px-2 py-0.5 rounded bg-indigo-500/15 text-indigo-500">
              {user?.role}
            </span>
          </div>
          <button onClick={handleLogout} className="w-full flex items-center justify-center gap-2 rounded-xl border border-slate-300 dark:border-slate-700 py-2 text-xs font-semibold hover:bg-rose-500/10 hover:text-rose-500 hover:border-rose-500/30 transition">
            <LogOut className="h-3.5 w-3.5" /> Sign Out
          </button>
        </div>
      </aside>

      {/* Main Content */}
      <div className="flex-1 flex flex-col min-w-0">
        <header className="h-16 px-4 lg:px-8 border-b border-slate-200 dark:border-slate-800 bg-white/80 dark:bg-slate-900/80 backdrop-blur flex items-center justify-between sticky top-0 z-20">
          <div className="flex items-center gap-3">
            <button onClick={() => setSidebarOpen(true)} className="lg:hidden p-2 rounded-lg hover:bg-slate-100 dark:hover:bg-slate-800">
              <Menu className="h-5 w-5" />
            </button>
            <span className="text-xs font-medium text-slate-500 dark:text-slate-400 hidden sm:inline">
              Multi-Agent Intelligent Automation · Problem Statement 04
            </span>
          </div>
          <button
            onClick={toggleTheme}
            className="inline-flex items-center gap-2 rounded-xl border border-slate-200 dark:border-slate-700 px-3 py-1.5 text-xs font-medium hover:bg-slate-100 dark:hover:bg-slate-800 transition"
            aria-label="Toggle theme"
          >
            {dark ? <Sun className="h-4 w-4 text-amber-400" /> : <Moon className="h-4 w-4 text-indigo-600" />}
            <span className="hidden sm:inline">{dark ? 'Light Mode' : 'Dark Mode'}</span>
          </button>
        </header>

        <main className="flex-1 p-4 lg:p-8 max-w-7xl w-full mx-auto">
          <Outlet />
        </main>
      </div>
    </div>
  )
}
