import React, { useEffect, useState } from 'react';
import { Download, FileJson, FileSpreadsheet, Image } from 'lucide-react';
import { analyticsService } from '../services/analyticsService';
import Loader from '../components/common/Loader';
import Notification from '../components/common/Notification';
import { formatDateTime } from '../utils/formatters';

function triggerDownload(blob, filename) {
  const url = window.URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = filename;
  document.body.appendChild(a);
  a.click();
  a.remove();
  window.URL.revokeObjectURL(url);
}

export default function Reports() {
  const [data, setData] = useState({ reports: [], charts: [] });
  const [loading, setLoading] = useState(true);
  const [categoryFilter, setCategoryFilter] = useState('');
  const [notice, setNotice] = useState({ type: '', message: '' });

  const loadReports = async () => {
    setLoading(true);
    try {
      const res = await analyticsService.listReports();
      setData(res);
    } catch (err) {
      setNotice({ type: 'error', message: err.response?.data?.detail || 'Failed to load reports.' });
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadReports();
  }, []);

  const handleExportCsv = async () => {
    try {
      const blob = await analyticsService.downloadScoredLeadsCsv(categoryFilter);
      triggerDownload(blob, 'smartlead_scored_leads.csv');
      setNotice({ type: 'success', message: 'Scored leads CSV exported.' });
      loadReports();
    } catch {
      setNotice({ type: 'error', message: 'CSV export failed.' });
    }
  };

  const handleExportAnalytics = async () => {
    try {
      const blob = await analyticsService.downloadAnalyticsReport();
      triggerDownload(blob, 'smartlead_analytics_report.json');
      setNotice({ type: 'success', message: 'Analytics report downloaded.' });
      loadReports();
    } catch {
      setNotice({ type: 'error', message: 'Analytics export failed.' });
    }
  };

  const handleExportMetrics = async () => {
    try {
      const blob = await analyticsService.downloadModelMetrics();
      triggerDownload(blob, 'smartlead_model_metrics.json');
    } catch {
      setNotice({ type: 'error', message: 'Model metrics export failed.' });
    }
  };

  if (loading) return <Loader label="Loading exportable reports and charts..." />;

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-xl font-bold text-slate-900">Reports & Exports</h2>
        <p className="text-xs text-slate-500">Download scored leads CSV, executive analytics, model metrics, and evaluation figures</p>
      </div>

      {notice.message && (
        <Notification type={notice.type} message={notice.message} onClose={() => setNotice({ type: '', message: '' })} />
      )}

      <div className="grid grid-cols-1 gap-4 md:grid-cols-3">
        <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
          <FileSpreadsheet className="h-6 w-6 text-teal-600" />
          <h3 className="mt-3 text-sm font-semibold text-slate-900">Scored Leads CSV</h3>
          <p className="mt-1 text-xs text-slate-500">Includes Lead ID, Source, Visits, Time Spent, Probability, Score, and Segment.</p>
          <select
            value={categoryFilter}
            onChange={(e) => setCategoryFilter(e.target.value)}
            className="mt-3 w-full rounded-lg border border-slate-300 bg-white px-2.5 py-1.5 text-xs"
          >
            <option value="">All Segments</option>
            <option value="High Potential">High Potential Only</option>
            <option value="Medium Potential">Medium Potential Only</option>
            <option value="Low Potential">Low Potential Only</option>
          </select>
          <button
            type="button"
            onClick={handleExportCsv}
            className="mt-3 inline-flex w-full items-center justify-center gap-2 rounded-lg bg-teal-600 px-3 py-2 text-xs font-semibold text-white hover:bg-teal-700"
          >
            <Download className="h-3.5 w-3.5" /> Export Scored CSV
          </button>
        </div>

        <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
          <FileJson className="h-6 w-6 text-teal-600" />
          <h3 className="mt-3 text-sm font-semibold text-slate-900">Analytics Report</h3>
          <p className="mt-1 text-xs text-slate-500">Complete snapshot of pipeline conversion metrics, source performance, and score buckets.</p>
          <button
            type="button"
            onClick={handleExportAnalytics}
            className="mt-6 inline-flex w-full items-center justify-center gap-2 rounded-lg border border-teal-600 bg-white px-3 py-2 text-xs font-semibold text-teal-700 hover:bg-teal-50"
          >
            <Download className="h-3.5 w-3.5" /> Download Analytics JSON
          </button>
        </div>

        <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
          <FileJson className="h-6 w-6 text-teal-600" />
          <h3 className="mt-3 text-sm font-semibold text-slate-900">Model Evaluation Metrics</h3>
          <p className="mt-1 text-xs text-slate-500">All 5 candidate models, 5-fold CV stats, test ROC-AUC, and SHAP summaries.</p>
          <button
            type="button"
            onClick={handleExportMetrics}
            className="mt-6 inline-flex w-full items-center justify-center gap-2 rounded-lg border border-slate-300 bg-white px-3 py-2 text-xs font-semibold text-slate-700 hover:bg-slate-50"
          >
            <Download className="h-3.5 w-3.5" /> Download Model Metrics
          </button>
        </div>
      </div>

      <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
        <h3 className="text-sm font-semibold text-slate-900">Generated EDA & Evaluation Charts</h3>
        <div className="mt-4 grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {data.charts.map((chart) => (
            <div key={chart.name} className="overflow-hidden rounded-lg border border-slate-200 bg-slate-50">
              <img src={chart.url} alt={chart.name} className="h-44 w-full object-contain bg-white p-2" />
              <div className="flex items-center justify-between border-t border-slate-200 px-3 py-2 text-xs">
                <span className="flex items-center gap-1.5 font-medium text-slate-700">
                  <Image className="h-3.5 w-3.5 text-teal-600" /> {chart.name}
                </span>
                <a href={chart.url} download={chart.name} className="font-semibold text-teal-700 hover:underline">
                  Download
                </a>
              </div>
            </div>
          ))}
        </div>
      </div>

      {data.reports.length > 0 && (
        <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
          <h3 className="text-sm font-semibold text-slate-900">Export Audit History</h3>
          <ul className="mt-3 divide-y divide-slate-100 text-xs">
            {data.reports.map((r) => (
              <li key={r.id} className="flex items-center justify-between py-2">
                <span className="font-medium text-slate-800">{r.report_name} ({r.report_type})</span>
                <span className="text-slate-500">{r.row_count.toLocaleString()} rows • {formatDateTime(r.created_at)}</span>
              </li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );
}
