import { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { Sparkles, Ticket } from 'lucide-react';
import { useAuth } from '../context/AuthContext';

export default function LoginPage() {
  const { login } = useAuth();
  const navigate = useNavigate();
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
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
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const fillDemo = (demoEmail, demoPassword) => {
    setEmail(demoEmail);
    setPassword(demoPassword);
    setError('');
  };

  return (
    <div className="mx-auto mt-8 max-w-md overflow-hidden rounded-3xl border border-slate-200 bg-white shadow-xl">
      <div className="bg-gradient-to-r from-slate-900 via-indigo-950 to-violet-950 px-8 py-7 text-white">
        <div className="flex items-center gap-2 text-xs font-bold uppercase tracking-wider text-indigo-300">
          <Ticket className="h-4 w-4" />
          Eventra Access
        </div>
        <h1 className="mt-2 text-2xl font-extrabold">Welcome back</h1>
        <p className="mt-1 text-sm text-slate-300">Sign in to book tickets and manage your passes.</p>
      </div>

      <div className="p-8">
        {error && (
          <div className="mb-4 rounded-xl border border-red-200 bg-red-50 px-4 py-3 text-sm font-medium text-red-700">
            {error}
          </div>
        )}

        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <label className="block text-sm font-semibold text-slate-700">Email</label>
            <input
              type="email"
              required
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              className="mt-1.5 w-full rounded-xl border border-slate-300 px-3.5 py-2.5 text-sm focus:border-indigo-500 focus:outline-none focus:ring-2 focus:ring-indigo-500/20"
              placeholder="you@example.com"
            />
          </div>
          <div>
            <label className="block text-sm font-semibold text-slate-700">Password</label>
            <input
              type="password"
              required
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              className="mt-1.5 w-full rounded-xl border border-slate-300 px-3.5 py-2.5 text-sm focus:border-indigo-500 focus:outline-none focus:ring-2 focus:ring-indigo-500/20"
              placeholder="••••••••"
            />
          </div>
          <button
            type="submit"
            disabled={loading}
            className="w-full rounded-xl bg-gradient-to-r from-indigo-600 to-violet-600 py-3 text-sm font-bold text-white shadow-md shadow-indigo-500/25 transition hover:from-indigo-700 hover:to-violet-700 disabled:opacity-50"
          >
            {loading ? 'Signing in...' : 'Sign In'}
          </button>
        </form>

        <div className="mt-6 rounded-2xl border border-slate-200 bg-slate-50 p-4">
          <p className="flex items-center gap-1.5 text-xs font-bold uppercase tracking-wider text-slate-500">
            <Sparkles className="h-3.5 w-3.5 text-indigo-500" />
            Quick Fill Demo Accounts
          </p>
          <div className="mt-2.5 grid grid-cols-3 gap-2 text-xs font-semibold">
            <button
              type="button"
              onClick={() => fillDemo('admin@eventra.com', 'adminpassword')}
              className="rounded-lg border border-slate-200 bg-white py-1.5 text-slate-700 hover:border-indigo-300 hover:text-indigo-600"
            >
              Admin
            </button>
            <button
              type="button"
              onClick={() => fillDemo('org@eventra.com', 'orgpassword')}
              className="rounded-lg border border-slate-200 bg-white py-1.5 text-slate-700 hover:border-indigo-300 hover:text-indigo-600"
            >
              Organizer
            </button>
            <button
              type="button"
              onClick={() => fillDemo('customer@eventra.com', 'customerpassword')}
              className="rounded-lg border border-slate-200 bg-white py-1.5 text-slate-700 hover:border-indigo-300 hover:text-indigo-600"
            >
              Customer
            </button>
          </div>
        </div>

        <p className="mt-5 text-center text-sm text-slate-600">
          New to Eventra?{' '}
          <Link to="/register" className="font-bold text-indigo-600 hover:underline">
            Create an account
          </Link>
        </p>
      </div>
    </div>
  );
}
