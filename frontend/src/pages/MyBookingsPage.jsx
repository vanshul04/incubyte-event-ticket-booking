import { useEffect, useMemo, useState } from 'react';
import { Link } from 'react-router-dom';
import { Calendar, MapPin, Ticket } from 'lucide-react';
import { apiRequest } from '../api/client';
import { formatINR } from '../utils/currency';
import { formatEventDate, getDateChip } from '../utils/eventTheme';

export default function MyBookingsPage() {
  const [bookings, setBookings] = useState([]);
  const [filter, setFilter] = useState('ALL');
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const loadBookings = () => {
    setLoading(true);
    apiRequest('/bookings/me')
      .then(setBookings)
      .catch((err) => setError(err.message))
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    loadBookings();
  }, []);

  const handleCancel = async (id) => {
    if (!window.confirm('Cancel this booking and restore seats?')) return;
    setError('');
    try {
      await apiRequest(`/bookings/${id}/cancel`, { method: 'POST' });
      loadBookings();
    } catch (err) {
      setError(err.message);
    }
  };

  const filtered = useMemo(() => {
    if (filter === 'ALL') return bookings;
    return bookings.filter((b) => b.status === filter);
  }, [bookings, filter]);

  return (
    <div className="mx-auto max-w-4xl space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-extrabold tracking-tight text-slate-900">My Tickets</h1>
          <p className="mt-1 text-sm text-slate-500">View your passes, booking references, and cancellations.</p>
        </div>
        <div className="flex rounded-xl border border-slate-200 bg-white p-1 text-xs font-semibold">
          {['ALL', 'CONFIRMED', 'CANCELLED'].map((tab) => (
            <button
              key={tab}
              type="button"
              onClick={() => setFilter(tab)}
              className={`rounded-lg px-3.5 py-1.5 transition ${
                filter === tab ? 'bg-slate-900 text-white' : 'text-slate-600 hover:text-slate-900'
              }`}
            >
              {tab === 'ALL' ? 'All' : tab === 'CONFIRMED' ? 'Confirmed' : 'Cancelled'}
            </button>
          ))}
        </div>
      </div>

      {error && <div className="rounded-2xl border border-red-200 bg-red-50 p-4 text-sm text-red-700">{error}</div>}

      {loading ? (
        <div className="space-y-4">
          {[1, 2].map((n) => (
            <div key={n} className="h-32 animate-pulse rounded-3xl bg-slate-200" />
          ))}
        </div>
      ) : filtered.length === 0 ? (
        <div className="rounded-3xl border border-dashed border-slate-300 bg-white p-14 text-center">
          <div className="mx-auto flex h-12 w-12 items-center justify-center rounded-2xl bg-indigo-50 text-indigo-600">
            <Ticket className="h-6 w-6" />
          </div>
          <p className="mt-3 font-semibold text-slate-800">
            {bookings.length === 0 ? 'You have not booked any tickets yet.' : `No ${filter.toLowerCase()} bookings.`}
          </p>
          <Link
            to="/"
            className="mt-4 inline-block rounded-xl bg-indigo-600 px-5 py-2 text-sm font-semibold text-white hover:bg-indigo-700"
          >
            Explore Events
          </Link>
        </div>
      ) : (
        <div className="space-y-4">
          {filtered.map((b) => {
            const chip = getDateChip(b.event_date_time);
            const isConfirmed = b.status === 'CONFIRMED';
            return (
              <div
                key={b.id}
                className="flex flex-col justify-between gap-4 rounded-3xl border border-slate-200 bg-white p-5 shadow-sm transition hover:shadow-md sm:flex-row sm:items-center sm:p-6"
              >
                <div className="flex items-start gap-4">
                  <div className="hidden h-16 w-16 shrink-0 flex-col items-center justify-center rounded-2xl bg-indigo-50 text-center sm:flex">
                    <span className="text-[10px] font-extrabold uppercase tracking-wider text-indigo-600">
                      {chip.month}
                    </span>
                    <span className="text-xl font-extrabold leading-tight text-slate-900">{chip.day}</span>
                  </div>
                  <div>
                    <div className="flex flex-wrap items-center gap-2">
                      <span className="rounded-md bg-slate-100 px-2 py-0.5 font-mono text-xs font-semibold text-slate-600">
                        {b.reference}
                      </span>
                      <span
                        className={`rounded-full px-2.5 py-0.5 text-xs font-bold ${
                          isConfirmed ? 'bg-emerald-50 text-emerald-700' : 'bg-slate-100 text-slate-500'
                        }`}
                      >
                        {b.status}
                      </span>
                    </div>
                    <h2 className="mt-2 text-lg font-bold text-slate-900">{b.event_title}</h2>
                    <div className="mt-1 flex flex-wrap items-center gap-x-4 gap-y-1 text-xs font-medium text-slate-500">
                      {b.venue_name && (
                        <span className="flex items-center gap-1">
                          <MapPin className="h-3.5 w-3.5 text-slate-400" />
                          {b.venue_name}
                        </span>
                      )}
                      {b.event_date_time && (
                        <span className="flex items-center gap-1">
                          <Calendar className="h-3.5 w-3.5 text-slate-400" />
                          {formatEventDate(b.event_date_time)}
                        </span>
                      )}
                    </div>
                  </div>
                </div>

                <div className="flex flex-wrap items-center justify-between gap-4 border-t border-slate-100 pt-4 sm:border-t-0 sm:pt-0">
                  <div className="sm:text-right">
                    <p className="text-xs font-medium text-slate-400">
                      {b.quantity} {b.quantity === 1 ? 'Ticket' : 'Tickets'}
                    </p>
                    <p className="text-lg font-extrabold text-slate-900">{formatINR(b.total_amount)}</p>
                  </div>
                  <div className="flex items-center gap-2">
                    <Link
                      to={`/bookings/${b.id}`}
                      className="rounded-xl bg-slate-900 px-4 py-2 text-xs font-semibold text-white hover:bg-indigo-600"
                    >
                      View E-Ticket
                    </Link>
                    {isConfirmed && (
                      <button
                        onClick={() => handleCancel(b.id)}
                        className="rounded-xl border border-red-200 bg-red-50 px-3.5 py-2 text-xs font-semibold text-red-700 hover:bg-red-100"
                      >
                        Cancel
                      </button>
                    )}
                  </div>
                </div>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
}
