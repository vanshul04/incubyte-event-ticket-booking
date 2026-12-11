import { useEffect, useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import { ArrowLeft, Calendar, MapPin, Printer, Ticket } from 'lucide-react';
import { apiRequest } from '../api/client';
import { formatINR } from '../utils/currency';
import { formatEventDate } from '../utils/eventTheme';

export default function BookingDetailPage() {
  const { id } = useParams();
  const [booking, setBooking] = useState(null);
  const [error, setError] = useState('');
  const [cancelling, setCancelling] = useState(false);

  useEffect(() => {
    apiRequest(`/bookings/${id}`)
      .then(setBooking)
      .catch((err) => setError(err.message));
  }, [id]);

  const handleCancel = async () => {
    if (!window.confirm('Cancel this booking and restore seats?')) return;
    setError('');
    setCancelling(true);
    try {
      const updated = await apiRequest(`/bookings/${id}/cancel`, { method: 'POST' });
      setBooking(updated);
    } catch (err) {
      setError(err.message);
    } finally {
      setCancelling(false);
    }
  };

  if (!booking && error) {
    return <div className="mx-auto max-w-xl rounded-2xl bg-red-50 p-6 text-red-700">{error}</div>;
  }
  if (!booking) {
    return <div className="mx-auto max-w-xl h-80 animate-pulse rounded-3xl bg-slate-200" />;
  }

  const isConfirmed = booking.status === 'CONFIRMED';

  return (
    <div className="mx-auto max-w-xl space-y-5">
      <div className="no-print flex items-center justify-between">
        <Link
          to="/bookings"
          className="inline-flex items-center gap-1.5 text-sm font-semibold text-slate-600 hover:text-indigo-600"
        >
          <ArrowLeft className="h-4 w-4" />
          Back to My Tickets
        </Link>
        <button
          type="button"
          onClick={() => window.print()}
          className="inline-flex items-center gap-1.5 rounded-xl border border-slate-200 bg-white px-3.5 py-2 text-xs font-semibold text-slate-700 hover:bg-slate-50"
        >
          <Printer className="h-4 w-4" />
          Print Pass
        </button>
      </div>

      {error && (
        <div className="rounded-2xl border border-red-200 bg-red-50 p-4 text-sm text-red-700">{error}</div>
      )}

      {/* Digital E-Ticket Card */}
      <div className="overflow-hidden rounded-3xl border border-slate-200 bg-white shadow-lg">
        {/* Top Ticket Stub Header */}
        <div className="bg-gradient-to-r from-slate-900 via-indigo-950 to-violet-950 p-7 text-white">
          <div className="flex items-center justify-between">
            <span className="inline-flex items-center gap-1.5 text-xs font-bold uppercase tracking-widest text-indigo-300">
              <Ticket className="h-4 w-4" />
              Eventra E-Ticket
            </span>
            <span
              className={`rounded-full px-3 py-1 text-xs font-bold ${
                isConfirmed ? 'bg-emerald-400 text-slate-950' : 'bg-slate-600 text-white'
              }`}
            >
              {booking.status}
            </span>
          </div>

          <h1 className="mt-4 text-2xl font-extrabold tracking-tight">{booking.event_title}</h1>
          {booking.event_code && (
            <p className="mt-1 font-mono text-xs text-indigo-200">{booking.event_code}</p>
          )}

          <div className="mt-5 grid gap-2 text-xs text-slate-200 sm:grid-cols-2">
            <div className="flex items-center gap-2">
              <MapPin className="h-4 w-4 text-amber-300" />
              <span>{booking.venue_name}</span>
            </div>
            {booking.event_date_time && (
              <div className="flex items-center gap-2">
                <Calendar className="h-4 w-4 text-amber-300" />
                <span>{formatEventDate(booking.event_date_time)}</span>
              </div>
            )}
          </div>
        </div>

        {/* Perforated Divider */}
        <div className="relative flex items-center justify-between bg-white px-4">
          <div className="-ml-7 h-6 w-6 rounded-full border border-slate-200 bg-slate-50" />
          <div className="w-full border-t-2 border-dashed border-slate-200" />
          <div className="-mr-7 h-6 w-6 rounded-full border border-slate-200 bg-slate-50" />
        </div>

        {/* Ticket Receipt & Reference */}
        <div className="p-7">
          <div className="flex flex-wrap items-center justify-between gap-4 rounded-2xl bg-slate-50 p-4">
            <div>
              <p className="text-[11px] font-bold uppercase tracking-wider text-slate-400">Booking Reference</p>
              <p className="mt-0.5 font-mono text-lg font-extrabold text-slate-900">{booking.reference}</p>
            </div>
            <div className="flex h-10 items-center gap-0.5 rounded-lg bg-white px-3 py-1.5 ring-1 ring-slate-200">
              {[3, 1, 2, 1, 3, 2, 1, 2, 3, 1, 2, 1, 3].map((w, idx) => (
                <span
                  key={idx}
                  className="h-full bg-slate-900"
                  style={{ width: `${w * 2}px`, opacity: idx % 2 === 0 ? 0.9 : 0.35 }}
                />
              ))}
            </div>
          </div>

          <dl className="mt-6 space-y-3 text-sm">
            <div className="flex justify-between">
              <dt className="text-slate-500">Quantity</dt>
              <dd className="font-semibold text-slate-900">
                {booking.quantity} {booking.quantity === 1 ? 'Pass' : 'Passes'}
              </dd>
            </div>
            <div className="flex justify-between">
              <dt className="text-slate-500">Price per Ticket</dt>
              <dd className="font-semibold text-slate-900">{formatINR(booking.unit_price)}</dd>
            </div>
            <div className="flex justify-between">
              <dt className="text-slate-500">Booked On</dt>
              <dd className="font-medium text-slate-700">{formatEventDate(booking.created_at)}</dd>
            </div>
            {booking.cancelled_at && (
              <div className="flex justify-between">
                <dt className="text-slate-500">Cancelled On</dt>
                <dd className="font-medium text-red-600">{formatEventDate(booking.cancelled_at)}</dd>
              </div>
            )}
            <div className="flex justify-between border-t border-slate-100 pt-4 text-lg font-extrabold text-slate-900">
              <dt>Total Paid</dt>
              <dd>{formatINR(booking.total_amount)}</dd>
            </div>
          </dl>

          {isConfirmed && (
            <div className="no-print mt-6 border-t border-slate-100 pt-5 text-right">
              <button
                onClick={handleCancel}
                disabled={cancelling}
                className="rounded-xl border border-red-200 bg-red-50 px-4 py-2 text-xs font-bold text-red-700 hover:bg-red-100 disabled:opacity-50"
              >
                {cancelling ? 'Cancelling...' : 'Cancel Booking & Restore Seats'}
              </button>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
