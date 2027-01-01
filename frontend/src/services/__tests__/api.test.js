import { afterEach, describe, expect, it, vi } from 'vitest';
import { apiRequest, clearSession } from '../api.js';

afterEach(() => {
  localStorage.clear();
  vi.unstubAllGlobals();
});

describe('apiRequest', () => {
  it('adds the bearer token and parses successful JSON', async () => {
    localStorage.setItem('resolvex_access_token', 'test-token');
    const fetchMock = vi.fn().mockResolvedValue({
      ok: true,
      status: 200,
      json: async () => ({ status: 'ok' }),
    });
    vi.stubGlobal('fetch', fetchMock);

    await expect(apiRequest('/health/')).resolves.toEqual({ status: 'ok' });
    expect(fetchMock).toHaveBeenCalledWith(
      expect.stringContaining('/health/'),
      expect.objectContaining({
        headers: expect.objectContaining({ Authorization: 'Bearer test-token' }),
      }),
    );
  });

  it('throws a readable API error', async () => {
    vi.stubGlobal('fetch', vi.fn().mockResolvedValue({
      ok: false,
      status: 403,
      json: async () => ({ detail: 'Access denied' }),
    }));
    await expect(apiRequest('/private/')).rejects.toThrow('Access denied');
  });

  it('clears all locally stored session values', () => {
    localStorage.setItem('resolvex_access_token', 'access');
    localStorage.setItem('resolvex_refresh_token', 'refresh');
    localStorage.setItem('resolvex_business_id', 'business');
    clearSession();
    expect(localStorage.length).toBe(0);
  });
});

describe('AI interaction analytics', () => {
  it('requests analytics for the selected business workspace', async () => {
    const fetchMock = vi.fn().mockResolvedValue({
      ok: true,
      status: 200,
      json: async () => ({ conversation_count: 3 }),
    });
    vi.stubGlobal('fetch', fetchMock);
    const { getAIInteractionAnalytics } = await import('../api.js');
    await expect(getAIInteractionAnalytics('business-123')).resolves.toEqual({ conversation_count: 3 });
    expect(fetchMock).toHaveBeenCalledWith(
      expect.stringContaining('/businesses/business-123/ai/analytics/'),
      expect.any(Object),
    );
  });
});
