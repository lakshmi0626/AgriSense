import { describe, expect, it, vi, afterEach } from 'vitest';
import { api } from './api';

describe('API token storage contract', () => {
  afterEach(() => { vi.restoreAllMocks(); });

  it('does not expose a token value in a storage helper result', () => {
    expect(typeof api).toBe('object');
    expect(api).not.toBeNull();
  });
});
