import { afterEach, describe, expect, it, vi } from 'vitest';
import { MemoryRouter } from 'react-router-dom';
import { cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react';
import '@testing-library/jest-dom/vitest';
import './i18n';
import App from './App';

afterEach(() => {
  cleanup();
  localStorage.clear();
  vi.restoreAllMocks();
});

describe('AgriSense Mobile-First PWA', () => {
  it('renders auth screen with English/Telugu toggle and farmer/expert role selector', () => {
    render(
      <MemoryRouter>
        <App />
      </MemoryRouter>
    );

    expect(screen.getByText('AgriSense')).toBeInTheDocument();
    expect(screen.getAllByRole('button', { name: /Sign In/i }).length).toBeGreaterThanOrEqual(1);
    expect(screen.getByRole('button', { name: /Create Account/i })).toBeInTheDocument();

    fireEvent.click(screen.getByRole('button', { name: /Create Account/i }));
    expect(screen.getByRole('button', { name: /Farmer/i })).toBeInTheDocument();
    expect(screen.getByRole('button', { name: /Agriculture Expert/i })).toBeInTheDocument();

    fireEvent.click(screen.getByRole('button', { name: 'తెలుగు' }));
    expect(screen.getByText('అగ్రిసెన్స్')).toBeInTheDocument();
  });

  it('renders Farmer Home dashboard and bottom navigation when authenticated', async () => {
    localStorage.setItem('agrisense_access_token', 'test-token');
    localStorage.setItem('agrisense_refresh_token', 'test-refresh');

    vi.spyOn(globalThis, 'fetch').mockImplementation((input: RequestInfo | URL) => {
      const url = String(input);
      if (url.endsWith('/auth/me')) {
        return Promise.resolve(
          new Response(
            JSON.stringify({
              id: 'u1',
              full_name: 'Raju Farmer',
              email: 'raju@example.com',
              role: 'farmer',
              preferred_language: 'en',
              is_active: true,
              created_at: new Date().toISOString(),
              farmer_profile: { village: 'Tenali', district: 'Guntur', state: 'Andhra Pradesh', preferred_crops: [] },
            }),
            { status: 200, headers: { 'Content-Type': 'application/json' } }
          )
        );
      }
      if (url.includes('/weather')) {
        return Promise.resolve(
          new Response(
            JSON.stringify({
              id: 'w1',
              location_name: 'Guntur, Andhra Pradesh',
              latitude: 16.3,
              longitude: 80.4,
              temperature_c: 30.2,
              humidity_pct: 64,
              rainfall_mm: 0,
              wind_speed_kmh: 10,
              condition_code: 1,
              condition_text: 'Mainly clear',
              forecast: [],
              source: 'open-meteo',
              recorded_at: new Date().toISOString(),
            }),
            { status: 200, headers: { 'Content-Type': 'application/json' } }
          )
        );
      }
      return Promise.resolve(
        new Response(JSON.stringify([]), { status: 200, headers: { 'Content-Type': 'application/json' } })
      );
    });

    render(
      <MemoryRouter>
        <App />
      </MemoryRouter>
    );

    await waitFor(() => expect(screen.getByText('Raju Farmer')).toBeInTheDocument());
    await waitFor(() => expect(screen.getByText(/30\.2°C/)).toBeInTheDocument());
    const bottomNav = screen.getByRole('navigation', { name: 'Bottom Navigation' });
    expect(bottomNav).toHaveTextContent('Home');
    expect(bottomNav).toHaveTextContent('Crop Doctor');
    expect(bottomNav).toHaveTextContent('AgriBot');
    expect(bottomNav).toHaveTextContent('Experts');
    expect(bottomNav).toHaveTextContent('Profile');
  });
});
