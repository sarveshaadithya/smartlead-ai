import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useAuth } from '../hooks/useAuth';
import Notification from '../components/common/Notification';

export default function Login() {
  const { login } = useAuth();
  const navigate = useNavigate();
  const [email, setEmail] = useState('admin@smartlead.demo');
  const [password, setPassword] = useState('AdminDemo#2026');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setLoading(true);
    try {
      await login(email, password);
      navigate('/');
    } catch (err) {
      setError(err.response?.data?.detail || 'Invalid credentials.');
    } finally {
      setLoading(false);
    }
  };

  const fillDemo = (demoEmail, demoPassword) => {
    setEmail(demoEmail);
    setPassword(demoPassword);
  };

  return (
    <div className="flex min-h-screen items-center justify-center bg-gradient-to-br from-teal-50 via-white to-slate-100 p-4">
      <div className="w-full max-w-md rounded-2xl border border-slate-200 bg-white p-8 shadow-lg">
        <div className="flex items-center gap-3">
          <img src="/logo.svg" alt="SmartLead AI" className="h-10 w-10" />
          <div>
            <h1 className="text-xl font-bold text-slate-900">SmartLead AI</h1>
            <p className="text-xs font-medium text-teal-600">X Education Lead Scoring Platform</p>
          </div>
        </div>

        <h2 className="mt-6 text-lg font-semibold text-slate-900">Sign in to your workspace</h2>
        <p className="mt-1 text-xs text-slate-500">Use a fictional demo account below or register a new sales account.</p>

        <div className="mt-4">{error && <Notification type="error" message={error} onClose={() => setError('')} />}</div>

        <form onSubmit={handleSubmit} className="mt-4 space-y-4">
          <div>
            <label className="block text-xs font-semibold text-slate-700">Email Address</label>
            <input
              type="email"
              required
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm focus:border-teal-500 focus:outline-none focus:ring-2 focus:ring-teal-500/20"
            />
          </div>
          <div>
            <label className="block text-xs font-semibold text-slate-700">Password</label>
            <input
              type="password"
              required
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm focus:border-teal-500 focus:outline-none focus:ring-2 focus:ring-teal-500/20"
            />
          </div>

          <button
            type="submit"
            disabled={loading}
            className="w-full rounded-lg bg-teal-600 py-2.5 text-sm font-semibold text-white shadow-sm hover:bg-teal-700 disabled:opacity-50"
          >
            {loading ? 'Signing in...' : 'Sign In'}
          </button>
        </form>

        <div className="mt-5 rounded-xl border border-slate-200 bg-slate-50 p-3.5 text-xs">
          <p className="font-semibold text-slate-700">Fictional Demo Accounts:</p>
          <div className="mt-2 flex flex-wrap gap-2">
            <button
              type="button"
              onClick={() => fillDemo('admin@smartlead.demo', 'AdminDemo#2026')}
              className="rounded border border-teal-200 bg-white px-2.5 py-1 font-medium text-teal-700 hover:bg-teal-50"
            >
              Demo Admin
            </button>
            <button
              type="button"
              onClick={() => fillDemo('manager@smartlead.demo', 'ManagerDemo#2026')}
              className="rounded border border-teal-200 bg-white px-2.5 py-1 font-medium text-teal-700 hover:bg-teal-50"
            >
              Demo Manager
            </button>
            <button
              type="button"
              onClick={() => fillDemo('sales@smartlead.demo', 'SalesDemo#2026')}
              className="rounded border border-teal-200 bg-white px-2.5 py-1 font-medium text-teal-700 hover:bg-teal-50"
            >
              Demo Sales Rep
            </button>
          </div>
        </div>

        <p className="mt-5 text-center text-xs text-slate-600">
          Need an account?{' '}
          <Link to="/register" className="font-semibold text-teal-700 hover:underline">
            Register here
          </Link>
        </p>
      </div>
    </div>
  );
}
