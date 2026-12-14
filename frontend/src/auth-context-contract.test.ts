import { describe, expect, it } from 'vitest';
import * as authContext from './context/AuthContext';

describe('authentication context module', () => {
  it('exports the provider and authentication hook', () => {
    expect(authContext).toHaveProperty('AuthProvider');
    expect(authContext).toHaveProperty('useAuth');
  });
});
