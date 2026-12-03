import { FormEvent, useState } from 'react';
import { Globe2, Leaf, ShieldCheck, Sprout, UserCheck } from 'lucide-react';
import { useTranslation } from 'react-i18next';
import { useAuth } from '../context/AuthContext';

export default function AuthPage() {
  const { t } = useTranslation();
  const { login, register, language, setLanguage } = useAuth();
  const [mode, setMode] = useState<'login' | 'register'>('login');
  const [role, setRole] = useState<'farmer' | 'expert'>('farmer');
  const [identifier, setIdentifier] = useState('');
  const [password, setPassword] = useState('');
  const [fullName, setFullName] = useState('');
  const [email, setEmail] = useState('');
  const [phone, setPhone] = useState('');
  const [district, setDistrict] = useState('');
  const [village, setVillage] = useState('');
  const [specialization, setSpecialization] = useState('Plant Pathology & Crop Protection');
  const [qualification, setQualification] = useState('');
  const [experienceYears, setExperienceYears] = useState('3');
  const [licenseNumber, setLicenseNumber] = useState('');
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);

  async function handleSubmit(e: FormEvent) {
    e.preventDefault();
    setError('');
    setBusy(true);
    try {
      if (mode === 'login') {
        await login(identifier, password);
      } else {
        await register({
          full_name: fullName,
          email,
          phone: phone.trim() || undefined,
          password,
          role,
          preferred_language: language,
          village: role === 'farmer' ? village.trim() || undefined : undefined,
          district: role === 'farmer' ? district.trim() || undefined : undefined,
          specialization: role === 'expert' ? specialization : undefined,
          qualification: role === 'expert' ? qualification.trim() || undefined : undefined,
          experience_years: role === 'expert' ? Number(experienceYears) || 0 : 0,
          license_number: role === 'expert' ? licenseNumber.trim() || undefined : undefined,
        });
      }
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : 'Authentication failed');
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="min-h-screen bg-white flex flex-col justify-between px-4 py-6 max-w-md mx-auto">
      <div>
        <div className="flex items-center justify-between mb-6">
          <div className="flex items-center gap-3">
            <div className="w-11 h-11 rounded-2xl bg-[#eaf4ec] text-[#1b6b3a] flex items-center justify-center">
              <Sprout size={24} />
            </div>
            <div>
              <h1 className="text-xl font-bold tracking-tight text-[#1e3124]">{t('brand')}</h1>
              <p className="text-xs text-[#617366]">{t('tagline')}</p>
            </div>
          </div>
          <button
            type="button"
            onClick={() => setLanguage(language === 'en' ? 'te' : 'en')}
            className="flex items-center gap-1.5 px-3 py-2 rounded-xl border border-[#e3ebe1] bg-[#f8f6ee] text-xs font-semibold text-[#1b6b3a]"
          >
            <Globe2 size={15} />
            {language === 'en' ? 'తెలుగు' : 'English'}
          </button>
        </div>

        <div className="green-gradient text-white rounded-3xl p-5 mb-6 shadow-sm">
          <span className="inline-flex items-center gap-1.5 text-[11px] font-semibold uppercase tracking-wider text-[#cde8d4] mb-1.5">
            <Leaf size={13} />
            Mobile-First Crop Doctor
          </span>
          <h2 className="text-xl font-bold leading-snug">
            {language === 'te'
              ? 'మీ పంట ఆకులను స్కాన్ చేసి తక్షణ సలహా పొందండి'
              : 'Instant AI leaf scanning & Telugu/English expert support'}
          </h2>
        </div>

        <div className="grid grid-cols-2 gap-2 p-1 rounded-2xl bg-[#f8f6ee] border border-[#ebe6d5] mb-5">
          <button
            type="button"
            onClick={() => {
              setMode('login');
              setError('');
            }}
            className={`py-2.5 rounded-xl text-sm font-semibold transition ${
              mode === 'login' ? 'bg-[#1b6b3a] text-white shadow-xs' : 'text-[#617366]'
            }`}
          >
            {t('signIn')}
          </button>
          <button
            type="button"
            onClick={() => {
              setMode('register');
              setError('');
            }}
            className={`py-2.5 rounded-xl text-sm font-semibold transition ${
              mode === 'register' ? 'bg-[#1b6b3a] text-white shadow-xs' : 'text-[#617366]'
            }`}
          >
            {t('createAccount')}
          </button>
        </div>

        <form onSubmit={handleSubmit} className="space-y-3.5">
          {mode === 'register' && (
            <>
              <div className="grid grid-cols-2 gap-2">
                <button
                  type="button"
                  onClick={() => setRole('farmer')}
                  className={`flex items-center justify-center gap-2 py-3 rounded-2xl border text-sm font-semibold ${
                    role === 'farmer'
                      ? 'border-[#1b6b3a] bg-[#eaf4ec] text-[#1b6b3a]'
                      : 'border-[#e3ebe1] bg-white text-[#617366]'
                  }`}
                >
                  <Sprout size={17} />
                  {t('farmerRole')}
                </button>
                <button
                  type="button"
                  onClick={() => setRole('expert')}
                  className={`flex items-center justify-center gap-2 py-3 rounded-2xl border text-sm font-semibold ${
                    role === 'expert'
                      ? 'border-[#1b6b3a] bg-[#eaf4ec] text-[#1b6b3a]'
                      : 'border-[#e3ebe1] bg-white text-[#617366]'
                  }`}
                >
                  <UserCheck size={17} />
                  {t('expertRole')}
                </button>
              </div>

              <div>
                <label className="block text-xs font-semibold text-[#617366] mb-1">Full Name</label>
                <input
                  required
                  minLength={2}
                  value={fullName}
                  onChange={(e) => setFullName(e.target.value)}
                  placeholder="e.g. Ramesh Kumar"
                  className="w-full px-3.5 py-3 rounded-xl border border-[#e3ebe1] bg-[#fcfdfb] text-sm focus:outline-none focus:border-[#1b6b3a]"
                />
              </div>
              <div>
                <label className="block text-xs font-semibold text-[#617366] mb-1">Email</label>
                <input
                  required
                  type="email"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  placeholder="farmer@example.com"
                  className="w-full px-3.5 py-3 rounded-xl border border-[#e3ebe1] bg-[#fcfdfb] text-sm focus:outline-none focus:border-[#1b6b3a]"
                />
              </div>
              <div>
                <label className="block text-xs font-semibold text-[#617366] mb-1">
                  Phone Number (optional)
                </label>
                <input
                  value={phone}
                  onChange={(e) => setPhone(e.target.value)}
                  placeholder="9876543210"
                  className="w-full px-3.5 py-3 rounded-xl border border-[#e3ebe1] bg-[#fcfdfb] text-sm focus:outline-none focus:border-[#1b6b3a]"
                />
              </div>

              {role === 'farmer' ? (
                <div className="grid grid-cols-2 gap-2.5">
                  <div>
                    <label className="block text-xs font-semibold text-[#617366] mb-1">Village</label>
                    <input
                      value={village}
                      onChange={(e) => setVillage(e.target.value)}
                      placeholder="Tenali"
                      className="w-full px-3.5 py-3 rounded-xl border border-[#e3ebe1] bg-[#fcfdfb] text-sm focus:outline-none focus:border-[#1b6b3a]"
                    />
                  </div>
                  <div>
                    <label className="block text-xs font-semibold text-[#617366] mb-1">District</label>
                    <input
                      value={district}
                      onChange={(e) => setDistrict(e.target.value)}
                      placeholder="Guntur"
                      className="w-full px-3.5 py-3 rounded-xl border border-[#e3ebe1] bg-[#fcfdfb] text-sm focus:outline-none focus:border-[#1b6b3a]"
                    />
                  </div>
                </div>
              ) : (
                <div className="space-y-3 cream-card rounded-2xl p-3.5">
                  <div className="flex items-center gap-2 text-xs font-semibold text-[#1b6b3a]">
                    <ShieldCheck size={15} />
                    Experts require administrator approval before appearing in the directory.
                  </div>
                  <input
                    required
                    value={specialization}
                    onChange={(e) => setSpecialization(e.target.value)}
                    placeholder="Specialization (e.g. Rice & Chilli Pathology)"
                    className="w-full px-3.5 py-2.5 rounded-xl border border-[#e3ebe1] bg-white text-sm"
                  />
                  <div className="grid grid-cols-2 gap-2">
                    <input
                      value={qualification}
                      onChange={(e) => setQualification(e.target.value)}
                      placeholder="Qualification (M.Sc/PhD)"
                      className="w-full px-3.5 py-2.5 rounded-xl border border-[#e3ebe1] bg-white text-sm"
                    />
                    <input
                      type="number"
                      min={0}
                      max={60}
                      value={experienceYears}
                      onChange={(e) => setExperienceYears(e.target.value)}
                      placeholder="Years exp."
                      className="w-full px-3.5 py-2.5 rounded-xl border border-[#e3ebe1] bg-white text-sm"
                    />
                  </div>
                  <input
                    value={licenseNumber}
                    onChange={(e) => setLicenseNumber(e.target.value)}
                    placeholder="Agri Extension / License ID"
                    className="w-full px-3.5 py-2.5 rounded-xl border border-[#e3ebe1] bg-white text-sm"
                  />
                </div>
              )}
            </>
          )}

          {mode === 'login' && (
            <div>
              <label className="block text-xs font-semibold text-[#617366] mb-1">
                Email or Phone Number
              </label>
              <input
                required
                value={identifier}
                onChange={(e) => setIdentifier(e.target.value)}
                placeholder="farmer@example.com or 9876543210"
                className="w-full px-3.5 py-3 rounded-xl border border-[#e3ebe1] bg-[#fcfdfb] text-sm focus:outline-none focus:border-[#1b6b3a]"
              />
            </div>
          )}

          <div>
            <label className="block text-xs font-semibold text-[#617366] mb-1">Password</label>
            <input
              required
              minLength={8}
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder="Minimum 8 characters"
              className="w-full px-3.5 py-3 rounded-xl border border-[#e3ebe1] bg-[#fcfdfb] text-sm focus:outline-none focus:border-[#1b6b3a]"
            />
          </div>

          {error && (
            <div className="p-3 rounded-xl bg-red-50 border border-red-200 text-xs text-red-700 font-medium">
              {error}
            </div>
          )}

          <button
            type="submit"
            disabled={busy}
            className="w-full py-3.5 rounded-2xl bg-[#1b6b3a] hover:bg-[#144d2a] text-white font-bold text-sm shadow-sm disabled:opacity-60 transition"
          >
            {busy ? 'Please wait...' : mode === 'login' ? t('signIn') : t('createAccount')}
          </button>
        </form>
      </div>

      <p className="text-center text-[11px] text-[#617366] mt-6">
        AgriSense Software Platform • No IoT Hardware Required
      </p>
    </div>
  );
}
