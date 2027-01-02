const API_BASE = import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000/api';

function getAccessToken() { return localStorage.getItem('resolvex_access_token'); }
function setTokens(data) {
  if (data.access) localStorage.setItem('resolvex_access_token', data.access);
  if (data.refresh) localStorage.setItem('resolvex_refresh_token', data.refresh);
}
export function clearSession() {
  localStorage.removeItem('resolvex_access_token');
  localStorage.removeItem('resolvex_refresh_token');
  localStorage.removeItem('resolvex_business_id');
}
export async function apiRequest(path, options = {}) {
  const token = getAccessToken();
  const headers = { ...(options.body instanceof FormData ? {} : { 'Content-Type': 'application/json' }), ...(token ? { Authorization: `Bearer ${token}` } : {}), ...options.headers };
  const response = await fetch(`${API_BASE}${path}`, { ...options, headers });
  const body = response.status === 204 ? null : await response.json().catch(() => ({}));
  if (!response.ok) {
    const detail = body?.detail || Object.values(body || {}).flat().join(' ') || `Request failed (${response.status})`;
    throw new Error(detail);
  }
  return body;
}
export async function login(email, password) {
  const data = await apiRequest('/auth/login/', { method: 'POST', body: JSON.stringify({ email, password }) });
  setTokens(data); return data;
}
export async function register(payload) { return apiRequest('/auth/register/', { method: 'POST', body: JSON.stringify(payload) }); }
export const getMe = () => apiRequest('/auth/me/');
export const getBusinesses = () => apiRequest('/businesses/mine/');
export const createBusiness = (payload) => apiRequest('/businesses/create/', { method: 'POST', body: JSON.stringify(payload) });
export const getDepartments = (businessId) => apiRequest(`/businesses/${businessId}/departments/`);
export const createDepartment = (businessId, payload) => apiRequest(`/businesses/${businessId}/departments/`, { method: 'POST', body: JSON.stringify(payload) });
export const getCustomers = (businessId) => apiRequest(`/businesses/${businessId}/customers/`);
export const createCustomer = (businessId, payload) => apiRequest(`/businesses/${businessId}/customers/`, { method: 'POST', body: JSON.stringify(payload) });

export const sendAIMessage = (businessId, payload) => apiRequest(`/businesses/${businessId}/ai/chat/`, { method: 'POST', body: JSON.stringify(payload) });
export const analyzeComplaint = (businessId, complaint) => apiRequest(`/businesses/${businessId}/ai/analyze-complaint/`, { method: 'POST', body: JSON.stringify({ complaint }) });

export const getKnowledgeDocuments = (businessId) => apiRequest(`/businesses/${businessId}/knowledge/`);
export const uploadKnowledgeDocument = (businessId, file) => {
  const form = new FormData();
  form.append('file', file);
  return apiRequest(`/businesses/${businessId}/knowledge/`, { method: 'POST', body: form });
};
export const deleteKnowledgeDocument = (businessId, documentId) => apiRequest(`/businesses/${businessId}/knowledge/${documentId}/`, { method: 'DELETE' });

// Phase 6: Smart ticket management
export const getTickets = (businessId, params = {}) => {
  const query = new URLSearchParams(Object.entries(params).filter(([, value]) => value && value !== "All"));
  return apiRequest(`/businesses/${businessId}/tickets/${query.toString() ? `?${query}` : ""}`);
};
export const createTicket = (businessId, payload) => apiRequest(`/businesses/${businessId}/tickets/`, { method: "POST", body: JSON.stringify(payload) });
export const updateTicket = (businessId, ticketId, payload) => apiRequest(`/businesses/${businessId}/tickets/${ticketId}/`, { method: "PATCH", body: JSON.stringify(payload) });
export const getBusinessAgents = (businessId) => apiRequest(`/businesses/${businessId}/tickets/agents/`);

// Phase 7: tenant-scoped business intelligence
export const getBusinessInsights = (businessId, days = 30) => apiRequest(`/businesses/${businessId}/insights/?days=${encodeURIComponent(days)}`);


// Phase 10: AI interaction analytics, scoped to the selected business workspace.
export const getAIInteractionAnalytics = (businessId) => apiRequest(`/businesses/${businessId}/ai/analytics/`);
