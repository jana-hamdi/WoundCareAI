/* Update API_BASE when Member 2 shares the Flask server URL. */
const API_BASE = 'http://127.0.0.1:5000/api';

async function apiRequest(path, options = {}) {
  const response = await fetch(`${API_BASE}${path}`, {
    credentials: 'include',
    ...options,
    headers: { ...(options.headers || {}) }
  });
  const data = await response.json().catch(() => ({}));
  if (!response.ok) throw new Error(data.message || data.error || `Request failed (${response.status})`);
  return data;
}

function formatArea(value) {
  if (value === null || value === undefined || value === '') return 'Not available';
  return `${Number(value).toFixed(2)} cm²`;
}
