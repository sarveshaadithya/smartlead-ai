import React from 'react';
import LeadScoreBadge from './LeadScoreBadge';
import { formatDateTime, formatDurationSeconds, formatPercent } from '../../utils/formatters';

export default function LeadDetailsCard({ lead, explanation = [] }) {
  if (!lead) return null;
  return (
    <div className="space-y-6">
      <div className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm">
        <div className="flex flex-wrap items-start justify-between gap-4 border-b border-slate-100 pb-4">
          <div>
            <p className="text-xs font-semibold uppercase text-teal-600">Prospect #{lead.lead_number || lead.id}</p>
            <h2 className="mt-1 text-xl font-bold text-slate-900">{lead.full_name || lead.prospect_id}</h2>
            <p className="text-xs text-slate-500">
              {lead.email ? `${lead.email} • ` : ''}Source pipeline: {lead.data_source} • Updated {formatDateTime(lead.updated_at)}
            </p>
          </div>
          <div className="text-right">
            <LeadScoreBadge score={lead.lead_score} category={lead.lead_category} />
            <p className="mt-1 text-xs text-slate-500">
              Conversion Probability: <strong className="text-slate-800">{formatPercent(lead.conversion_probability)}</strong>
            </p>
          </div>
        </div>

        <div className="mt-4 grid grid-cols-2 gap-4 text-sm sm:grid-cols-4">
          <div>
            <span className="text-xs text-slate-500">Lead Origin</span>
            <p className="font-medium text-slate-900">{lead.lead_origin}</p>
          </div>
          <div>
            <span className="text-xs text-slate-500">Lead Source</span>
            <p className="font-medium text-slate-900">{lead.lead_source || 'Missing'}</p>
          </div>
          <div>
            <span className="text-xs text-slate-500">Website Visits</span>
            <p className="font-medium text-slate-900">{lead.total_visits ?? '—'}</p>
          </div>
          <div>
            <span className="text-xs text-slate-500">Time on Website</span>
            <p className="font-medium text-slate-900">{formatDurationSeconds(lead.total_time_spent_on_website)}</p>
          </div>
          <div>
            <span className="text-xs text-slate-500">Last Activity</span>
            <p className="font-medium text-slate-900">{lead.last_activity || '—'}</p>
          </div>
          <div>
            <span className="text-xs text-slate-500">Occupation</span>
            <p className="font-medium text-slate-900">{lead.current_occupation || '—'}</p>
          </div>
          <div>
            <span className="text-xs text-slate-500">Specialization</span>
            <p className="font-medium text-slate-900">{lead.specialization || '—'}</p>
          </div>
          <div>
            <span className="text-xs text-slate-500">Follow-up Status</span>
            <p className="font-medium text-teal-700">{lead.follow_up_status}</p>
          </div>
        </div>
      </div>

      {explanation.length > 0 && (
        <div className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm">
          <h3 className="text-sm font-semibold text-slate-900">AI Score Explanation (Top SHAP Drivers)</h3>
          <div className="mt-3 space-y-2.5">
            {explanation.map((item, idx) => (
              <div key={idx} className="flex items-center justify-between rounded-lg border border-slate-100 bg-slate-50 px-3.5 py-2 text-sm">
                <span className="font-medium text-slate-800">{item.feature}</span>
                <span
                  className={`font-mono text-xs font-semibold ${
                    item.direction === 'positive' ? 'text-teal-700' : 'text-rose-600'
                  }`}
                >
                  {item.impact >= 0 ? `+${item.impact}` : item.impact} ({item.direction})
                </span>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
