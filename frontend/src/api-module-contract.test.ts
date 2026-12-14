import { describe, expect, it } from 'vitest';
import * as apiModule from './api';

describe('frontend API module exports', () => {
  it('exposes authentication, crop and diagnosis service groups', () => {
    expect(apiModule).toHaveProperty('authApi');
    expect(apiModule).toHaveProperty('cropsApi');
    expect(apiModule).toHaveProperty('diagnosisApi');
  });
});
