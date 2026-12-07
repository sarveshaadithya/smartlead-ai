import React from 'react';

export default function ModelMetrics({ candidates = [], selectedModel }) {
  return (
    <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div>
          <h3 className="text-sm font-semibold text-slate-900">ML Model Comparison (Validation & 5-Fold CV)</h3>
          <p className="text-xs text-slate-500">
            Selected winner: <strong className="text-teal-700">{selectedModel?.name || '—'}</strong> (Test ROC-AUC:{' '}
            {selectedModel?.test_metrics?.roc_auc ?? '—'})
          </p>
        </div>
      </div>

      <div className="mt-4 overflow-x-auto">
        <table className="min-w-full divide-y divide-slate-200 text-left text-sm">
          <thead className="bg-slate-50 text-xs font-semibold uppercase text-slate-500">
            <tr>
              <th className="px-3 py-2.5">Model</th>
              <th className="px-3 py-2.5">Val Accuracy</th>
              <th className="px-3 py-2.5">Val Precision</th>
              <th className="px-3 py-2.5">Val Recall</th>
              <th className="px-3 py-2.5">Val F1</th>
              <th className="px-3 py-2.5">Val ROC-AUC</th>
              <th className="px-3 py-2.5">5-Fold CV AUC</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-100">
            {candidates.map((m) => {
              const isWinner = selectedModel?.key === m.key;
              return (
                <tr key={m.key} className={isWinner ? 'bg-teal-50/50 font-medium' : ''}>
                  <td className="px-3 py-2.5 text-slate-900">
                    {m.name} {isWinner && <span className="ml-1 rounded bg-teal-600 px-1.5 py-0.5 text-[10px] text-white">Selected</span>}
                  </td>
                  <td className="px-3 py-2.5">{(m.val_metrics.accuracy * 100).toFixed(2)}%</td>
                  <td className="px-3 py-2.5">{(m.val_metrics.precision * 100).toFixed(2)}%</td>
                  <td className="px-3 py-2.5">{(m.val_metrics.recall * 100).toFixed(2)}%</td>
                  <td className="px-3 py-2.5">{(m.val_metrics.f1_score * 100).toFixed(2)}%</td>
                  <td className="px-3 py-2.5 font-semibold text-teal-700">{m.val_metrics.roc_auc}</td>
                  <td className="px-3 py-2.5">{m.cv_metrics.cv_roc_auc_mean} ± {m.cv_metrics.cv_roc_auc_std}</td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
    </div>
  );
}
