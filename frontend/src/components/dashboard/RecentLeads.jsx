import React from 'react';
import { Link } from 'react-router-dom';
import LeadScoreBadge from '../leads/LeadScoreBadge';
import { formatDurationSeconds, formatPercent } from '../../utils/formatters';

export default function RecentLeads({ leads = [] }) {
  return (
    <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
      <div className="flex items-center justify-between">
        <div>
          <h3 className="text-sm font-semibold text-slate-900">Priority High-Potential Leads</h3>
          <p className="text-xs text-slate-500">Top-scoring prospects recommended for immediate sales outreach</p>
        </div>
        <Link to="/leads?category=High%20Potential" className="text-xs font-semibold text-teal-700 hover:underline">
          View all
        </Link>
      </div>

      <div className="mt-4 overflow-x-auto">
        <table className="min-w-full divide-y divide-slate-200 text-left text-sm">
          <thead className="bg-slate-50 text-xs font-semibold uppercase text-slate-500">
            <tr>
              <th className="px-3 py-2.5">Lead ID</th>
              <th className="px-3 py-2.5">Source</th>
              <th className="px-3 py-2.5">Visits</th>
              <th className="px-3 py-2.5">Time on Site</th>
              <th className="px-3 py-2.5">Last Activity</th>
              <th className="px-3 py-2.5">Probability</th>
              <th className="px-3 py-2.5">Score & Segment</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-100">
            {leads.length === 0 ? (
              <tr>
                <td colSpan={7} className="px-3 py-6 text-center text-xs text-slate-500">
                  No scored leads available yet.
                </td>
              </tr>
            ) : (
              leads.map((lead) => (
                <tr key={lead.id} className="hover:bg-teal-50/30">
                  <td className="px-3 py-2.5 font-medium text-teal-700">
                    <Link to={`/leads/${lead.id}`} className="hover:underline">
                      #{lead.lead_number || lead.id}
                    </Link>
                    {lead.full_name && <div className="text-xs text-slate-500">{lead.full_name}</div>}
                  </td>
                  <td className="px-3 py-2.5 text-slate-700">{lead.lead_source || 'Missing'}</td>
                  <td className="px-3 py-2.5 text-slate-700">{lead.total_visits ?? '—'}</td>
                  <td className="px-3 py-2.5 text-slate-700">{formatDurationSeconds(lead.total_time_spent_on_website)}</td>
                  <td className="px-3 py-2.5 text-slate-700">{lead.last_activity || '—'}</td>
                  <td className="px-3 py-2.5 font-medium text-slate-800">{formatPercent(lead.conversion_probability)}</td>
                  <td className="px-3 py-2.5">
                    <LeadScoreBadge score={lead.lead_score} category={lead.lead_category} />
                  </td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
}
