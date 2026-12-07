import React, { useState } from 'react';
import { Plus } from 'lucide-react';
import { useLeads } from '../hooks/useLeads';
import { useAuth } from '../hooks/useAuth';
import { leadService } from '../services/leadService';
import SearchBar from '../components/common/SearchBar';
import Pagination from '../components/common/Pagination';
import Loader from '../components/common/Loader';
import Modal from '../components/common/Modal';
import Notification from '../components/common/Notification';
import LeadFilters from '../components/leads/LeadFilters';
import LeadTable from '../components/leads/LeadTable';
import LeadForm from '../components/leads/LeadForm';

export default function Leads() {
  const { user } = useAuth();
  const { data, params, setParams, loading, error, reload } = useLeads();
  const [showAdd, setShowAdd] = useState(false);
  const [deleteTarget, setDeleteTarget] = useState(null);
  const [saving, setSaving] = useState(false);
  const [notice, setNotice] = useState({ type: '', message: '' });

  const canDelete = user?.role === 'admin' || user?.role === 'manager';

  const handleCreateLead = async (payload) => {
    setSaving(true);
    try {
      const created = await leadService.createLead(payload);
      setShowAdd(false);
      setNotice({
        type: 'success',
        message: `Lead #${created.lead_number || created.id} created and scored (${created.lead_score}/100 - ${created.lead_category}).`,
      });
      reload();
    } catch (err) {
      setNotice({ type: 'error', message: err.response?.data?.detail || 'Failed to create lead.' });
    } finally {
      setSaving(false);
    }
  };

  const handleConfirmDelete = async () => {
    if (!deleteTarget) return;
    try {
      await leadService.deleteLead(deleteTarget.id);
      setNotice({ type: 'success', message: `Deleted lead #${deleteTarget.lead_number || deleteTarget.id}.` });
      setDeleteTarget(null);
      reload();
    } catch (err) {
      setNotice({ type: 'error', message: err.response?.data?.detail || 'Delete failed.' });
    }
  };

  return (
    <div className="space-y-5">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h2 className="text-xl font-bold text-slate-900">Lead Management</h2>
          <p className="text-xs text-slate-500">Search, filter, prioritize, and update prospective student leads</p>
        </div>
        <button
          type="button"
          onClick={() => setShowAdd(true)}
          className="inline-flex items-center gap-2 rounded-lg bg-teal-600 px-4 py-2 text-sm font-semibold text-white shadow-sm hover:bg-teal-700"
        >
          <Plus className="h-4 w-4" /> Add New Lead
        </button>
      </div>

      {notice.message && (
        <Notification type={notice.type} message={notice.message} onClose={() => setNotice({ type: '', message: '' })} />
      )}
      {error && <Notification type="error" message={error} />}

      <div className="flex flex-wrap items-center justify-between gap-3 rounded-xl border border-slate-200 bg-white p-4 shadow-sm">
        <SearchBar
          value={params.search || ''}
          onChange={(val) => setParams((p) => ({ ...p, search: val, page: 1 }))}
        />
        <LeadFilters params={params} onChange={setParams} />
      </div>

      <div className="overflow-hidden rounded-xl border border-slate-200 bg-white shadow-sm">
        {loading ? (
          <Loader label="Fetching scored leads..." />
        ) : (
          <>
            <LeadTable leads={data.items} canDelete={canDelete} onDelete={setDeleteTarget} />
            <Pagination
              page={data.page}
              totalPages={data.total_pages}
              total={data.total}
              onPageChange={(page) => setParams((p) => ({ ...p, page }))}
            />
          </>
        )}
      </div>

      <Modal isOpen={showAdd} title="Add New Lead & Compute AI Score" onClose={() => setShowAdd(false)}>
        <LeadForm onSubmit={handleCreateLead} loading={saving} submitLabel="Create & Score Lead" />
      </Modal>

      <Modal
        isOpen={Boolean(deleteTarget)}
        title="Confirm Lead Deletion"
        onClose={() => setDeleteTarget(null)}
        footer={
          <>
            <button
              type="button"
              onClick={() => setDeleteTarget(null)}
              className="rounded-lg border border-slate-300 px-4 py-2 text-xs font-semibold text-slate-700 hover:bg-slate-50"
            >
              Cancel
            </button>
            <button
              type="button"
              onClick={handleConfirmDelete}
              className="rounded-lg bg-rose-600 px-4 py-2 text-xs font-semibold text-white hover:bg-rose-700"
            >
              Delete Lead
            </button>
          </>
        }
      >
        <p>
          Are you sure you want to permanently delete lead{' '}
          <strong>#{deleteTarget?.lead_number || deleteTarget?.id}</strong>? This also removes its prediction history.
        </p>
      </Modal>
    </div>
  );
}
