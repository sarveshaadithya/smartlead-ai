import React from 'react';

export default function ConfusionMatrix({ matrix }) {
  const tn = matrix?.[0]?.[0] ?? 0;
  const fp = matrix?.[0]?.[1] ?? 0;
  const fn = matrix?.[1]?.[0] ?? 0;
  const tp = matrix?.[1]?.[1] ?? 0;

  return (
    <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
      <h3 className="text-sm font-semibold text-slate-900">Holdout Test Confusion Matrix</h3>
      <p className="mt-0.5 text-xs text-slate-500">Evaluated once on the held-out 15% test split</p>
      <div className="mt-4 grid grid-cols-2 gap-3 text-center">
        <div className="rounded-lg border border-teal-200 bg-teal-50 p-4">
          <p className="text-xs font-medium text-teal-700">True Negative (TN)</p>
          <p className="mt-1 text-2xl font-bold text-teal-900">{tn.toLocaleString()}</p>
        </div>
        <div className="rounded-lg border border-amber-200 bg-amber-50 p-4">
          <p className="text-xs font-medium text-amber-700">False Positive (FP)</p>
          <p className="mt-1 text-2xl font-bold text-amber-900">{fp.toLocaleString()}</p>
        </div>
        <div className="rounded-lg border border-rose-200 bg-rose-50 p-4">
          <p className="text-xs font-medium text-rose-700">False Negative (FN)</p>
          <p className="mt-1 text-2xl font-bold text-rose-900">{fn.toLocaleString()}</p>
        </div>
        <div className="rounded-lg border border-emerald-200 bg-emerald-50 p-4">
          <p className="text-xs font-medium text-emerald-700">True Positive (TP)</p>
          <p className="mt-1 text-2xl font-bold text-emerald-900">{tp.toLocaleString()}</p>
        </div>
      </div>
    </div>
  );
}
