import React from 'react';
import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts';

export default function FeatureImportance({ items = [], title = 'Top Global Feature Importance' }) {
  const top10 = items.slice(0, 10).map((item) => ({
    name: item.feature.length > 26 ? `${item.feature.slice(0, 24)}…` : item.feature,
    value: Number(((item.importance ?? item.mean_abs_shap ?? 0) * 100).toFixed(2)),
  }));

  return (
    <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-sm">
      <h3 className="text-sm font-semibold text-slate-900">{title}</h3>
      <p className="mt-0.5 text-xs text-slate-500">Relative predictive contribution across model features</p>
      <div className="mt-4 h-72">
        <ResponsiveContainer width="100%" height="100%">
          <BarChart layout="vertical" data={top10} margin={{ top: 4, right: 20, left: 10, bottom: 4 }}>
            <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
            <XAxis type="number" tick={{ fontSize: 11 }} />
            <YAxis dataKey="name" type="category" width={160} tick={{ fontSize: 11 }} />
            <Tooltip />
            <Bar dataKey="value" name="Impact" fill="#0f766e" radius={[0, 4, 4, 0]} />
          </BarChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}
