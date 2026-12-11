const API_BASE = '/api';

export async function apiRequest(path, options = {}) {
  const token = localStorage.getItem('eventra_token');
  const headers = {
    'Content-Type': 'application/json',
    ...(token ? { Authorization: `Bearer ${token}` } : {}),
    ...(options.headers || {}),
  };

  const res = await fetch(`${API_BASE}${path}`, {
    ...options,
    headers,
  });

  if (res.status === 401) {
    localStorage.removeItem('eventra_token');
    localStorage.removeItem('eventra_user');
    window.dispatchEvent(new Event('eventra:unauthorized'));
  }

  if (res.status === 204) {
    return null;
  }

  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    throw new Error(data.detail || `Request failed (${res.status})`);
  }
  return data;
}
