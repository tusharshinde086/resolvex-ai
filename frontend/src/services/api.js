const API_BASE = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api/v1';
const MOCK = import.meta.env.VITE_USE_MOCK_DATA !== 'false';

export async function apiRequest(path, options = {}) {
  if (MOCK) throw new Error('MOCK_MODE');
  const token = localStorage.getItem('resolvex_access_token');
  const response = await fetch(`${API_BASE}${path}`, {
    ...options,
    headers: { 'Content-Type': 'application/json', ...(token ? { Authorization: `Bearer ${token}` } : {}), ...options.headers },
  });
  if (!response.ok) throw new Error(`API request failed (${response.status})`);
  return response.status === 204 ? null : response.json();
}
export const getDashboard = () => apiRequest('/analytics/dashboard/');
export const getTickets = () => apiRequest('/tickets/');
export const createTicket = (payload) => apiRequest('/tickets/', { method: 'POST', body: JSON.stringify(payload) });
export const askAssistant = (message, businessId) => apiRequest('/ai/chat/', { method: 'POST', body: JSON.stringify({ message, business_id: businessId }) });
