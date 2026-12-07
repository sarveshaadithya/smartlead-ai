import React from 'react';

export default function LeadScoreBadge({ score, category }) {
  const label = category || 'Unscored';
  let styles = 'bg-slate-100 text-slate-700 border-slate-200';
  if (label === 'High Potential') {
    styles = 'bg-teal-50 text-teal-800 border-teal-200';
  } else if (label === 'Medium Potential') {
    styles = 'bg-amber-50 text-amber-800 border-amber-200';
  } else if (label === 'Low Potential') {
    styles = 'bg-rose-50 text-rose-800 border-rose-200';
  }

  return (
    <span className={`inline-flex items-center gap-1.5 rounded-full border px-2.5 py-0.5 text-xs font-semibold ${styles}`}>
      {score !== null && score !== undefined && <span>{score}/100</span>}
      <span>{label}</span>
    </span>
  );
}
