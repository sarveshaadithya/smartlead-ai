import React from 'react';

export default function LeadFilters({ params, onChange }) {
  return (
    <div className="flex flex-wrap items-center gap-2.5">
      <select
        value={params.category || ''}
        onChange={(e) => onChange({ ...params, category: e.target.value, page: 1 })}
        className="rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm text-slate-700 focus:border-teal-500 focus:outline-none"
        aria-label="Filter by Lead Category"
      >
        <option value="">All Segments</option>
        <option value="High Potential">High Potential (80–100)</option>
        <option value="Medium Potential">Medium Potential (50–79)</option>
        <option value="Low Potential">Low Potential (0–49)</option>
      </select>

      <select
        value={params.lead_origin || ''}
        onChange={(e) => onChange({ ...params, lead_origin: e.target.value, page: 1 })}
        className="rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm text-slate-700 focus:border-teal-500 focus:outline-none"
        aria-label="Filter by Lead Origin"
      >
        <option value="">All Origins</option>
        <option value="Landing Page Submission">Landing Page Submission</option>
        <option value="API">API</option>
        <option value="Lead Add Form">Lead Add Form</option>
        <option value="Lead Import">Lead Import</option>
      </select>

      <select
        value={params.data_source || ''}
        onChange={(e) => onChange({ ...params, data_source: e.target.value, page: 1 })}
        className="rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm text-slate-700 focus:border-teal-500 focus:outline-none"
        aria-label="Filter by Data Source"
      >
        <option value="">All Pipelines</option>
        <option value="historical_csv">Historical X Education CSV</option>
        <option value="simulated_web_enquiry">Simulated Web Enquiry</option>
        <option value="crm_manual">CRM Manual Entry</option>
        <option value="ai_scoring_tool">AI Scoring Tool</option>
      </select>
    </div>
  );
}
