import { afterEach, describe, expect, it } from 'vitest';
import { buildWsUrl, clearTokens, getAccessToken, setTokens } from './api';

afterEach(() => clearTokens());

describe('API authentication storage', () => {
  it('stores and clears access and refresh tokens', () => {
    setTokens('access-value', 'refresh-value');
    expect(getAccessToken()).toBe('access-value');
    expect(localStorage.getItem('agrisense_refresh_token')).toBe('refresh-value');
    clearTokens();
    expect(getAccessToken()).toBeNull();
    expect(localStorage.getItem('agrisense_refresh_token')).toBeNull();
  });

  it('encodes the access token in the consultation websocket URL', () => {
    setTokens('token with spaces', 'refresh-value');
    expect(buildWsUrl('consult-123')).toContain(
      '/ws/consultations/consult-123?token=token%20with%20spaces'
    );
  });
});
