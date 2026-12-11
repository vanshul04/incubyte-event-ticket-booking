import { useEffect, useState } from 'react';
import { useNavigate, useParams } from 'react-router-dom';
import { apiRequest } from '../api/client';

function toLocalDatetimeInput(isoString) {
  if (!isoString) return '';
  const normalized = isoString.endsWith('Z') || /[+-]\d{2}:\d{2}$/.test(isoString) ? isoString : `${isoString}Z`;
  const d = new Date(normalized);
  if (Number.isNaN(d.getTime())) return isoString.slice(0, 16);
  const pad = (n) => String(n).padStart(2, '0');
  return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}T${pad(d.getHours())}:${pad(d.getMinutes())}`;
}

export default function EventFormPage() {
  const { id } = useParams();
  const isEdit = Boolean(id);
  const navigate = useNavigate();
  const [form, setForm] = useState({
    event_code: '',
    title: '',
    description: '',
    category: 'Technology',
    event_type: 'CONFERENCE',
    venue_name: '',
    venue_location: '',
    date_time: '',
    ticket_price: '499',
    total_seats: '100',
  });
  const [loading, setLoading] = useState(isEdit);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    if (isEdit) {
      setLoading(true);
      apiRequest(`/events/${id}`)
        .then((ev) => {
          setForm({
            event_code: ev.event_code,
            title: ev.title,
            description: ev.description || '',
            category: ev.category,
            event_type: ev.event_type || 'CONCERT',
            venue_name: ev.venue_name,
            venue_location: ev.venue_location || '',
            date_time: toLocalDatetimeInput(ev.date_time),
            ticket_price: String(ev.ticket_price),
            total_seats: String(ev.total_seats),
          });
        })
        .catch((err) => setError(err.message))
        .finally(() => setLoading(false));
    }
  }, [id, isEdit]);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setSubmitting(true);
    try {
      if (isEdit) {
        await apiRequest(`/events/${id}`, {
          method: 'PUT',
          body: JSON.stringify({
            title: form.title,
            description: form.description,
            category: form.category,
            event_type: form.event_type,
            venue_name: form.venue_name,
            venue_location: form.venue_location || null,
            date_time: new Date(form.date_time).toISOString(),
            ticket_price: Number(form.ticket_price),
          }),
        });
      } else {
        await apiRequest('/events', {
          method: 'POST',
          body: JSON.stringify({
            ...form,
            venue_location: form.venue_location || null,
            date_time: new Date(form.date_time).toISOString(),
            ticket_price: Number(form.ticket_price),
            total_seats: Number(form.total_seats),
          }),
        });
      }
      navigate('/admin');
    } catch (err) {
      setError(err.message);
    } finally {
      setSubmitting(false);
    }
  };

  if (loading) return <div className="py-12 text-center text-slate-500">Loading event...</div>;

  return (
    <div className="mx-auto max-w-2xl rounded-2xl border border-slate-200 bg-white p-8 shadow-sm">
      <h1 className="text-2xl font-bold text-slate-900">{isEdit ? 'Edit Event' : 'Create Event'}</h1>
      {error && <div className="mt-4 rounded-lg bg-red-50 p-3 text-sm text-red-700">{error}</div>}
      <form onSubmit={handleSubmit} className="mt-6 grid gap-4 sm:grid-cols-2">
        {!isEdit && (
          <div>
            <label className="block text-sm font-medium text-slate-700">Event Code</label>
            <input
              required
              value={form.event_code}
              onChange={(e) => setForm({ ...form, event_code: e.target.value })}
              className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
              placeholder="EVT-2026-01"
            />
          </div>
        )}
        <div className={isEdit ? 'sm:col-span-2' : ''}>
          <label className="block text-sm font-medium text-slate-700">Title</label>
          <input
            required
            value={form.title}
            onChange={(e) => setForm({ ...form, title: e.target.value })}
            className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
          />
        </div>
        <div>
          <label className="block text-sm font-medium text-slate-700">Category</label>
          <input
            required
            value={form.category}
            onChange={(e) => setForm({ ...form, category: e.target.value })}
            className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
          />
        </div>
        <div>
          <label className="block text-sm font-medium text-slate-700">Event Type</label>
          <select
            value={form.event_type}
            onChange={(e) => setForm({ ...form, event_type: e.target.value })}
            className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
          >
            <option value="CONFERENCE">Conference</option>
            <option value="CONCERT">Concert</option>
            <option value="WORKSHOP">Workshop</option>
            <option value="SPORTS">Sports</option>
            <option value="OTHER">Other</option>
          </select>
        </div>
        <div>
          <label className="block text-sm font-medium text-slate-700">Venue Name</label>
          <input
            required
            value={form.venue_name}
            onChange={(e) => setForm({ ...form, venue_name: e.target.value })}
            className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
          />
        </div>
        <div>
          <label className="block text-sm font-medium text-slate-700">Venue Location</label>
          <input
            value={form.venue_location}
            onChange={(e) => setForm({ ...form, venue_location: e.target.value })}
            className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
            placeholder="Bengaluru, India"
          />
        </div>
        <div>
          <label className="block text-sm font-medium text-slate-700">Date & Time</label>
          <input
            type="datetime-local"
            required
            value={form.date_time}
            onChange={(e) => setForm({ ...form, date_time: e.target.value })}
            className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
          />
        </div>
        <div>
          <label className="block text-sm font-medium text-slate-700">Ticket Price (₹ INR)</label>
          <input
            type="number"
            min="0"
            step="0.01"
            required
            value={form.ticket_price}
            onChange={(e) => setForm({ ...form, ticket_price: e.target.value })}
            className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
          />
        </div>
        {!isEdit && (
          <div>
            <label className="block text-sm font-medium text-slate-700">Total Seats</label>
            <input
              type="number"
              min="1"
              required
              value={form.total_seats}
              onChange={(e) => setForm({ ...form, total_seats: e.target.value })}
              className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
            />
          </div>
        )}
        <div className="sm:col-span-2">
          <label className="block text-sm font-medium text-slate-700">Description</label>
          <textarea
            rows={3}
            value={form.description}
            onChange={(e) => setForm({ ...form, description: e.target.value })}
            className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
          />
        </div>
        <div className="sm:col-span-2">
          <button
            type="submit"
            disabled={submitting}
            className="w-full rounded-lg bg-indigo-600 py-2.5 text-sm font-semibold text-white hover:bg-indigo-700 disabled:opacity-50"
          >
            {submitting ? 'Saving...' : isEdit ? 'Save Changes' : 'Create Event'}
          </button>
        </div>
      </form>
    </div>
  );
}
