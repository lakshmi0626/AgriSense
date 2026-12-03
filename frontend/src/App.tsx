import { NavLink, Navigate, Route, Routes } from 'react-router-dom';
import {
  Bell,
  Camera,
  CloudSun,
  Globe2,
  Home,
  MessageCircle,
  Shield,
  Sprout,
  User as UserIcon,
  Users,
} from 'lucide-react';
import { useTranslation } from 'react-i18next';
import { AuthProvider, useAuth } from './context/AuthContext';
import AdminPage from './pages/AdminPage';
import AgriBotPage from './pages/AgriBotPage';
import AuthPage from './pages/AuthPage';
import CropDoctorPage from './pages/CropDoctorPage';
import ExpertsPage from './pages/ExpertsPage';
import FarmerHomePage from './pages/FarmerHomePage';
import MyCropsPage from './pages/MyCropsPage';
import NotificationsPage from './pages/NotificationsPage';
import ProfilePage from './pages/ProfilePage';
import WeatherPage from './pages/WeatherPage';

function AppShell() {
  const { t } = useTranslation();
  const { user, loading, language, setLanguage } = useAuth();

  if (loading) {
    return (
      <div className="min-h-screen bg-white flex flex-col items-center justify-center gap-3 text-[#1b6b3a]">
        <Sprout size={36} className="animate-pulse" />
        <p className="text-sm font-bold">Loading AgriSense...</p>
      </div>
    );
  }

  if (!user) {
    return <AuthPage />;
  }

  const bottomNav =
    user.role === 'admin'
      ? [
          { to: '/', label: t('admin'), icon: Shield },
          { to: '/crop-doctor', label: t('cropDoctor'), icon: Camera },
          { to: '/agribot', label: t('agriBot'), icon: MessageCircle },
          { to: '/experts', label: t('experts'), icon: Users },
          { to: '/profile', label: t('profile'), icon: UserIcon },
        ]
      : user.role === 'expert'
      ? [
          { to: '/', label: t('expertDesk'), icon: Users },
          { to: '/crop-doctor', label: t('cropDoctor'), icon: Camera },
          { to: '/agribot', label: t('agriBot'), icon: MessageCircle },
          { to: '/weather', label: t('weather'), icon: CloudSun },
          { to: '/profile', label: t('profile'), icon: UserIcon },
        ]
      : [
          { to: '/', label: t('home'), icon: Home },
          { to: '/crop-doctor', label: t('cropDoctor'), icon: Camera },
          { to: '/agribot', label: t('agriBot'), icon: MessageCircle },
          { to: '/experts', label: t('experts'), icon: Users },
          { to: '/profile', label: t('profile'), icon: UserIcon },
        ];

  return (
    <div className="min-h-screen bg-white text-[#1e3124] flex flex-col">
      {/* Top App Bar */}
      <header className="sticky top-0 z-30 bg-white/95 backdrop-blur border-b border-[#e3ebe1]">
        <div className="max-w-2xl mx-auto px-4 h-14 flex items-center justify-between">
          <NavLink to="/" className="flex items-center gap-2.5">
            <span className="w-9 h-9 rounded-xl bg-[#eaf4ec] text-[#1b6b3a] flex items-center justify-center">
              <Sprout size={20} />
            </span>
            <div>
              <span className="font-bold text-base tracking-tight block leading-none">{t('brand')}</span>
              <span className="text-[10px] text-[#617366] uppercase font-semibold">{user.role}</span>
            </div>
          </NavLink>

          <div className="flex items-center gap-2">
            <button
              type="button"
              onClick={() => setLanguage(language === 'en' ? 'te' : 'en')}
              className="flex items-center gap-1 px-2.5 py-1.5 rounded-xl bg-[#f8f6ee] border border-[#ebe6d5] text-xs font-bold text-[#1b6b3a]"
            >
              <Globe2 size={14} />
              {language === 'en' ? 'తెలుగు' : 'English'}
            </button>
            <NavLink
              to="/notifications"
              className="p-2 rounded-xl border border-[#e3ebe1] text-[#1e3124]"
              aria-label={t('notifications')}
            >
              <Bell size={17} />
            </NavLink>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="flex-1 w-full max-w-2xl mx-auto px-4 pt-4 pb-24">
        <Routes>
          <Route
            path="/"
            element={
              user.role === 'admin' ? (
                <AdminPage />
              ) : user.role === 'expert' ? (
                <ExpertsPage />
              ) : (
                <FarmerHomePage />
              )
            }
          />
          <Route path="/crop-doctor" element={<CropDoctorPage />} />
          <Route path="/agribot" element={<AgriBotPage />} />
          <Route path="/experts" element={<ExpertsPage />} />
          <Route path="/my-crops" element={<MyCropsPage />} />
          <Route path="/weather" element={<WeatherPage />} />
          <Route path="/notifications" element={<NotificationsPage />} />
          <Route path="/profile" element={<ProfilePage />} />
          <Route
            path="/admin"
            element={user.role === 'admin' ? <AdminPage /> : <Navigate to="/" replace />}
          />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </main>

      {/* Mobile-First Fixed Bottom Navigation */}
      <nav
        aria-label="Bottom Navigation"
        className="fixed bottom-0 inset-x-0 z-30 bg-white border-t border-[#e3ebe1] safe-bottom"
      >
        <div className="max-w-2xl mx-auto grid grid-cols-5 h-16 px-1">
          {bottomNav.map(({ to, label, icon: Icon }) => (
            <NavLink
              key={to}
              to={to}
              end={to === '/'}
              className={({ isActive }) =>
                `flex flex-col items-center justify-center gap-0.5 text-[10px] font-bold transition ${
                  isActive ? 'text-[#1b6b3a]' : 'text-[#617366]'
                }`
              }
            >
              {({ isActive }) => (
                <>
                  <span
                    className={`px-3 py-1 rounded-full ${
                      isActive ? 'bg-[#eaf4ec]' : 'bg-transparent'
                    }`}
                  >
                    <Icon size={19} />
                  </span>
                  <span className="truncate max-w-full">{label}</span>
                </>
              )}
            </NavLink>
          ))}
        </div>
      </nav>
    </div>
  );
}

export default function App() {
  return (
    <AuthProvider>
      <AppShell />
    </AuthProvider>
  );
}
