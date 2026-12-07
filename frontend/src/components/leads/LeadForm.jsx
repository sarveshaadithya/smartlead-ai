import React, { useState } from 'react';
import { validateLeadInput } from '../../utils/validators';

const DEFAULT_FORM = {
  full_name: '',
  email: '',
  phone: '',
  lead_origin: 'Landing Page Submission',
  lead_source: 'Google',
  total_visits: 4,
  total_time_spent_on_website: 640,
  page_views_per_visit: 3.0,
  last_activity: 'Email Opened',
  current_occupation: 'Working Professional',
  specialization: 'Business Administration',
  city: 'Mumbai',
  do_not_email: 'No',
  do_not_call: 'No',
  free_copy_interview: 'No',
  notes: '',
};

export default function LeadForm({ initialValues = {}, onSubmit, submitLabel = 'Save & Score Lead', loading = false, requireContact = false }) {
  const [form, setForm] = useState({ ...DEFAULT_FORM, ...initialValues });
  const [errors, setErrors] = useState({});

  const updateField = (key, value) => {
    setForm((prev) => ({ ...prev, [key]: value }));
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    const errs = validateLeadInput(form);
    if (requireContact) {
      if (!form.full_name?.trim()) errs.full_name = 'Full name is required.';
      if (!form.email?.trim()) errs.email = 'Email is required.';
    }
    if (Object.keys(errs).length > 0) {
      setErrors(errs);
      return;
    }
    setErrors({});
    onSubmit({
      ...form,
      total_visits: Number(form.total_visits || 0),
      total_time_spent_on_website: Number(form.total_time_spent_on_website || 0),
      page_views_per_visit: Number(form.page_views_per_visit || 0),
    });
  };

  return (
    <form onSubmit={handleSubmit} className="space-y-4">
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
        <div>
          <label className="block text-xs font-semibold text-slate-700">Student Name {requireContact && '*'}</label>
          <input
            type="text"
            value={form.full_name || ''}
            onChange={(e) => updateField('full_name', e.target.value)}
            placeholder="e.g., Ananya Deshmukh"
            className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm focus:border-teal-500 focus:outline-none"
          />
          {errors.full_name && <p className="mt-1 text-xs text-rose-600">{errors.full_name}</p>}
        </div>

        <div>
          <label className="block text-xs font-semibold text-slate-700">Email {requireContact && '*'}</label>
          <input
            type="email"
            value={form.email || ''}
            onChange={(e) => updateField('email', e.target.value)}
            placeholder="student@example.com"
            className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm focus:border-teal-500 focus:outline-none"
          />
          {errors.email && <p className="mt-1 text-xs text-rose-600">{errors.email}</p>}
        </div>

        <div>
          <label className="block text-xs font-semibold text-slate-700">Lead Origin *</label>
          <select
            value={form.lead_origin}
            onChange={(e) => updateField('lead_origin', e.target.value)}
            className="mt-1 w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm focus:border-teal-500 focus:outline-none"
          >
            <option value="Landing Page Submission">Landing Page Submission</option>
            <option value="API">API</option>
            <option value="Lead Add Form">Lead Add Form</option>
            <option value="Lead Import">Lead Import</option>
          </select>
        </div>

        <div>
          <label className="block text-xs font-semibold text-slate-700">Lead Source</label>
          <select
            value={form.lead_source || 'Google'}
            onChange={(e) => updateField('lead_source', e.target.value)}
            className="mt-1 w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm focus:border-teal-500 focus:outline-none"
          >
            <option value="Google">Google</option>
            <option value="Direct Traffic">Direct Traffic</option>
            <option value="Olark Chat">Olark Chat</option>
            <option value="Organic Search">Organic Search</option>
            <option value="Reference">Reference</option>
            <option value="Welingak Website">Welingak Website</option>
            <option value="Referral Sites">Referral Sites</option>
            <option value="Facebook">Facebook</option>
          </select>
        </div>

        <div>
          <label className="block text-xs font-semibold text-slate-700">Total Website Visits</label>
          <input
            type="number"
            min="0"
            value={form.total_visits}
            onChange={(e) => updateField('total_visits', e.target.value)}
            className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm focus:border-teal-500 focus:outline-none"
          />
          {errors.total_visits && <p className="mt-1 text-xs text-rose-600">{errors.total_visits}</p>}
        </div>

        <div>
          <label className="block text-xs font-semibold text-slate-700">Total Time Spent on Website (sec)</label>
          <input
            type="number"
            min="0"
            value={form.total_time_spent_on_website}
            onChange={(e) => updateField('total_time_spent_on_website', e.target.value)}
            className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm focus:border-teal-500 focus:outline-none"
          />
          {errors.total_time_spent_on_website && (
            <p className="mt-1 text-xs text-rose-600">{errors.total_time_spent_on_website}</p>
          )}
        </div>

        <div>
          <label className="block text-xs font-semibold text-slate-700">Page Views Per Visit</label>
          <input
            type="number"
            min="0"
            step="0.1"
            value={form.page_views_per_visit}
            onChange={(e) => updateField('page_views_per_visit', e.target.value)}
            className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm focus:border-teal-500 focus:outline-none"
          />
        </div>

        <div>
          <label className="block text-xs font-semibold text-slate-700">Last Activity</label>
          <select
            value={form.last_activity || 'Email Opened'}
            onChange={(e) => updateField('last_activity', e.target.value)}
            className="mt-1 w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm focus:border-teal-500 focus:outline-none"
          >
            <option value="SMS Sent">SMS Sent</option>
            <option value="Email Opened">Email Opened</option>
            <option value="Page Visited on Website">Page Visited on Website</option>
            <option value="Olark Chat Conversation">Olark Chat Conversation</option>
            <option value="Converted to Lead">Converted to Lead</option>
            <option value="Email Link Clicked">Email Link Clicked</option>
            <option value="Had a Phone Conversation">Had a Phone Conversation</option>
            <option value="Email Bounced">Email Bounced</option>
          </select>
        </div>

        <div>
          <label className="block text-xs font-semibold text-slate-700">Current Occupation</label>
          <select
            value={form.current_occupation || 'Unemployed'}
            onChange={(e) => updateField('current_occupation', e.target.value)}
            className="mt-1 w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm focus:border-teal-500 focus:outline-none"
          >
            <option value="Working Professional">Working Professional</option>
            <option value="Unemployed">Unemployed</option>
            <option value="Student">Student</option>
            <option value="Businessman">Businessman</option>
            <option value="Other">Other</option>
          </select>
        </div>

        <div>
          <label className="block text-xs font-semibold text-slate-700">Do Not Email</label>
          <select
            value={form.do_not_email}
            onChange={(e) => updateField('do_not_email', e.target.value)}
            className="mt-1 w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm focus:border-teal-500 focus:outline-none"
          >
            <option value="No">No</option>
            <option value="Yes">Yes</option>
          </select>
        </div>
      </div>

      <div className="flex justify-end pt-2">
        <button
          type="submit"
          disabled={loading}
          className="rounded-lg bg-teal-600 px-5 py-2.5 text-sm font-semibold text-white shadow-sm hover:bg-teal-700 disabled:opacity-50"
        >
          {loading ? 'Processing...' : submitLabel}
        </button>
      </div>
    </form>
  );
}
