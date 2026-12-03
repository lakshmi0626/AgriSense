import { FormEvent, useEffect, useState } from 'react';
import { CloudRain, CloudSun, Droplets, MapPin, Search, Wind } from 'lucide-react';
import { Bar, BarChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts';
import { useTranslation } from 'react-i18next';
import { weatherApi } from '../api';
import type { WeatherData } from '../types';

export default function WeatherPage() {
  const { t } = useTranslation();
  const [location, setLocation] = useState('');
  const [weather, setWeather] = useState<WeatherData | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  async function loadWeather(loc?: string) {
    setLoading(true);
    setError('');
    try {
      const data = await weatherApi.get(loc ? { location: loc } : undefined);
      setWeather(data);
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : 'Unable to fetch weather');
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    loadWeather();
  }, []);

  function onSearch(e: FormEvent) {
    e.preventDefault();
    if (location.trim()) loadWeather(location.trim());
  }

  return (
    <div className="space-y-4">
      <form onSubmit={onSearch} className="flex gap-2">
        <div className="relative flex-1">
          <Search size={16} className="absolute left-3.5 top-3.5 text-[#617366]" />
          <input
            value={location}
            onChange={(e) => setLocation(e.target.value)}
            placeholder="Search village or district (e.g. Guntur, Warangal)"
            className="w-full pl-9 pr-3 py-3 rounded-2xl border border-[#e3ebe1] bg-white text-xs"
          />
        </div>
        <button
          type="submit"
          className="px-4 py-3 rounded-2xl bg-[#1b6b3a] text-white text-xs font-bold"
        >
          Check
        </button>
      </form>

      {loading && <p className="text-xs text-[#617366]">Loading live weather...</p>}
      {error && (
        <div className="p-3 rounded-2xl bg-red-50 border border-red-200 text-xs text-red-700">{error}</div>
      )}

      {weather && (
        <>
          <section className="green-gradient text-white rounded-3xl p-5 space-y-4">
            <div className="flex items-start justify-between">
              <div>
                <p className="text-xs text-[#cde8d4] flex items-center gap-1">
                  <MapPin size={13} /> {weather.location_name}
                </p>
                <h2 className="text-4xl font-bold mt-1">{weather.temperature_c.toFixed(1)}°C</h2>
                <p className="text-sm text-[#e6f3e9] mt-0.5">{weather.condition_text}</p>
              </div>
              <CloudSun size={44} className="text-[#f5e396]" />
            </div>

            <div className="grid grid-cols-3 gap-2 pt-2 border-t border-white/20 text-xs">
              <div className="flex items-center gap-1.5">
                <Droplets size={15} /> Humidity: {weather.humidity_pct}%
              </div>
              <div className="flex items-center gap-1.5">
                <CloudRain size={15} /> Rain: {weather.rainfall_mm} mm
              </div>
              <div className="flex items-center gap-1.5">
                <Wind size={15} /> {weather.wind_speed_kmh} km/h
              </div>
            </div>
          </section>

          <section className="rounded-3xl border border-[#e3ebe1] bg-white p-4 space-y-3">
            <h3 className="font-bold text-sm text-[#1e3124]">5-Day Rainfall Forecast (mm)</h3>
            <div className="h-44">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={weather.forecast}>
                  <XAxis dataKey="date" tick={{ fontSize: 10 }} tickFormatter={(d) => String(d).slice(5)} />
                  <YAxis tick={{ fontSize: 10 }} />
                  <Tooltip />
                  <Bar dataKey="rainfall_mm" fill="#1b6b3a" radius={[8, 8, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </section>

          <section className="space-y-2">
            <h3 className="font-bold text-sm text-[#1e3124]">{t('weather')} Forecast</h3>
            {weather.forecast.map((day) => (
              <div
                key={day.date}
                className="cream-card rounded-2xl px-4 py-3 flex items-center justify-between text-xs"
              >
                <div>
                  <p className="font-bold text-[#1e3124]">{day.date}</p>
                  <p className="text-[#617366]">{day.condition_text}</p>
                </div>
                <div className="text-right">
                  <p className="font-bold text-[#1b6b3a]">
                    {day.temp_min_c.toFixed(0)}° / {day.temp_max_c.toFixed(0)}°C
                  </p>
                  <p className="text-[#617366]">
                    Rain {day.rainfall_mm} mm ({day.rain_probability_pct}%)
                  </p>
                </div>
              </div>
            ))}
          </section>
        </>
      )}
    </div>
  );
}
