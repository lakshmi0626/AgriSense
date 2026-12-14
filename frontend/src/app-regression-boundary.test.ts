import { describe, expect, it } from 'vitest';
import { render, screen } from '@testing-library/react';
import App from './App';

describe('AgriSense application shell', () => {
  it('renders the application without throwing', () => {
    expect(() => render(<App />)).not.toThrow();
  });
});
