import React, { useState } from 'react';
import { BrainCircuit, Globe } from 'lucide-react';
import { leadService } from '../services/leadService';
import LeadForm from '../components/leads/LeadForm';
import LeadScoreBadge from '../components/leads/LeadScoreBadge';
import Notification from '../components/common/Notification';
import { formatPercent } from '../utils/formatters';

export default function LeadScoring() {
  const [mode, setMode] = useState('predict'); // 'predict' | 'web_enquiry'
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [notice, setNotice] = useState({ type: '', message: '' });

  const handleScore = async (payload) => {
    setLoading(true);
    setNotice({ type: '', message: '' });
    try {
      if (mode === 'web_enquiry') {
        const res = await leadService.submitWebEnquiry(payload);
        setResult(res.prediction);
        setNotice({
          type: 'success',
          message: `Simulated student web enquiry stored as Lead #${res.lead.lead_number} and prioritized for sales review.`,
        });
      } else {
        const res = await leadService.predictLead({ ...payload, save_to_crm: false });
        setResult(res);
      }
    } catch (err) {
      setNotice({ type: 'error', message: err.response?.data?.detail || 'Prediction failed.' });
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h2 className="text-xl font-bold text-slate-900">AI Lead Scoring & Real-World Enquiry Simulator</h2>
          <p className="text-xs text-slate-500">
            Score prospective students in real time or simulate a website enquiry entering the X Education CRM
          </p>
        </div>
        <div className="inline-flex rounded-lg border border-slate-200 bg-white p-1">
          <button
            type="button"
            onClick={() => setMode('predict')}
            className={`inline-flex items-center gap-1.5 rounded-md px-3 py-1.5 text-xs font-semibold ${
              mode === 'predict' ? 'bg-teal-600 text-white' : 'text-slate-600 hover:bg-slate-100'
            }`}
          >
            <BrainCircuit className="h-3.5 w-3.5" /> Instant AI Scoring
          </button>
          <button
            type="button"
            onClick={() => setMode('web_enquiry')}
            className={`inline-flex items-center gap-1.5 rounded-md px-3 py-1.5 text-xs font-semibold ${
              mode === 'web_enquiry' ? 'bg-teal-600 text-white' : 'text-slate-600 hover:bg-slate-100'
            }`}
          >
            <Globe className="h-3.5 w-3.5" /> Simulated Website Enquiry
          </button>
        </div>
      </div>

      {notice.message && (
        <Notification type={notice.type} message={notice.message} onClose={() => setNotice({ type: '', message: '' })} />
      )}

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-3">
        <div className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm lg:col-span-2">
          <h3 className="mb-4 text-sm font-semibold text-slate-900">
            {mode === 'web_enquiry'
              ? 'Prospective Student Website Enquiry Form (Demo Workflow)'
              : 'Lead Feature Input'}
          </h3>
          <LeadForm
            onSubmit={handleScore}
            loading={loading}
            requireContact={mode === 'web_enquiry'}
            submitLabel={mode === 'web_enquiry' ? 'Submit Web Enquiry & Score' : 'Predict Conversion Score'}
          />
        </div>

        <div className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm">
          <h3 className="text-sm font-semibold text-slate-900">Prediction Output</h3>
          {!result ? (
            <p className="mt-4 text-xs text-slate-500">
              Submit lead attributes on the left to compute conversion probability, 0–100 score, segment, and SHAP feature explanations.
            </p>
          ) : (
            <div className="mt-4 space-y-5">
              <div className="rounded-xl border border-teal-200 bg-teal-50/70 p-4 text-center">
                <p className="text-xs font-semibold uppercase text-teal-700">Lead Score</p>
                <p className="mt-1 text-4xl font-extrabold text-teal-900">{result.lead_score}</p>
                <div className="mt-2">
                  <LeadScoreBadge category={result.lead_category} />
                </div>
                <p className="mt-2 text-xs text-slate-600">
                  Conversion Probability: <strong>{formatPercent(result.conversion_probability)}</strong>
                </p>
                <p className="mt-1 text-[11px] text-slate-500">
                  {result.algorithm} ({result.model_version})
                </p>
              </div>

              <div>
                <h4 className="text-xs font-semibold uppercase text-slate-500">Top Contributing Features</h4>
                <div className="mt-2.5 space-y-2">
                  {(result.top_contributing_features || []).map((feat, i) => (
                    <div key={i} className="flex items-center justify-between rounded-lg bg-slate-50 px-3 py-2 text-xs">
                      <span className="font-medium text-slate-800">{feat.feature}</span>
                      <span className={feat.direction === 'positive' ? 'font-semibold text-teal-700' : 'font-semibold text-rose-600'}>
                        {feat.impact >= 0 ? `+${feat.impact}` : feat.impact}
                      </span>
                    </div>
                  ))}
                </div>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
