import { describe, expect, it } from 'vitest';
import en from './locales/en/common.json';
import te from './locales/te/common.json';

describe('locale resource structure', () => {
  it('loads both supported locale dictionaries as objects', () => {
    expect(en).toBeTypeOf('object');
    expect(te).toBeTypeOf('object');
    expect(en).not.toBeNull();
    expect(te).not.toBeNull();
  });

  it('provides non-empty dictionaries for both languages', () => {
    expect(Object.keys(en).length).toBeGreaterThan(0);
    expect(Object.keys(te).length).toBeGreaterThan(0);
  });
});
