import React from 'react';
import { NavLink } from 'react-router-dom';
import {
  BarChart3,
  BrainCircuit,
  Cpu,
  FileSpreadsheet,
  LayoutDashboard,
  Settings,
  Users,
  X,
} from 'lucide-react';

const NAV_ITEMS = [
  { to: '/', label: 'Overview', icon: LayoutDashboard },
  { to: '/leads', label: 'Lead Management', icon: Users },
  { to: '/scoring', label: 'AI Scoring & Enquiry', icon: BrainCircuit },
  { to: '/analytics', label: 'Analytics & SHAP', icon: BarChart3 },
  { to: '/models', label: 'Model Management', icon: Cpu },
  { to: '/reports', label: 'Reports & Export', icon: FileSpreadsheet },
  { to: '/settings', label: 'Dataset & Settings', icon: Settings },
];

export default function Sidebar({ open, onClose }) {
  return (
    <>
      {open && <div className="fixed inset-0 z-30 bg-slate-900/40 lg:hidden" onClick={onClose} />}
      <aside
        className={`fixed inset-y-0 left-0 z-40 flex w-64 flex-col border-r border-slate-200 bg-white transition-transform duration-200 lg:static lg:translate-x-0 ${
          open ? 'translate-x-0' : '-translate-x-full'
        }`}
      >
        <div className="flex h-16 items-center justify-between border-b border-slate-200 px-5">
          <div className="flex items-center gap-2.5">
            <img src="/logo.svg" alt="SmartLead AI" className="h-8 w-8" />
            <div>
              <span className="block text-sm font-bold tracking-tight text-slate-900">SmartLead AI</span>
              <span className="block text-[11px] font-medium text-teal-600">X Education Intelligence</span>
            </div>
          </div>
          <button type="button" onClick={onClose} className="rounded p-1 text-slate-500 lg:hidden">
            <X className="h-5 w-5" />
          </button>
        </div>

        <nav className="flex-1 space-y-1 p-3">
          {NAV_ITEMS.map(({ to, label, icon: Icon }) => (
            <NavLink
              key={to}
              to={to}
              end={to === '/'}
              onClick={onClose}
              className={({ isActive }) =>
                `flex items-center gap-3 rounded-lg px-3 py-2.5 text-sm font-medium transition-colors ${
                  isActive
                    ? 'bg-teal-50 text-teal-700 border border-teal-200'
                    : 'text-slate-600 hover:bg-slate-100 hover:text-slate-900'
                }`
              }
            >
              <Icon className="h-4 w-4 shrink-0" />
              <span>{label}</span>
            </NavLink>
          ))}
        </nav>

        <div className="border-t border-slate-200 p-4 text-xs text-slate-500">
          <p className="font-semibold text-slate-700">Scoring Thresholds</p>
          <p className="mt-1">80–100: High Potential</p>
          <p>50–79: Medium Potential</p>
          <p>0–49: Low Potential</p>
        </div>
      </aside>
    </>
  );
}
