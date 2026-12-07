import React, { useEffect, useState } from 'react';
import { Award, Flame, Gauge, TrendingUp, UploadCloud, Users } from 'lucide-react';
import { analyticsService } from '../services/analyticsService';
import { leadService } from '../services/leadService';
import StatCard from '../components/dashboard/StatCard';
import ConversionChart from '../components/dashboard/ConversionChart';
import LeadSourceChart from '../components/dashboard/LeadSourceChart';
import LeadScoreChart from '../components/dashboard/LeadScoreChart';
import RecentLeads from '../components/dashboard/RecentLeads';
import Loader from '../components/common/Loader';
import Notification from '../components/common/Notification';
import { formatNumber, formatRawPercent } from '../utils/formatters';

export default function Dashboard() {
  const [status, setStatus] = useState(null);
  const [overview, setOverview] = useState(null);
  const [loading, setLoading] = useState(true);
  const [uploading, setUploading] = useState(false);
  const [notice, setNotice] = useState({ type: '', message: '' });

  const loadDashboard = async () => {
    setLoading(true);
    try {
      const ds = await leadService.getDatasetStatus();
      setStatus(ds);
      if (ds.db_lead_count > 0 || ds.dataset_present) {
        const ov = await analyticsService.getOverview();
        setOverview(ov);
      }
    } catch (err) {
      setNotice({ type: 'error', message: err.response?.data?.detail || 'Failed to load dashboard.' });
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadDashboard();
  }, []);

  const handleCsvUpload = async (e) => {
    const file = e.target.files?.[0];
    if (!file) return;
    setUploading(true);
    setNotice({ type: '', message: '' });
    try {
      const res = await leadService.uploadDatasetCsv(file);
      setNotice({
        type: 'success',
        message: `Uploaded ${res.filename}: validated ${res.validation.row_count} rows and imported ${res.leads_imported} leads.`,
      });
      await loadDashboard();
    } catch (err) {
      setNotice({ type: 'error', message: err.response?.data?.detail || 'CSV upload failed.' });
    } finally {
      setUploading(false);
    }
  };

  if (loading) return <Loader label="Loading SmartLead AI executive overview..." />;

  const missingDataset = status && !status.dataset_present && status.db_lead_count === 0;

  if (missingDataset) {
    return (
      <div className="mx-auto max-w-2xl rounded-2xl border border-teal-200 bg-white p-8 shadow-sm">
        <div className="flex items-center gap-3 text-teal-700">
          <UploadCloud className="h-8 w-8" />
          <h2 className="text-xl font-bold text-slate-900">X Education Dataset Required (Leads.csv)</h2>
        </div>
        <p className="mt-3 text-sm text-slate-600">{status.instructions}</p>
        <div className="mt-4 rounded-xl border border-slate-200 bg-slate-50 p-4 text-xs text-slate-700 space-y-1.5">
          <p className="font-semibold text-slate-900">Setup Instructions:</p>
          <p>1. Obtain the official X Education Lead Scoring CSV (9,240 records and 37 columns).</p>
          <p>2. Upload it directly below, or place it at <code className="rounded bg-white px-1 py-0.5">{status.dataset_path}</code> and run <code className="rounded bg-white px-1 py-0.5">python scripts/import_dataset.py</code>.</p>
          <p>3. SmartLead AI will validate all 37 columns, train the scoring pipeline, and populate your dashboard.</p>
        </div>

        <div className="mt-5">
          <Notification type={notice.type} message={notice.message} onClose={() => setNotice({ type: '', message: '' })} />
        </div>

        <label className="mt-5 flex cursor-pointer flex-col items-center justify-center rounded-xl border-2 border-dashed border-teal-300 bg-teal-50/40 p-8 hover:bg-teal-50">
          <UploadCloud className="h-10 w-10 text-teal-600" />
          <span className="mt-2 text-sm font-semibold text-teal-800">
            {uploading ? 'Validating & importing dataset...' : 'Click to upload Leads.csv (max 25 MB)'}
          </span>
          <input type="file" accept=".csv" onChange={handleCsvUpload} disabled={uploading} className="hidden" />
        </label>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {notice.message && (
        <Notification type={notice.type} message={notice.message} onClose={() => setNotice({ type: '', message: '' })} />
      )}

      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h2 className="text-xl font-bold text-slate-900">Executive Overview</h2>
          <p className="text-xs text-slate-500">
            Active Model: <strong className="text-teal-700">{overview?.active_model_name || 'Not trained'}</strong>{' '}
            ({overview?.active_model_version || '—'})
          </p>
        </div>
      </div>

      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-6">
        <StatCard title="Total Leads" value={formatNumber(overview?.total_leads)} icon={Users} accent="slate" />
        <StatCard
          title="High Potential"
          value={formatNumber(overview?.high_potential_count)}
          subtitle="Score 80–100"
          icon={Flame}
          accent="teal"
        />
        <StatCard
          title="Medium Potential"
          value={formatNumber(overview?.medium_potential_count)}
          subtitle="Score 50–79"
          icon={Gauge}
          accent="amber"
        />
        <StatCard
          title="Low Potential"
          value={formatNumber(overview?.low_potential_count)}
          subtitle="Score 0–49"
          icon={Users}
          accent="slate"
        />
        <StatCard
          title="Historical Conv. Rate"
          value={formatRawPercent(overview?.historical_conversion_rate)}
          subtitle="Actual X Education"
          icon={TrendingUp}
          accent="emerald"
        />
        <StatCard
          title="Model Test AUC"
          value={overview?.model_auc ?? '—'}
          subtitle="Holdout ROC-AUC"
          icon={Award}
          accent="teal"
        />
      </div>

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
        <LeadSourceChart data={overview?.lead_source_performance || []} />
        <ConversionChart data={overview?.conversion_by_origin || []} />
      </div>

      <LeadScoreChart data={overview?.score_distribution || []} />

      <RecentLeads leads={overview?.recent_high_potential_leads || []} />
    </div>
  );
}
