import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import {
  AlertTriangle,
  ArrowRight,
  Bell,
  Camera,
  CloudSun,
  Droplets,
  Leaf,
  MapPin,
  MessageCircle,
  Sprout,
  Users,
} from 'lucide-react';
import { useTranslation } from 'react-i18next';
import { cropsApi, diagnosesApi, notificationsApi, weatherApi } from '../api';
import { useAuth } from '../context/AuthContext';
import type { Crop, CropDiagnosis, FarmingTip, NotificationItem, WeatherData } from '../types';

export default function FarmerHomePage() {
  const { t } = useTranslation();
  const { user, language } = useAuth();
  const [weather, setWeather] = useState<WeatherData | null>(null);
  const [weatherErr, setWeatherErr] = useState('');
  const [crops, setCrops] = useState<Crop[]>([]);
  const [diagnoses, setDiagnoses] = useState<CropDiagnosis[]>([]);
  const [tips, setTips] = useState<FarmingTip[]>([]);
  const [notifications, setNotifications] = useState<NotificationItem[]>([]);

  useEffect(() => {
    cropsApi.list().then(setCrops).catch(() => setCrops([]));
    diagnosesApi.list().then(setDiagnoses).catch(() => setDiagnoses([]));
    notificationsApi.tips().then(setTips).catch(() => setTips([]));
    notificationsApi.list().then(setNotifications).catch(() => setNotifications([]));
    weatherApi
      .get()
      .then(setWeather)
      .catch(() => setWeatherErr('Live weather unavailable offline'));
  }, []);

  const unreadCount = notifications.filter((n) => !n.is_read).length;
  const recentDiag = diagnoses[0];

  return (
    <div className="space-y-5">
      {/* Welcome Banner */}
      <section className="green-gradient text-white rounded-3xl p-5 shadow-sm">
        <div className="flex items-start justify-between gap-3">
          <div>
            <p className="text-xs font-semibold uppercase tracking-wider text-[#c9e6d0]">
              {t('welcomeBack')}
            </p>
            <h2 className="text-2xl font-bold mt-1">{user?.full_name}</h2>
            <p className="text-xs text-[#dceee0] mt-1 flex items-center gap-1.5">
              <MapPin size={13} />
              {user?.farmer_profile?.village
                ? `${user.farmer_profile.village}, ${user.farmer_profile.district || ''}`
                : user?.farmer_profile?.district || user?.farmer_profile?.state || 'Andhra Pradesh'}
            </p>
          </div>
          <Link
            to="/notifications"
            className="relative p-2.5 rounded-2xl bg-white/15 hover:bg-white/25 transition"
            aria-label={t('notifications')}
          >
            <Bell size={20} />
            {unreadCount > 0 && (
              <span className="absolute -top-1 -right-1 w-5 h-5 rounded-full bg-[#f5e396] text-[#144d2a] text-[10px] font-bold flex items-center justify-center">
                {unreadCount}
              </span>
            )}
          </Link>
        </div>

        <Link
          to="/crop-doctor"
          className="mt-4 w-full flex items-center justify-between bg-white text-[#1b6b3a] px-4 py-3.5 rounded-2xl font-bold text-sm shadow-xs active:scale-[0.99] transition"
        >
          <span className="flex items-center gap-2.5">
            <Camera size={20} />
            {t('scanLeaf')}
          </span>
          <ArrowRight size={18} />
        </Link>
      </section>

      {/* Location & Weather Card */}
      <Link
        to="/weather"
        className="block cream-card rounded-3xl p-4 hover:border-[#1b6b3a]/40 transition"
      >
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="w-11 h-11 rounded-2xl bg-[#eaf4ec] text-[#1b6b3a] flex items-center justify-center">
              <CloudSun size={22} />
            </div>
            <div>
              <p className="text-xs font-semibold text-[#617366]">
                {weather ? weather.location_name : t('weather')}
              </p>
              <p className="text-lg font-bold text-[#1e3124]">
                {weather ? `${weather.temperature_c.toFixed(1)}°C • ${weather.condition_text}` : weatherErr || 'Loading weather...'}
              </p>
            </div>
          </div>
          {weather && (
            <div className="text-right text-xs text-[#617366] space-y-0.5">
              <div className="flex items-center justify-end gap-1">
                <Droplets size={13} className="text-[#1b6b3a]" />
                {weather.humidity_pct}%
              </div>
              <div>{weather.rainfall_mm} mm</div>
            </div>
          )}
        </div>
      </Link>

      {/* Quick Action Cards */}
      <section className="grid grid-cols-2 gap-3">
        <Link
          to="/crop-doctor"
          className="rounded-3xl p-4 border border-[#e3ebe1] bg-white hover:border-[#1b6b3a] transition flex flex-col gap-2.5"
        >
          <span className="w-11 h-11 rounded-2xl bg-[#eaf4ec] text-[#1b6b3a] flex items-center justify-center">
            <Camera size={22} />
          </span>
          <div>
            <h3 className="font-bold text-sm text-[#1e3124]">{t('cropDoctor')}</h3>
            <p className="text-xs text-[#617366] mt-0.5 line-clamp-2">{t('scanLeafDesc')}</p>
          </div>
        </Link>

        <Link
          to="/agribot"
          className="rounded-3xl p-4 border border-[#e3ebe1] bg-white hover:border-[#1b6b3a] transition flex flex-col gap-2.5"
        >
          <span className="w-11 h-11 rounded-2xl bg-[#eaf4ec] text-[#1b6b3a] flex items-center justify-center">
            <MessageCircle size={22} />
          </span>
          <div>
            <h3 className="font-bold text-sm text-[#1e3124]">{t('agriBot')}</h3>
            <p className="text-xs text-[#617366] mt-0.5 line-clamp-2">{t('askAgriBotDesc')}</p>
          </div>
        </Link>

        <Link
          to="/experts"
          className="rounded-3xl p-4 border border-[#e3ebe1] bg-white hover:border-[#1b6b3a] transition flex flex-col gap-2.5"
        >
          <span className="w-11 h-11 rounded-2xl bg-[#eaf4ec] text-[#1b6b3a] flex items-center justify-center">
            <Users size={22} />
          </span>
          <div>
            <h3 className="font-bold text-sm text-[#1e3124]">{t('askExpert')}</h3>
            <p className="text-xs text-[#617366] mt-0.5 line-clamp-2">{t('askExpertDesc')}</p>
          </div>
        </Link>

        <Link
          to="/my-crops"
          className="rounded-3xl p-4 border border-[#e3ebe1] bg-white hover:border-[#1b6b3a] transition flex flex-col gap-2.5"
        >
          <span className="w-11 h-11 rounded-2xl bg-[#eaf4ec] text-[#1b6b3a] flex items-center justify-center">
            <Sprout size={22} />
          </span>
          <div>
            <h3 className="font-bold text-sm text-[#1e3124]">
              {t('myCrops')} ({crops.length})
            </h3>
            <p className="text-xs text-[#617366] mt-0.5 line-clamp-2">{t('manageCropsDesc')}</p>
          </div>
        </Link>
      </section>

      {/* Recent Diagnosis */}
      <section className="rounded-3xl border border-[#e3ebe1] bg-white p-4">
        <div className="flex items-center justify-between mb-3">
          <h3 className="font-bold text-base text-[#1e3124]">{t('recentDiagnosis')}</h3>
          <Link to="/crop-doctor" className="text-xs font-semibold text-[#1b6b3a]">
            {t('cropDoctor')} →
          </Link>
        </div>
        {recentDiag ? (
          <div className="cream-card rounded-2xl p-3.5 flex items-start justify-between gap-3">
            <div>
              <div className="flex items-center gap-2">
                <span className="px-2.5 py-0.5 rounded-full text-[11px] font-bold bg-[#eaf4ec] text-[#1b6b3a]">
                  {recentDiag.crop_type}
                </span>
                {recentDiag.is_uncertain && (
                  <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-[11px] font-semibold bg-amber-100 text-amber-800">
                    <AlertTriangle size={11} />
                    Verify
                  </span>
                )}
              </div>
              <p className="font-bold text-sm text-[#1e3124] mt-1.5">{recentDiag.predicted_disease}</p>
              <p className="text-xs text-[#617366] mt-0.5">
                {t('confidence')}: {(recentDiag.confidence * 100).toFixed(1)}%
              </p>
            </div>
            <Link
              to={`/agribot?diagnosis=${recentDiag.id}`}
              className="shrink-0 px-3 py-2 rounded-xl bg-[#1b6b3a] text-white text-xs font-semibold"
            >
              {t('askAgriBot')}
            </Link>
          </div>
        ) : (
          <p className="text-xs text-[#617366]">{t('noDiagnosesYet')}</p>
        )}
      </section>

      {/* Seasonal Farming Tips */}
      <section className="space-y-2.5">
        <h3 className="font-bold text-base text-[#1e3124]">{t('seasonalTips')}</h3>
        {tips.slice(0, 3).map((tip) => (
          <article key={tip.id} className="cream-card rounded-2xl p-4">
            <div className="flex items-center gap-2 mb-1">
              <Leaf size={14} className="text-[#1b6b3a]" />
              <span className="text-[11px] font-bold uppercase tracking-wide text-[#1b6b3a]">
                {tip.season} {tip.crop_type ? `• ${tip.crop_type}` : ''}
              </span>
            </div>
            <h4 className="font-bold text-sm text-[#1e3124]">
              {language === 'te' ? tip.title_te : tip.title_en}
            </h4>
            <p className="text-xs text-[#617366] mt-1 leading-relaxed">
              {language === 'te' ? tip.content_te : tip.content_en}
            </p>
          </article>
        ))}
      </section>
    </div>
  );
}
