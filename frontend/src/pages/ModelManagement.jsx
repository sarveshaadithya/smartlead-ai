import React, { useEffect, useState } from 'react';
import { RefreshCw } from 'lucide-react';
import { analyticsService } from '../services/analyticsService';
import { useAuth } from '../hooks/useAuth';
import Loader from '../components/common/Loader';
import Notification from '../components/common/Notification';
import { formatDateTime } from '../utils/formatters';

export default function ModelManagement() {
  const { user } = useAuth();
  const [versions, setVersions] = useState([]);
  const [loading, setLoading] = useState(true);
  const [retraining, setRetraining] = useState(false);
  const [notice, setNotice] = useState({ type: '', message: '' });

  const canRetrain = user?.role === 'admin' || user?.role === 'manager';

  const loadModels = async () => {
    setLoading(true);
    try {
      const list = await analyticsService.listModels();
      setVersions(list);
    } catch (err) {
      setNotice({ type: 'error', message: err.response?.data?.detail || 'Failed to load model versions.' });
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadModels();
  }, []);

  const handleRetrain = async () => {
    setRetraining(true);
    setNotice({ type: '', message: '' });
    try {
      const res = await analyticsService.retrainModels();
      setNotice({
        type: 'success',
        message: `${res.message} Winner: ${res.summary.name} (Test ROC-AUC: ${res.summary.test_metrics.roc_auc}).`,
      });
      await loadModels();
    } catch (err) {
      setNotice({ type: 'error', message: err.response?.data?.detail || 'Retraining failed.' });
    } finally {
      setRetraining(false);
    }
  };

  if (loading) return <Loader label="Loading model registry..." />;

  const active = versions.find((v) => v.is_active) || versions[0];

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h2 className="text-xl font-bold text-slate-900">Model Management & Registry</h2>
          <p className="text-xs text-slate-500">Track deployed model versions, validation metrics, and trigger retraining</p>
        </div>
        {canRetrain && (
          <button
            type="button"
            disabled={retraining}
            onClick={handleRetrain}
            className="inline-flex items-center gap-2 rounded-lg bg-teal-600 px-4 py-2 text-sm font-semibold text-white hover:bg-teal-700 disabled:opacity-50"
          >
            <RefreshCw className={`h-4 w-4 ${retraining ? 'animate-spin' : ''}`} />
            {retraining ? 'Retraining 5 Models...' : 'Retrain Models'}
          </button>
        )}
      </div>

      {notice.message && (
        <Notification type={notice.type} message={notice.message} onClose={() => setNotice({ type: '', message: '' })} />
      )}

      {active && (
        <div className="rounded-xl border border-teal-200 bg-white p-6 shadow-sm">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <div>
              <span className="rounded-full bg-teal-50 px-2.5 py-0.5 text-xs font-semibold text-teal-700">
                Active Production Model
              </span>
              <h3 className="mt-2 text-lg font-bold text-slate-900">
                {active.algorithm} ({active.version})
              </h3>
              <p className="text-xs text-slate-500">
                Trained {formatDateTime(active.trained_at)} • {active.training_rows.toLocaleString()} training rows • {active.feature_count} features
              </p>
            </div>
            <div className="grid grid-cols-2 gap-4 text-center sm:grid-cols-5">
              {[
                ['ROC-AUC', active.roc_auc],
                ['Accuracy', `${(active.accuracy * 100).toFixed(1)}%`],
                ['Precision', `${(active.precision_score * 100).toFixed(1)}%`],
                ['Recall', `${(active.recall_score * 100).toFixed(1)}%`],
                ['F1 Score', `${(active.f1_score * 100).toFixed(1)}%`],
              ].map(([label, val]) => (
                <div key={label} className="rounded-lg bg-slate-50 px-3 py-2">
                  <div className="text-[11px] font-medium text-slate-500">{label}</div>
                  <div className="text-base font-bold text-teal-700">{val}</div>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}

      <div className="overflow-hidden rounded-xl border border-slate-200 bg-white shadow-sm">
        <div className="border-b border-slate-200 px-5 py-3.5">
          <h3 className="text-sm font-semibold text-slate-900">Model Version History</h3>
        </div>
        <div className="overflow-x-auto">
          <table className="min-w-full divide-y divide-slate-200 text-left text-sm">
            <thead className="bg-slate-50 text-xs font-semibold uppercase text-slate-500">
              <tr>
                <th className="px-4 py-3">Version</th>
                <th className="px-4 py-3">Algorithm</th>
                <th className="px-4 py-3">Test ROC-AUC</th>
                <th className="px-4 py-3">F1</th>
                <th className="px-4 py-3">Accuracy</th>
                <th className="px-4 py-3">Trained At</th>
                <th className="px-4 py-3">Status</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {versions.map((v) => (
                <tr key={v.id}>
                  <td className="px-4 py-3 font-mono text-xs font-semibold text-slate-800">{v.version}</td>
                  <td className="px-4 py-3">{v.algorithm}</td>
                  <td className="px-4 py-3 font-semibold text-teal-700">{v.roc_auc}</td>
                  <td className="px-4 py-3">{(v.f1_score * 100).toFixed(2)}%</td>
                  <td className="px-4 py-3">{(v.accuracy * 100).toFixed(2)}%</td>
                  <td className="px-4 py-3 text-xs text-slate-500">{formatDateTime(v.trained_at)}</td>
                  <td className="px-4 py-3">
                    <span
                      className={`rounded-full px-2.5 py-0.5 text-xs font-semibold ${
                        v.is_active ? 'bg-teal-50 text-teal-700' : 'bg-slate-100 text-slate-600'
                      }`}
                    >
                      {v.is_active ? 'Active' : 'Archived'}
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
