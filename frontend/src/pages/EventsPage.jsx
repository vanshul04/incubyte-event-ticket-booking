import { useEffect, useMemo, useState } from 'react';
import { Link } from 'react-router-dom';
import {
  ArrowRight,
  Calendar,
  MapPin,
  Search,
  SlidersHorizontal,
  Sparkles,
  Ticket,
  X,
} from 'lucide-react';
import { apiRequest } from '../api/client';
import { formatINR } from '../utils/currency';
import { formatEventDate, getCategoryTheme, getDateChip } from '../utils/eventTheme';

const QUICK_CATEGORIES = ['All', 'Technology', 'Music', 'Design', 'Sports', 'Arts'];

export default function EventsPage() {
  const [events, setEvents] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [showAdvanced, setShowAdvanced] = useState(false);

  const [q, setQ] = useState('');
  const [category, setCategory] = useState('');
  const [venue, setVenue] = useState('');
  const [minPrice, setMinPrice] = useState('');
  const [maxPrice, setMaxPrice] = useState('');
  const [startDate, setStartDate] = useState('');
  const [endDate, setEndDate] = useState('');

  const fetchEvents = async (overrides = null) => {
    setLoading(true);
    setError('');
    try {
      const f = overrides || { q, category, venue, minPrice, maxPrice, startDate, endDate };
      const params = new URLSearchParams();
      if (f.q) params.set('q', f.q);
      if (f.category) params.set('category', f.category);
      if (f.venue) params.set('venue', f.venue);
      if (f.minPrice) params.set('min_price', f.minPrice);
      if (f.maxPrice) params.set('max_price', f.maxPrice);
      if (f.startDate) params.set('start_date', new Date(`${f.startDate}T00:00:00`).toISOString());
      if (f.endDate) params.set('end_date', new Date(`${f.endDate}T23:59:59`).toISOString());
      const queryStr = params.toString();
      const data = await apiRequest(`/events${queryStr ? `?${queryStr}` : ''}`);
      setEvents(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchEvents();
  }, []);

  const handleSearch = (e) => {
    e.preventDefault();
    fetchEvents();
  };

  const handleCategoryPill = (cat) => {
    const nextCat = cat === 'All' ? '' : cat;
    setCategory(nextCat);
    fetchEvents({ q, category: nextCat, venue, minPrice, maxPrice, startDate, endDate });
  };

  const handleReset = () => {
    const empty = { q: '', category: '', venue: '', minPrice: '', maxPrice: '', startDate: '', endDate: '' };
    setQ('');
    setCategory('');
    setVenue('');
    setMinPrice('');
    setMaxPrice('');
    setStartDate('');
    setEndDate('');
    fetchEvents(empty);
  };

  const hasActiveFilters = useMemo(
    () => Boolean(q || category || venue || minPrice || maxPrice || startDate || endDate),
    [q, category, venue, minPrice, maxPrice, startDate, endDate]
  );

  return (
    <div className="space-y-8">
      {/* Hero & Search Dock */}
      <section className="relative overflow-hidden rounded-3xl bg-slate-950 px-6 py-10 text-white shadow-xl sm:px-10 sm:py-12">
        <div className="pointer-events-none absolute -left-24 -top-24 h-72 w-72 rounded-full bg-indigo-600/30 blur-3xl" />
        <div className="pointer-events-none absolute -bottom-24 right-0 h-80 w-80 rounded-full bg-violet-600/25 blur-3xl" />

        <div className="relative z-10 max-w-3xl">
          <div className="inline-flex items-center gap-2 rounded-full border border-white/15 bg-white/10 px-3.5 py-1 text-xs font-semibold text-indigo-200 backdrop-blur">
            <Sparkles className="h-3.5 w-3.5 text-amber-300" />
            Real-time Seat Inventory • Instant INR Checkout
          </div>
          <h1 className="mt-4 text-3xl font-extrabold tracking-tight sm:text-5xl">
            Unforgettable live experiences,{' '}
            <span className="bg-gradient-to-r from-indigo-300 via-violet-300 to-fuchsia-300 bg-clip-text text-transparent">
              booked in seconds.
            </span>
          </h1>
          <p className="mt-3 max-w-2xl text-sm text-slate-300 sm:text-base">
            Discover tech summits, live concerts, and hands-on workshops across India with transparent pricing in ₹ and concurrency-safe seat reservations.
          </p>
        </div>

        <form
          onSubmit={handleSearch}
          className="relative z-10 mt-8 rounded-2xl border border-white/15 bg-white/10 p-3 backdrop-blur-xl"
        >
          <div className="grid gap-2.5 sm:grid-cols-2 lg:grid-cols-12">
            <div className="relative lg:col-span-5">
              <Search className="absolute left-3.5 top-3 h-4 w-4 text-slate-400" />
              <input
                type="text"
                value={q}
                onChange={(e) => setQ(e.target.value)}
                placeholder="Search events, artists, venues, or codes..."
                className="w-full rounded-xl bg-white py-2.5 pl-10 pr-3 text-sm font-medium text-slate-900 placeholder-slate-400 shadow-sm focus:outline-none focus:ring-2 focus:ring-indigo-400"
              />
            </div>

            <div className="flex gap-2 lg:col-span-4">
              <input
                type="number"
                min="0"
                value={minPrice}
                onChange={(e) => setMinPrice(e.target.value)}
                placeholder="Min ₹"
                className="w-1/2 rounded-xl bg-white px-3.5 py-2.5 text-sm font-medium text-slate-900 placeholder-slate-400 shadow-sm focus:outline-none focus:ring-2 focus:ring-indigo-400"
              />
              <input
                type="number"
                min="0"
                value={maxPrice}
                onChange={(e) => setMaxPrice(e.target.value)}
                placeholder="Max ₹"
                className="w-1/2 rounded-xl bg-white px-3.5 py-2.5 text-sm font-medium text-slate-900 placeholder-slate-400 shadow-sm focus:outline-none focus:ring-2 focus:ring-indigo-400"
              />
            </div>

            <div className="flex gap-2 lg:col-span-3">
              <button
                type="button"
                onClick={() => setShowAdvanced((v) => !v)}
                className={`inline-flex items-center justify-center gap-1.5 rounded-xl border px-3 py-2.5 text-sm font-semibold transition ${
                  showAdvanced
                    ? 'border-indigo-300 bg-indigo-500/30 text-white'
                    : 'border-white/20 bg-white/10 text-slate-100 hover:bg-white/20'
                }`}
                title="More filters"
              >
                <SlidersHorizontal className="h-4 w-4" />
                <span className="sm:hidden lg:inline">Filters</span>
              </button>
              <button
                type="submit"
                className="flex-1 rounded-xl bg-gradient-to-r from-indigo-500 to-violet-500 px-5 py-2.5 text-sm font-bold text-white shadow-lg shadow-indigo-500/30 transition hover:from-indigo-600 hover:to-violet-600"
              >
                Search
              </button>
            </div>
          </div>

          {showAdvanced && (
            <div className="mt-3 grid gap-2.5 border-t border-white/10 pt-3 sm:grid-cols-2 lg:grid-cols-4">
              <input
                type="text"
                value={category}
                onChange={(e) => setCategory(e.target.value)}
                placeholder="Category (e.g. Music)"
                className="rounded-xl bg-white px-3.5 py-2 text-sm text-slate-900 placeholder-slate-400 focus:outline-none"
              />
              <input
                type="text"
                value={venue}
                onChange={(e) => setVenue(e.target.value)}
                placeholder="Venue name"
                className="rounded-xl bg-white px-3.5 py-2 text-sm text-slate-900 placeholder-slate-400 focus:outline-none"
              />
              <div className="flex items-center gap-2 rounded-xl bg-white/95 px-3 py-1.5 text-xs text-slate-500">
                <label htmlFor="start-date" className="font-semibold">
                  From
                </label>
                <input
                  id="start-date"
                  type="date"
                  value={startDate}
                  onChange={(e) => setStartDate(e.target.value)}
                  className="w-full bg-transparent text-sm text-slate-900 focus:outline-none"
                />
              </div>
              <div className="flex items-center gap-2 rounded-xl bg-white/95 px-3 py-1.5 text-xs text-slate-500">
                <label htmlFor="end-date" className="font-semibold">
                  To
                </label>
                <input
                  id="end-date"
                  type="date"
                  value={endDate}
                  onChange={(e) => setEndDate(e.target.value)}
                  className="w-full bg-transparent text-sm text-slate-900 focus:outline-none"
                />
              </div>
            </div>
          )}
        </form>
      </section>

      {/* Quick Category Pills + Result Summary */}
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div className="flex flex-wrap items-center gap-2">
          {QUICK_CATEGORIES.map((cat) => {
            const active = (cat === 'All' && !category) || category.toLowerCase() === cat.toLowerCase();
            return (
              <button
                key={cat}
                type="button"
                onClick={() => handleCategoryPill(cat)}
                className={`rounded-full px-4 py-1.5 text-xs font-semibold transition ${
                  active
                    ? 'bg-slate-900 text-white shadow-sm'
                    : 'border border-slate-200 bg-white text-slate-600 hover:border-slate-300 hover:bg-slate-100'
                }`}
              >
                {cat}
              </button>
            );
          })}
          {hasActiveFilters && (
            <button
              type="button"
              onClick={handleReset}
              className="inline-flex items-center gap-1 rounded-full border border-red-200 bg-red-50 px-3 py-1.5 text-xs font-semibold text-red-700 hover:bg-red-100"
            >
              <X className="h-3.5 w-3.5" />
              Reset Filters
            </button>
          )}
        </div>

        {!loading && (
          <p className="text-xs font-semibold uppercase tracking-wider text-slate-400">
            Showing {events.length} {events.length === 1 ? 'event' : 'events'}
          </p>
        )}
      </div>

      {error && (
        <div className="rounded-2xl border border-red-200 bg-red-50 p-4 text-sm font-medium text-red-700">
          {error}
        </div>
      )}

      {/* Event Cards Grid */}
      {loading ? (
        <div className="grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
          {[1, 2, 3].map((n) => (
            <div key={n} className="overflow-hidden rounded-3xl border border-slate-200 bg-white p-5">
              <div className="h-36 animate-pulse rounded-2xl bg-slate-200" />
              <div className="mt-4 h-5 w-2/3 animate-pulse rounded bg-slate-200" />
              <div className="mt-2 h-4 w-full animate-pulse rounded bg-slate-100" />
              <div className="mt-6 h-10 animate-pulse rounded-xl bg-slate-100" />
            </div>
          ))}
        </div>
      ) : events.length === 0 ? (
        <div className="rounded-3xl border border-dashed border-slate-300 bg-white p-14 text-center">
          <div className="mx-auto flex h-14 w-14 items-center justify-center rounded-2xl bg-indigo-50 text-indigo-600">
            <Ticket className="h-7 w-7" />
          </div>
          <h3 className="mt-4 text-lg font-bold text-slate-900">No upcoming events match your search</h3>
          <p className="mt-1 text-sm text-slate-500">
            Try clearing some filters or browsing all categories.
          </p>
          {hasActiveFilters && (
            <button
              type="button"
              onClick={handleReset}
              className="mt-5 rounded-xl bg-indigo-600 px-5 py-2.5 text-sm font-semibold text-white hover:bg-indigo-700"
            >
              Show All Events
            </button>
          )}
        </div>
      ) : (
        <div className="grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
          {events.map((ev) => {
            const soldOut = ev.available_seats <= 0;
            const fillPct =
              ev.total_seats > 0
                ? Math.min(100, Math.round(((ev.total_seats - ev.available_seats) / ev.total_seats) * 100))
                : 0;
            const fillingFast = !soldOut && ev.available_seats <= Math.max(10, Math.floor(ev.total_seats * 0.2));
            const theme = getCategoryTheme(ev.category);
            const dateChip = getDateChip(ev.date_time);

            return (
              <div
                key={ev.id}
                className="group flex flex-col justify-between overflow-hidden rounded-3xl border border-slate-200/90 bg-white shadow-sm transition duration-300 hover:-translate-y-1 hover:shadow-xl"
              >
                <div>
                  {/* Card Visual Cover */}
                  <div className={`relative h-36 bg-gradient-to-br ${theme.gradient} p-5 text-white`}>
                    <div className="flex items-start justify-between">
                      <span className="rounded-full bg-white/20 px-3 py-1 text-xs font-bold uppercase tracking-wider backdrop-blur-md">
                        {ev.category}
                      </span>
                      <div className="rounded-2xl bg-white px-3 py-1.5 text-center text-slate-900 shadow-md">
                        <p className="text-[10px] font-extrabold tracking-wider text-indigo-600">{dateChip.month}</p>
                        <p className="text-lg font-extrabold leading-none">{dateChip.day}</p>
                      </div>
                    </div>

                    <div className="mt-7 flex items-center justify-between text-xs">
                      <span className="rounded-md bg-black/25 px-2 py-0.5 font-mono text-[11px] text-white/90 backdrop-blur">
                        {ev.event_code}
                      </span>
                      {soldOut ? (
                        <span className="rounded-full bg-red-500 px-2.5 py-0.5 font-bold text-white shadow">
                          Sold Out
                        </span>
                      ) : fillingFast ? (
                        <span className="rounded-full bg-amber-400 px-2.5 py-0.5 font-bold text-slate-950 shadow">
                          Filling Fast
                        </span>
                      ) : (
                        <span className="rounded-full bg-emerald-400/90 px-2.5 py-0.5 font-bold text-slate-950">
                          {ev.event_type}
                        </span>
                      )}
                    </div>
                  </div>

                  {/* Card Body */}
                  <div className="p-6 pb-4">
                    <h2 className="line-clamp-1 text-lg font-bold text-slate-900 group-hover:text-indigo-600">
                      {ev.title}
                    </h2>
                    <p className="mt-1.5 line-clamp-2 text-sm text-slate-600">
                      {ev.description || 'Reserve your spot for this upcoming Eventra experience.'}
                    </p>

                    <div className="mt-4 space-y-2 text-xs font-medium text-slate-600">
                      <div className="flex items-center gap-2">
                        <Calendar className="h-4 w-4 shrink-0 text-indigo-500" />
                        <span>{formatEventDate(ev.date_time)}</span>
                      </div>
                      <div className="flex items-center gap-2">
                        <MapPin className="h-4 w-4 shrink-0 text-indigo-500" />
                        <span className="line-clamp-1">
                          {ev.venue_name}
                          {ev.venue_location ? `, ${ev.venue_location}` : ''}
                        </span>
                      </div>
                    </div>

                    {/* Seat Availability Bar */}
                    <div className="mt-5">
                      <div className="flex items-center justify-between text-xs">
                        <span className={soldOut ? 'font-semibold text-red-600' : 'font-semibold text-emerald-700'}>
                          {soldOut ? 'No seats remaining' : `${ev.available_seats} of ${ev.total_seats} seats left`}
                        </span>
                        <span className="text-slate-400">{fillPct}% booked</span>
                      </div>
                      <div className="mt-1.5 h-1.5 w-full overflow-hidden rounded-full bg-slate-100">
                        <div
                          className={`h-full rounded-full transition-all ${
                            soldOut ? 'bg-red-500' : fillingFast ? 'bg-amber-500' : 'bg-indigo-600'
                          }`}
                          style={{ width: `${fillPct}%` }}
                        />
                      </div>
                    </div>
                  </div>
                </div>

                {/* Card Footer */}
                <div className="flex items-center justify-between border-t border-slate-100 bg-slate-50/60 px-6 py-4">
                  <div>
                    <p className="text-[11px] font-semibold uppercase tracking-wider text-slate-400">Starts at</p>
                    <p className="text-xl font-extrabold text-slate-900">{formatINR(ev.ticket_price)}</p>
                  </div>
                  <Link
                    to={`/events/${ev.id}`}
                    className="inline-flex items-center gap-1.5 rounded-xl bg-slate-900 px-4 py-2.5 text-sm font-semibold text-white transition hover:bg-indigo-600"
                  >
                    {soldOut ? 'View Event' : 'Book Now'}
                    <ArrowRight className="h-4 w-4" />
                  </Link>
                </div>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
}
