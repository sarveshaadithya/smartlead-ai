import React from 'react';
import { Link } from 'react-router-dom';
import { Eye, Trash2 } from 'lucide-react';
import LeadScoreBadge from './LeadScoreBadge';
import { formatDurationSeconds, formatPercent } from '../../utils/formatters';

export default function LeadTable({ leads = [], onDelete, canDelete = false }) {
  return (
    <div className="overflow-x-auto">
      <table className="min-w-full divide-y divide-slate-200 text-left text-sm">
        <thead className="bg-slate-50 text-xs font-semibold uppercase text-slate-500">
          <tr>
            <th className="px-4 py-3">Lead ID</th>
            <th className="px-4 py-3">Source / Origin</th>
            <th className="px-4 py-3">Visits</th>
            <th className="px-4 py-3">Time on Website</th>
            <th className="px-4 py-3">Last Activity</th>
            <th className="px-4 py-3">Probability</th>
            <th className="px-4 py-3">Lead Score</th>
            <th className="px-4 py-3">Status</th>
            <th className="px-4 py-3 text-right">Actions</th>
          </tr>
        </thead>
        <tbody className="divide-y divide-slate-100 bg-white">
          {leads.length === 0 ? (
            <tr>
              <td colSpan={9} className="px-4 py-8 text-center text-sm text-slate-500">
                No matching leads found.
              </td>
            </tr>
          ) : (
            leads.map((lead) => (
              <tr key={lead.id} className="hover:bg-teal-50/30">
                <td className="px-4 py-3 font-semibold text-teal-700">
                  <Link to={`/leads/${lead.id}`} className="hover:underline">
                    #{lead.lead_number || lead.id}
                  </Link>
                  {lead.full_name && <div className="text-xs font-normal text-slate-600">{lead.full_name}</div>}
                </td>
                <td className="px-4 py-3">
                  <div className="font-medium text-slate-800">{lead.lead_source || 'Missing'}</div>
                  <div className="text-xs text-slate-500">{lead.lead_origin}</div>
                </td>
                <td className="px-4 py-3 text-slate-700">{lead.total_visits ?? '—'}</td>
                <td className="px-4 py-3 text-slate-700">{formatDurationSeconds(lead.total_time_spent_on_website)}</td>
                <td className="px-4 py-3 text-slate-700">{lead.last_activity || '—'}</td>
                <td className="px-4 py-3 font-medium text-slate-900">{formatPercent(lead.conversion_probability)}</td>
                <td className="px-4 py-3">
                  <LeadScoreBadge score={lead.lead_score} category={lead.lead_category} />
                </td>
                <td className="px-4 py-3">
                  <span className="rounded-md bg-slate-100 px-2 py-1 text-xs font-medium text-slate-700">
                    {lead.follow_up_status}
                  </span>
                </td>
                <td className="px-4 py-3 text-right">
                  <div className="inline-flex items-center gap-2">
                    <Link
                      to={`/leads/${lead.id}`}
                      className="rounded-lg border border-slate-200 p-1.5 text-slate-600 hover:bg-slate-100 hover:text-teal-700"
                      title="Inspect lead"
                    >
                      <Eye className="h-4 w-4" />
                    </Link>
                    {canDelete && (
                      <button
                        type="button"
                        onClick={() => onDelete(lead)}
                        className="rounded-lg border border-rose-200 p-1.5 text-rose-600 hover:bg-rose-50"
                        title="Delete lead"
                      >
                        <Trash2 className="h-4 w-4" />
                      </button>
                    )}
                  </div>
                </td>
              </tr>
            ))
          )}
        </tbody>
      </table>
    </div>
  );
}
