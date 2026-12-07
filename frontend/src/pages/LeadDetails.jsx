import React, { useEffect, useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import { ArrowLeft } from 'lucide-react';
import { leadService } from '../services/leadService';
import LeadDetailsCard from '../components/leads/LeadDetails';
import LeadForm from '../components/leads/LeadForm';
import Loader from '../components/common/Loader';
import Notification from '../components/common/Notification';
import { formatDateTime } from '../utils/formatters';

export default function LeadDetailsPage() {
  const { id } = useParams();
  const [detail, setDetail] = useState(null);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [activityNote, setActivityNote] = useState('');
  const [followUpStatus, setFollowUpStatus] = useState('Contacted');
  const [notice, setNotice] = useState({ type: '', message: '' });

  const loadDetail = async () => {
    setLoading(true);
    try {
      const res = await leadService.getLeadDetails(id);
      setDetail(res);
      setFollowUpStatus(res.lead.follow_up_status || 'Contacted');
    } catch (err) {
      setNotice({ type: 'error', message: err.response?.data?.detail || 'Failed to load lead.' });
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadDetail();
  }, [id]);

  const handleUpdateLead = async (payload) => {
    setSaving(true);
    try {
      await leadService.updateLead(id, payload);
      setNotice({ type: 'success', message: 'Lead updated and re-scored with active model.' });
      await loadDetail();
    } catch (err) {
      setNotice({ type: 'error', message: err.response?.data?.detail || 'Update failed.' });
    } finally {
      setSaving(false);
    }
  };

  const handleLogFollowUp = async (e) => {
    e.preventDefault();
    if (!activityNote.trim()) return;
    try {
      await leadService.addActivity(id, {
        action: 'SALES_FOLLOW_UP',
        details: activityNote.trim(),
        follow_up_status: followUpStatus,
      });
      setActivityNote('');
      setNotice({ type: 'success', message: 'Sales follow-up recorded.' });
      await loadDetail();
    } catch (err) {
      setNotice({ type: 'error', message: err.response?.data?.detail || 'Could not log activity.' });
    }
  };

  if (loading) return <Loader label="Loading lead intelligence..." />;

  return (
    <div className="space-y-6">
      <Link to="/leads" className="inline-flex items-center gap-1.5 text-sm font-medium text-teal-700 hover:underline">
        <ArrowLeft className="h-4 w-4" /> Back to Leads
      </Link>

      {notice.message && (
        <Notification type={notice.type} message={notice.message} onClose={() => setNotice({ type: '', message: '' })} />
      )}

      <LeadDetailsCard lead={detail?.lead} explanation={detail?.explanation || []} />

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
        <div className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm">
          <h3 className="text-sm font-semibold text-slate-900">Record Sales Follow-Up</h3>
          <form onSubmit={handleLogFollowUp} className="mt-4 space-y-3">
            <div>
              <label className="block text-xs font-semibold text-slate-700">Pipeline Stage</label>
              <select
                value={followUpStatus}
                onChange={(e) => setFollowUpStatus(e.target.value)}
                className="mt-1 w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm"
              >
                <option value="New">New</option>
                <option value="Contacted">Contacted</option>
                <option value="Counselling Scheduled">Counselling Scheduled</option>
                <option value="Converted">Converted</option>
                <option value="Not Interested">Not Interested</option>
              </select>
            </div>
            <div>
              <label className="block text-xs font-semibold text-slate-700">Call / Email Notes</label>
              <textarea
                rows={3}
                value={activityNote}
                onChange={(e) => setActivityNote(e.target.value)}
                placeholder="Spoke with student regarding course curriculum and EMI options..."
                className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
              />
            </div>
            <button
              type="submit"
              className="rounded-lg bg-teal-600 px-4 py-2 text-sm font-semibold text-white hover:bg-teal-700"
            >
              Log Follow-Up Activity
            </button>
          </form>

          <div className="mt-6 border-t border-slate-100 pt-4">
            <h4 className="text-xs font-semibold uppercase text-slate-500">Activity Timeline</h4>
            <ul className="mt-3 space-y-2.5 text-xs">
              {(detail?.activity_logs || []).map((log) => (
                <li key={log.id} className="rounded-lg border border-slate-100 bg-slate-50 p-2.5">
                  <div className="flex justify-between font-semibold text-slate-800">
                    <span>{log.action}</span>
                    <span className="text-slate-400">{formatDateTime(log.created_at)}</span>
                  </div>
                  <p className="mt-1 text-slate-600">{log.details}</p>
                </li>
              ))}
            </ul>
          </div>
        </div>

        <div className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm">
          <h3 className="mb-4 text-sm font-semibold text-slate-900">Update Lead Attributes & Re-Score</h3>
          {detail?.lead && (
            <LeadForm
              initialValues={detail.lead}
              onSubmit={handleUpdateLead}
              loading={saving}
              submitLabel="Update & Re-Score"
            />
          )}
        </div>
      </div>
    </div>
  );
}
