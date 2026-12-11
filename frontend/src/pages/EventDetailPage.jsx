import { useEffect, useState } from 'react';
import { Link, useNavigate, useParams } from 'react-router-dom';
import {
  ArrowLeft,
  Calendar,
  CheckCircle2,
  MapPin,
  Minus,
  Plus,
  ShieldCheck,
  Ticket,
} from 'lucide-react';
import { apiRequest } from '../api/client';
import SeatGrid from '../components/SeatGrid';
import { useAuth } from '../context/AuthContext';
import { formatINR } from '../utils/currency';
import { formatEventDate, getCategoryTheme, parseUtcDate } from '../utils/eventTheme';

export default function EventDetailPage() {
  const { id } = useParams();
  const { user } = useAuth();
  const navigate = useNavigate();
  const [event, setEvent] = useState(null);
  const [quantity, setQuantity] = useState(1);
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState('');
  const [bookingSuccess, setBookingSuccess] = useState(null);

  useEffect(() => {
    apiRequest(`/events/${id}`)
      .then(setEvent)
      .catch((err) => setError(err.message))
      .finally(() => setLoading(false));
  }, [id]);

  if (loading) {
    return (
      <div className="mx-auto max-w-5xl space-y-6">
        <div className="h-56 animate-pulse rounded-3xl bg-slate-200" />
        <div className="grid gap-6 lg:grid-cols-5">
          <div className="h-64 animate-pulse rounded-3xl bg-slate-200 lg:col-span-3" />
          <div className="h-64 animate-pulse rounded-3xl bg-slate-200 lg:col-span-2" />
        </div>
      </div>
    );
  }

  if (!event) {
    return (
      <div className="mx-auto max-w-xl rounded-2xl border border-red-200 bg-red-50 p-6 text-center text-red-700">
        <p className="font-semibold">{error || 'Event not found'}</p>
        <Link to="/" className="mt-3 inline-block text-sm font-bold text-indigo-600 hover:underline">
          ← Back to Events
        </Link>
      </div>
    );
  }

  const parsedDate = parseUtcDate(event.date_time);
  const isPast = parsedDate ? parsedDate <= new Date() : false;
  const isSoldOut = event.available_seats <= 0;
  const isDisabled = isPast || isSoldOut || event.status !== 'ACTIVE';
  const theme = getCategoryTheme(event.category);
  const qtyNum = Math.max(1, Math.min(Number(quantity) || 1, Math.max(1, event.available_seats)));
  const totalAmount = qtyNum * event.ticket_price;

  const handleBook = async (e) => {
    e.preventDefault();
    if (!user) {
      navigate('/login');
      return;
    }
    setError('');
    setSubmitting(true);
    try {
      const booking = await apiRequest('/bookings', {
        method: 'POST',
        body: JSON.stringify({ event_id: event.id, quantity: Number(quantity) }),
      });
      setBookingSuccess(booking);
      setEvent((prev) => ({
        ...prev,
        available_seats: Math.max(0, prev.available_seats - Number(quantity)),
      }));
      setQuantity(1);
    } catch (err) {
      setError(err.message);
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="mx-auto max-w-5xl space-y-6">
      <Link
        to="/"
        className="inline-flex items-center gap-1.5 text-sm font-semibold text-slate-600 transition hover:text-indigo-600"
      >
        <ArrowLeft className="h-4 w-4" />
        Back to Explore
      </Link>

      {/* Hero Banner */}
      <div className={`relative overflow-hidden rounded-3xl bg-gradient-to-br ${theme.gradient} p-8 text-white shadow-lg sm:p-10`}>
        <div className="flex flex-wrap items-center justify-between gap-2">
          <div className="flex flex-wrap items-center gap-2">
            <span className="rounded-full bg-white/20 px-3.5 py-1 text-xs font-bold uppercase tracking-wider backdrop-blur">
              {event.category}
            </span>
            <span className="rounded-full bg-black/25 px-3 py-1 text-xs font-semibold backdrop-blur">
              {event.event_type}
            </span>
            {event.status !== 'ACTIVE' && (
              <span className="rounded-full bg-red-500 px-3 py-1 text-xs font-bold uppercase">
                {event.status}
              </span>
            )}
          </div>
          <span className="rounded-lg bg-black/25 px-3 py-1 font-mono text-xs font-semibold backdrop-blur">
            {event.event_code}
          </span>
        </div>

        <h1 className="mt-5 text-3xl font-extrabold tracking-tight sm:text-4xl">{event.title}</h1>
        <p className="mt-3 max-w-3xl text-sm text-white/90 sm:text-base">
          {event.description || 'No description provided.'}
        </p>

        <div className="mt-7 grid gap-3 rounded-2xl bg-black/20 p-4 text-sm backdrop-blur sm:grid-cols-3">
          <div className="flex items-center gap-2.5">
            <Calendar className="h-4 w-4 shrink-0 text-amber-300" />
            <span>{formatEventDate(event.date_time)}</span>
          </div>
          <div className="flex items-center gap-2.5">
            <MapPin className="h-4 w-4 shrink-0 text-amber-300" />
            <span>
              {event.venue_name}
              {event.venue_location ? `, ${event.venue_location}` : ''}
            </span>
          </div>
          <div className="flex items-center gap-2.5">
            <Ticket className="h-4 w-4 shrink-0 text-amber-300" />
            <span>
              {event.available_seats} / {event.total_seats} seats available
            </span>
          </div>
        </div>
      </div>

      {/* Main Content + Checkout Column */}
      <div className="grid gap-6 lg:grid-cols-5">
        <div className="space-y-6 lg:col-span-3">
          {bookingSuccess && (
            <div className="rounded-2xl border border-emerald-200 bg-emerald-50 p-6 text-emerald-950 shadow-sm">
              <div className="flex items-center gap-2.5 text-base font-bold text-emerald-800">
                <CheckCircle2 className="h-6 w-6 text-emerald-600" />
                Tickets Confirmed!
              </div>
              <p className="mt-2 text-sm text-emerald-800">
                Booking Reference:{' '}
                <span className="rounded bg-white px-2 py-0.5 font-mono font-bold text-emerald-900">
                  {bookingSuccess.reference}
                </span>
              </p>
              <p className="mt-1 text-sm text-emerald-800">
                {bookingSuccess.quantity} ticket(s) reserved for{' '}
                <span className="font-bold">{formatINR(bookingSuccess.total_amount)}</span>.
              </p>
              <div className="mt-4 flex flex-wrap gap-2">
                <button
                  onClick={() => navigate(`/bookings/${bookingSuccess.id}`)}
                  className="rounded-xl bg-emerald-600 px-4 py-2 text-sm font-semibold text-white hover:bg-emerald-700"
                >
                  View E-Ticket
                </button>
                <Link
                  to="/bookings"
                  className="rounded-xl border border-emerald-300 bg-white px-4 py-2 text-sm font-semibold text-emerald-800 hover:bg-emerald-100"
                >
                  All My Tickets
                </Link>
              </div>
            </div>
          )}

          {!isDisabled ? (
            <SeatGrid
              totalSeats={event.total_seats}
              availableSeats={event.available_seats}
              selectedCount={Number(quantity || 0)}
              onSelectCount={(count) => setQuantity(count)}
            />
          ) : (
            <div className="rounded-2xl border border-slate-200 bg-white p-8 text-center">
              <p className="text-base font-bold text-slate-900">
                {event.status !== 'ACTIVE'
                  ? 'This event is currently paused or cancelled.'
                  : isPast
                    ? 'This event has already taken place.'
                    : 'All seats for this event are sold out.'}
              </p>
              <p className="mt-1 text-sm text-slate-500">Explore other live events on Eventra.</p>
            </div>
          )}
        </div>

        {/* Sticky Checkout Summary Card */}
        <div className="lg:col-span-2">
          <form
            onSubmit={handleBook}
            className="sticky top-24 rounded-3xl border border-slate-200 bg-white p-6 shadow-sm"
          >
            <div className="flex items-baseline justify-between border-b border-slate-100 pb-4">
              <div>
                <p className="text-xs font-semibold uppercase tracking-wider text-slate-400">Ticket Price</p>
                <p className="text-3xl font-extrabold text-slate-900">{formatINR(event.ticket_price)}</p>
              </div>
              <span className="rounded-full bg-indigo-50 px-3 py-1 text-xs font-semibold text-indigo-700">
                per person
              </span>
            </div>

            {error && (
              <div className="mt-4 rounded-xl border border-red-200 bg-red-50 p-3 text-xs font-medium text-red-700">
                {error}
              </div>
            )}

            <div className="mt-5">
              <label className="block text-sm font-semibold text-slate-700">Select Quantity</label>
              <div className="mt-2 flex items-center gap-2">
                <button
                  type="button"
                  disabled={isDisabled || Number(quantity) <= 1}
                  onClick={() => setQuantity((q) => Math.max(1, Number(q) - 1))}
                  className="flex h-10 w-10 items-center justify-center rounded-xl border border-slate-200 bg-slate-50 text-slate-700 hover:bg-slate-100 disabled:opacity-40"
                >
                  <Minus className="h-4 w-4" />
                </button>
                <input
                  type="number"
                  min="1"
                  max={Math.max(1, event.available_seats)}
                  disabled={isDisabled}
                  value={quantity}
                  onChange={(e) => setQuantity(e.target.value)}
                  className="h-10 w-full rounded-xl border border-slate-200 text-center text-base font-bold text-slate-900 focus:border-indigo-500 focus:outline-none"
                />
                <button
                  type="button"
                  disabled={isDisabled || Number(quantity) >= event.available_seats}
                  onClick={() => setQuantity((q) => Math.min(event.available_seats, Number(q) + 1))}
                  className="flex h-10 w-10 items-center justify-center rounded-xl border border-slate-200 bg-slate-50 text-slate-700 hover:bg-slate-100 disabled:opacity-40"
                >
                  <Plus className="h-4 w-4" />
                </button>
              </div>
            </div>

            <div className="mt-6 space-y-2.5 border-t border-slate-100 pt-4 text-sm">
              <div className="flex justify-between text-slate-600">
                <span>
                  {formatINR(event.ticket_price)} × {qtyNum} {qtyNum === 1 ? 'ticket' : 'tickets'}
                </span>
                <span className="font-semibold text-slate-900">{formatINR(totalAmount)}</span>
              </div>
              <div className="flex justify-between text-slate-600">
                <span>Convenience Fee</span>
                <span className="font-semibold text-emerald-600">FREE</span>
              </div>
              <div className="flex justify-between border-t border-slate-100 pt-3 text-lg font-extrabold text-slate-900">
                <span>Total Payable</span>
                <span>{formatINR(totalAmount)}</span>
              </div>
            </div>

            <button
              type="submit"
              disabled={isDisabled || submitting}
              className="mt-6 w-full rounded-2xl bg-gradient-to-r from-indigo-600 to-violet-600 py-3.5 text-sm font-bold text-white shadow-md shadow-indigo-500/25 transition hover:from-indigo-700 hover:to-violet-700 disabled:cursor-not-allowed disabled:from-slate-300 disabled:to-slate-300 disabled:shadow-none"
            >
              {event.status !== 'ACTIVE'
                ? 'Event Unavailable'
                : isPast
                  ? 'Event Passed'
                  : isSoldOut
                    ? 'Sold Out'
                    : submitting
                      ? 'Confirming Reservation...'
                      : user
                        ? `Confirm & Pay ${formatINR(totalAmount)}`
                        : 'Sign In to Book Tickets'}
            </button>

            <div className="mt-4 flex items-center justify-center gap-1.5 text-xs text-slate-400">
              <ShieldCheck className="h-4 w-4 text-emerald-500" />
              Atomic seat locking prevents double-booking
            </div>
          </form>
        </div>
      </div>
    </div>
  );
}
