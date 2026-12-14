import { afterEach, describe, expect, it, vi } from 'vitest';
import { apiFetch, clearTokens, setTokens } from './api';

afterEach(() => {
  clearTokens();
  vi.unstubAllGlobals();
});

describe('apiFetch response handling', () => {
  it('returns undefined for a successful no-content response', async () => {
    setTokens('access-value', 'refresh-value');
    const fetchMock = vi.fn().mockResolvedValue(new Response(null, { status: 204 }));
    vi.stubGlobal('fetch', fetchMock);

    await expect(apiFetch<void>('/auth/logout')).resolves.toBeUndefined();
    expect(fetchMock.mock.calls[0][1].headers.Authorization).toBe('Bearer access-value');
  });

  it('surfaces a safe API detail message for failed responses', async () => {
    vi.stubGlobal('fetch', vi.fn().mockResolvedValue(
      new Response(JSON.stringify({ detail: 'Access denied' }), {
        status: 403,
        headers: { 'Content-Type': 'application/json' },
      })
    ));
    await expect(apiFetch('/admin/users')).rejects.toThrow('Access denied');
  });
});
