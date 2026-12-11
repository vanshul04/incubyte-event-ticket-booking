const CATEGORY_THEMES = {
  technology: {
    gradient: 'from-indigo-600 via-violet-600 to-purple-700',
    pill: 'bg-indigo-50 text-indigo-700 ring-indigo-600/20',
  },
  music: {
    gradient: 'from-rose-500 via-fuchsia-600 to-indigo-700',
    pill: 'bg-rose-50 text-rose-700 ring-rose-600/20',
  },
  design: {
    gradient: 'from-amber-500 via-orange-500 to-rose-600',
    pill: 'bg-amber-50 text-amber-800 ring-amber-600/20',
  },
  sports: {
    gradient: 'from-emerald-500 via-teal-600 to-cyan-700',
    pill: 'bg-emerald-50 text-emerald-700 ring-emerald-600/20',
  },
  arts: {
    gradient: 'from-sky-500 via-blue-600 to-indigo-700',
    pill: 'bg-sky-50 text-sky-700 ring-sky-600/20',
  },
};

const DEFAULT_THEME = {
  gradient: 'from-slate-800 via-indigo-900 to-violet-900',
  pill: 'bg-slate-100 text-slate-700 ring-slate-500/20',
};

export function getCategoryTheme(category) {
  if (!category) return DEFAULT_THEME;
  return CATEGORY_THEMES[category.toLowerCase().trim()] || DEFAULT_THEME;
}

export function parseUtcDate(isoString) {
  if (!isoString) return null;
  const normalized =
    isoString.endsWith('Z') || /[+-]\d{2}:\d{2}$/.test(isoString) ? isoString : `${isoString}Z`;
  const d = new Date(normalized);
  return Number.isNaN(d.getTime()) ? null : d;
}

export function formatEventDate(isoString) {
  const d = parseUtcDate(isoString);
  if (!d) return '';
  return d.toLocaleString('en-IN', {
    weekday: 'short',
    day: 'numeric',
    month: 'short',
    year: 'numeric',
    hour: 'numeric',
    minute: '2-digit',
  });
}

export function getDateChip(isoString) {
  const d = parseUtcDate(isoString);
  if (!d) return { month: 'TBD', day: '--' };
  return {
    month: d.toLocaleString('en-IN', { month: 'short' }).toUpperCase(),
    day: String(d.getDate()).padStart(2, '0'),
  };
}
