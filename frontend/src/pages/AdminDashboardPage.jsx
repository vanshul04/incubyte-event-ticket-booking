import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import {
  Calendar,
  CheckCircle2,
  IndianRupee,
  Plus,
  Power,
  Ticket,
  Trash2,
  XCircle,
} from 'lucide-react';
import { apiRequest } from '../api/client';
import { useAuth } from '../context/AuthContext';
import { formatINR } from '../utils/currency';

export default function AdminDashboardPage() {
  const { user } = useAuth();
  const isAdmin = user?.role === 'ADMIN';
  const [stats, setStats] = useState(null);
  const [bookings, setBookings] = useState([]);
  const [activeTab, setActiveTab] = useState('events');
  const [error, setError] = useState('');

  const loadData = async () => {
    setError('');
    try {
      if (isAdmin) {
        const [statsData, bookingsData] = await Promise.all([
          apiRequest('/admin/stats'),
          apiRequest('/admin/bookings'),
        ]);
        setStats(statsData);
        setBookings(bookingsData);
      } else {
        const eventsData = await apiRequest('/events?include_past=true');
        setStats({
          total_events: eventsData.length,
          active_events: eventsData.filter((e) => e.status === 'ACTIVE').length,
          confirmed_bookings: null,
          cancelled_bookings: null,
          total_revenue: null,
          events: eventsData.map((e) => ({
            event_id: e.id,
            event_code: e.event_code,
            title: e.title,
            total_seats: e.total_seats,
            available_seats: e.available_seats,
            booked_seats: Math.max(0, e.total_seats - e.available_seats),
            revenue: null,
            status: e.status,
          })),
        });
      }
    } catch (err) {
      setError(err.message);
    }
  };

  useEffect(() => {
    loadData();
  }, [isAdmin]);

  const handleAddSeats = async (eventId) => {
    setError('');
    try {
      await apiRequest(`/events/${eventId}/seats/add`, {
        method: 'POST',
        body: JSON.stringify({ additional_seats: 10 }),
      });
      loadData();
    } catch (err) {
      setError(err.message);
    }
  };

  const handleToggleStatus = async (eventId, currentStatus) => {
    setError('');
    const nextStatus = currentStatus === 'ACTIVE' ? 'CANCELLED' : 'ACTIVE';
    try {
      await apiRequest(`/events/${eventId}/availability`, {
        method: 'PATCH',
        body: JSON.stringify({ status: nextStatus }),
      });
      loadData();
    } catch (err) {
      setError(err.message);
    }
  };

  const handleDelete = async (eventId) => {
    if (!window.confirm('Delete this event permanently?')) return;
    setError('');
    try {
      await apiRequest(`/events/${eventId}`, { method: 'DELETE' });
      loadData();
    } catch (err) {
      setError(err.message);
    }
  };

  if (!stats && error) {
    return <div className="rounded-2xl bg-red-50 p-6 text-red-700">{error}</div>;
  }
  if (!stats) {
    return (
      <div className="space-y-6">
        <div className="grid gap-4 sm:grid-cols-5">
          {[1, 2, 3, 4, 5].map((n) => (
            <div key={n} className="h-24 animate-pulse rounded-2xl bg-slate-200" />
          ))}
        </div>
        <div className="h-64 animate-pulse rounded-3xl bg-slate-200" />
      </div>
    );
  }

  return (
    <div className="space-y-8">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-extrabold tracking-tight text-slate-900 sm:text-3xl">
            {isAdmin ? 'Admin Command Center' : 'Organizer Event Studio'}
          </h1>
          <p className="mt-1 text-sm text-slate-500">
            Manage event inventory, seat allocations, availability, and INR revenue.
          </p>
        </div>
        <Link
          to="/admin/events/new"
          className="inline-flex items-center gap-2 rounded-xl bg-gradient-to-r from-indigo-600 to-violet-600 px-5 py-2.5 text-sm font-bold text-white shadow-sm shadow-indigo-500/25 hover:from-indigo-700 hover:to-violet-700"
        >
          <Plus className="h-4 w-4" />
          Create Event
        </Link>
      </div>

      {error && (
        <div className="rounded-2xl border border-red-200 bg-red-50 p-4 text-sm text-red-700">{error}</div>
      )}

      {/* KPI Cards */}
      <div className={`grid gap-4 ${isAdmin ? 'sm:grid-cols-2 lg:grid-cols-5' : 'sm:grid-cols-2'}`}>
        <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
          <div className="flex items-center justify-between">
            <span className="text-xs font-semibold uppercase tracking-wider text-slate-400">Total Events</span>
            <Calendar className="h-4 w-4 text-slate-400" />
          </div>
          <p className="mt-2 text-3xl font-extrabold text-slate-900">{stats.total_events}</p>
        </div>
        <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
          <div className="flex items-center justify-between">
            <span className="text-xs font-semibold uppercase tracking-wider text-slate-400">Active</span>
            <CheckCircle2 className="h-4 w-4 text-emerald-500" />
          </div>
          <p className="mt-2 text-3xl font-extrabold text-emerald-600">{stats.active_events}</p>
        </div>
        {isAdmin && (
          <>
            <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
              <div className="flex items-center justify-between">
                <span className="text-xs font-semibold uppercase tracking-wider text-slate-400">Confirmed</span>
                <Ticket className="h-4 w-4 text-indigo-500" />
              </div>
              <p className="mt-2 text-3xl font-extrabold text-indigo-600">{stats.confirmed_bookings}</p>
            </div>
            <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
              <div className="flex items-center justify-between">
                <span className="text-xs font-semibold uppercase tracking-wider text-slate-400">Cancelled</span>
                <XCircle className="h-4 w-4 text-slate-400" />
              </div>
              <p className="mt-2 text-3xl font-extrabold text-slate-600">{stats.cancelled_bookings}</p>
            </div>
            <div className="rounded-2xl bg-gradient-to-br from-slate-900 to-indigo-950 p-5 text-white shadow-sm">
              <div className="flex items-center justify-between">
                <span className="text-xs font-semibold uppercase tracking-wider text-indigo-200">Gross Revenue</span>
                <IndianRupee className="h-4 w-4 text-amber-300" />
              </div>
              <p className="mt-2 text-3xl font-extrabold">{formatINR(stats.total_revenue)}</p>
            </div>
          </>
        )}
      </div>

      {isAdmin && (
        <div className="flex gap-2 border-b border-slate-200">
          <button
            type="button"
            onClick={() => setActiveTab('events')}
            className={`border-b-2 px-4 py-2.5 text-sm font-bold transition ${
              activeTab === 'events'
                ? 'border-indigo-600 text-indigo-600'
                : 'border-transparent text-slate-500 hover:text-slate-800'
            }`}
          >
            Events ({stats.events.length})
          </button>
          <button
            type="button"
            onClick={() => setActiveTab('bookings')}
            className={`border-b-2 px-4 py-2.5 text-sm font-bold transition ${
              activeTab === 'bookings'
                ? 'border-indigo-600 text-indigo-600'
                : 'border-transparent text-slate-500 hover:text-slate-800'
            }`}
          >
            All Bookings ({bookings.length})
          </button>
        </div>
      )}

      {activeTab === 'events' ? (
        <div className="overflow-x-auto rounded-3xl border border-slate-200 bg-white shadow-sm">
          <table className="min-w-full divide-y divide-slate-200 text-sm">
            <thead className="bg-slate-50/80 text-left text-xs font-bold uppercase tracking-wider text-slate-500">
              <tr>
                <th className="px-6 py-4">Event</th>
                <th className="px-6 py-4">Capacity</th>
                {isAdmin && <th className="px-6 py-4">Revenue</th>}
                <th className="px-6 py-4">Status</th>
                <th className="px-6 py-4 text-right">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {stats.events.map((ev) => {
                const pct =
                  ev.total_seats > 0 ? Math.min(100, Math.round((ev.booked_seats / ev.total_seats) * 100)) : 0;
                return (
                  <tr key={ev.event_id} className="hover:bg-slate-50/60">
                    <td className="px-6 py-4">
                      <p className="font-bold text-slate-900">{ev.title}</p>
                      <p className="font-mono text-xs text-slate-400">{ev.event_code}</p>
                    </td>
                    <td className="px-6 py-4">
                      <div className="w-36">
                        <div className="flex justify-between text-xs font-semibold text-slate-700">
                          <span>
                            {ev.available_seats} / {ev.total_seats} left
                          </span>
                          <span className="text-slate-400">{pct}%</span>
                        </div>
                        <div className="mt-1 h-1.5 w-full overflow-hidden rounded-full bg-slate-100">
                          <div className="h-full rounded-full bg-indigo-600" style={{ width: `${pct}%` }} />
                        </div>
                      </div>
                    </td>
                    {isAdmin && (
                      <td className="px-6 py-4 font-bold text-slate-900">{formatINR(ev.revenue)}</td>
                    )}
                    <td className="px-6 py-4">
                      <span
                        className={`rounded-full px-2.5 py-0.5 text-xs font-bold ${
                          ev.status === 'ACTIVE'
                            ? 'bg-emerald-50 text-emerald-700'
                            : 'bg-red-50 text-red-700'
                        }`}
                      >
                        {ev.status}
                      </span>
                    </td>
                    <td className="px-6 py-4 text-right space-x-2 whitespace-nowrap">
                      <button
                        onClick={() => handleAddSeats(ev.event_id)}
                        className="rounded-lg border border-slate-200 px-2.5 py-1.5 text-xs font-semibold text-slate-700 hover:bg-slate-100"
                      >
                        +10 Seats
                      </button>
                      <button
                        onClick={() => handleToggleStatus(ev.event_id, ev.status)}
                        title={ev.status === 'ACTIVE' ? 'Pause / Cancel Event' : 'Reactivate Event'}
                        className="inline-flex items-center gap-1 rounded-lg border border-slate-200 px-2.5 py-1.5 text-xs font-semibold text-slate-700 hover:bg-slate-100"
                      >
                        <Power className="h-3.5 w-3.5" />
                        {ev.status === 'ACTIVE' ? 'Pause' : 'Activate'}
                      </button>
                      <Link
                        to={`/admin/events/${ev.event_id}/edit`}
                        className="rounded-lg border border-slate-200 px-2.5 py-1.5 text-xs font-semibold text-slate-700 hover:bg-slate-100"
                      >
                        Edit
                      </Link>
                      <button
                        onClick={() => handleDelete(ev.event_id)}
                        className="inline-flex items-center rounded-lg border border-red-200 px-2 py-1.5 text-xs text-red-600 hover:bg-red-50"
                        title="Delete Event"
                      >
                        <Trash2 className="h-3.5 w-3.5" />
                      </button>
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      ) : (
        <div className="overflow-x-auto rounded-3xl border border-slate-200 bg-white shadow-sm">
          <table className="min-w-full divide-y divide-slate-200 text-sm">
            <thead className="bg-slate-50/80 text-left text-xs font-bold uppercase tracking-wider text-slate-500">
              <tr>
                <th className="px-6 py-4">Reference</th>
                <th className="px-6 py-4">Customer</th>
                <th className="px-6 py-4">Event</th>
                <th className="px-6 py-4">Qty</th>
                <th className="px-6 py-4">Total</th>
                <th className="px-6 py-4">Status</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {bookings.length === 0 ? (
                <tr>
                  <td colSpan={6} className="px-6 py-10 text-center text-slate-500">
                    No bookings recorded yet.
                  </td>
                </tr>
              ) : (
                bookings.map((b) => (
                  <tr key={b.id} className="hover:bg-slate-50/60">
                    <td className="px-6 py-4 font-mono text-xs font-semibold text-slate-700">{b.reference}</td>
                    <td className="px-6 py-4">
                      <p className="font-semibold text-slate-900">{b.user_name || 'Customer'}</p>
                      <p className="text-xs text-slate-400">{b.user_email}</p>
                    </td>
                    <td className="px-6 py-4">
                      <p className="font-semibold text-slate-900">{b.event_title}</p>
                      <p className="font-mono text-xs text-slate-400">{b.event_code}</p>
                    </td>
                    <td className="px-6 py-4 font-medium">{b.quantity}</td>
                    <td className="px-6 py-4 font-bold text-slate-900">{formatINR(b.total_amount)}</td>
                    <td className="px-6 py-4">
                      <span
                        className={`rounded-full px-2.5 py-0.5 text-xs font-bold ${
                          b.status === 'CONFIRMED'
                            ? 'bg-emerald-50 text-emerald-700'
                            : 'bg-slate-100 text-slate-600'
                        }`}
                      >
                        {b.status}
                      </span>
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
