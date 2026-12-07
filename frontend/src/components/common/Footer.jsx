import React from 'react';

export default function Footer() {
  return (
    <footer className="border-t border-slate-200 bg-white px-6 py-3 text-xs text-slate-500">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <span>SmartLead AI — X Education Lead Conversion Intelligence Platform</span>
        <span>Built with FastAPI, PostgreSQL, XGBoost/Scikit-learn & React</span>
      </div>
    </footer>
  );
}
