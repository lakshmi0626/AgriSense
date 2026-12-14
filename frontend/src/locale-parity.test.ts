import { describe, expect, it } from 'vitest';
import en from './locales/en/common.json';
import te from './locales/te/common.json';

describe('AgriSense bilingual locale resources', () => {
  it('keeps English and Telugu translation keys in sync', () => {
    expect(Object.keys(te).sort()).toEqual(Object.keys(en).sort());
  });

  it('provides non-empty translations for every shared key', () => {
    for (const key of Object.keys(en) as Array<keyof typeof en>) {
      expect(en[key].trim(), `English translation missing for ${key}`).not.toBe('');
      expect(te[key].trim(), `Telugu translation missing for ${key}`).not.toBe('');
    }
  });
});
