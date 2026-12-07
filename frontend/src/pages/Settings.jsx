import React, { useEffect, useState } from 'react';
import { UploadCloud } from 'lucide-react';
import { leadService } from '../services/leadService';
import { useAuth } from '../hooks/useAuth';
import Notification from '../components/common/Notification';
import Loader from '../components/common/Loader';

export default function Settings() {
  const { user } = useAuth();
  const [status, setStatus] = useState(null);
  const [loading, setLoading] = useState(true);
  const [uploading, setUploading] = useState(false);
  const [notice, setNotice] = useState({ type: '', message: '' });

  const loadStatus = async () => {
    setLoading(true);
    try {
      const ds = await leadService.getDatasetStatus();
      setStatus(ds);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadStatus();
  }, []);

  const handleUpload = async (e) => {
    const file = e.target.files?.[0];
    if (!file) return;
    setUploading(true);
    setNotice({ type: '', message: '' });
    try {
      const res = await leadService.uploadDatasetCsv(file);
      setNotice({
        type: 'success',
        message: `Validated ${res.validation.row_count} rows and imported ${res.leads_imported} leads.`,
      });
      await loadStatus();
    } catch (err) {
      setNotice({ type: 'error', message: err.response?.data?.detail || 'Dataset upload failed.' });
    } finally {
      setUploading(false);
    }
  };

  if (loading) return <Loader label="Checking dataset & environment settings..." />;

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-xl font-bold text-slate-900">Dataset & System Settings</h2>
        <p className="text-xs text-slate-500">Manage X Education CSV ingestion, validation status, and user profile</p>
      </div>

      {notice.message && (
        <Notification type={notice.type} message={notice.message} onClose={() => setNotice({ type: '', message: '' })} />
      )}

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
        <div className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm">
          <h3 className="text-sm font-semibold text-slate-900">Dataset Status (X Education Leads.csv)</h3>
          <dl className="mt-4 space-y-2 text-sm">
            <div className="flex justify-between">
              <dt className="text-slate-500">CSV File Present</dt>
              <dd className="font-semibold text-slate-900">{status?.dataset_present ? 'Yes' : 'Missing'}</dd>
            </div>
            <div className="flex justify-between">
              <dt className="text-slate-500">Leads in Database</dt>
              <dd className="font-semibold text-teal-700">{status?.db_lead_count?.toLocaleString()}</dd>
            </div>
            <div className="flex justify-between">
              <dt className="text-slate-500">ML Artifacts Ready</dt>
              <dd className="font-semibold text-slate-900">{status?.model_ready ? 'Ready' : 'Pending Training'}</dd>
            </div>
          </dl>

          <label className="mt-5 flex cursor-pointer items-center justify-center gap-2 rounded-xl border-2 border-dashed border-teal-300 bg-teal-50/40 px-4 py-5 text-sm font-semibold text-teal-800 hover:bg-teal-50">
            <UploadCloud className="h-5 w-5" />
            <span>{uploading ? 'Uploading & Validating...' : 'Upload / Replace Leads.csv (37 columns)'}</span>
            <input type="file" accept=".csv" onChange={handleUpload} disabled={uploading} className="hidden" />
          </label>
        </div>

        <div className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm">
          <h3 className="text-sm font-semibold text-slate-900">Authenticated User</h3>
          <dl className="mt-4 space-y-2 text-sm">
            <div className="flex justify-between">
              <dt className="text-slate-500">Name</dt>
              <dd className="font-semibold text-slate-900">{user?.full_name}</dd>
            </div>
            <div className="flex justify-between">
              <dt className="text-slate-500">Email</dt>
              <dd className="font-semibold text-slate-900">{user?.email}</dd>
            </div>
            <div className="flex justify-between">
              <dt className="text-slate-500">Role</dt>
              <dd className="font-semibold uppercase text-teal-700">{user?.role}</dd>
            </div>
          </dl>
        </div>
      </div>
    </div>
  );
}
