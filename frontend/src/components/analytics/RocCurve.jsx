import React from 'react';
import { CartesianGrid, Line, LineChart, ReferenceLine, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts';

export default function RocCurve({ points = [], auc }) {
  return (
    <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
      <h3 className="text-sm font-semibold text-slate-900">ROC Curve (Holdout Test AUC = {auc ?? '—'})</h3>
      <p className="mt-0.5 text-xs text-slate-500">True Positive Rate vs False Positive Rate across score thresholds</p>
      <div className="mt-4 h-64">
        <ResponsiveContainer width="100%" height="100%">
          <LineChart data={points} margin={{ top: 8, right: 16, left: -12, bottom: 8 }}>
            <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
            <XAxis dataKey="fpr" type="number" domain={[0, 1]} tick={{ fontSize: 11 }} label={{ value: 'FPR', position: 'insideBottom', offset: -4, fontSize: 11 }} />
            <YAxis dataKey="tpr" type="number" domain={[0, 1]} tick={{ fontSize: 11 }} />
            <Tooltip />
            <ReferenceLine segment={[{ x: 0, y: 0 }, { x: 1, y: 1 }]} stroke="#94a3b8" strokeDasharray="4 4" />
            <Line type="monotone" dataKey="tpr" name="TPR" stroke="#0d9488" strokeWidth={2.5} dot={false} />
          </LineChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}
