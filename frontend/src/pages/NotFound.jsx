import React from 'react';
import { Link } from 'react-router-dom';

export default function NotFound() {
  return (
    <div className="flex min-h-[60vh] flex-col items-center justify-center text-center">
      <p className="text-5xl font-extrabold text-teal-600">404</p>
      <h2 className="mt-2 text-xl font-bold text-slate-900">Page not found</h2>
      <p className="mt-1 text-sm text-slate-500">The requested SmartLead AI view does not exist.</p>
      <Link to="/" className="mt-5 rounded-lg bg-teal-600 px-4 py-2 text-sm font-semibold text-white hover:bg-teal-700">
        Return to Dashboard
      </Link>
    </div>
  );
}
