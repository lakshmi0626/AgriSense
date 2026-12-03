import { FormEvent, useEffect, useState } from 'react';
import { Download, Globe2, LogOut, Save, ShieldCheck, User as UserIcon } from 'lucide-react';
import { useTranslation } from 'react-i18next';
import { authApi } from '../api';
import { useAuth } from '../context/AuthContext';

interface BeforeInstallPromptEvent extends Event {
  prompt: () => Promise<void>;
}

export default function ProfilePage() {
  const { t } = useTranslation();
  const { user, language, setLanguage, refreshUser, logout } = useAuth();
  const [fullName, setFullName] = useState(user?.full_name || '');
  const [phone, setPhone] = useState(user?.phone || '');
  const [village, setVillage] = useState(user?.farmer_profile?.village || '');
  const [district, setDistrict] = useState(user?.farmer_profile?.district || '');
  const [specialization, setSpecialization] = useState(user?.expert_profile?.specialization || '');
  const [bio, setBio] = useState(user?.expert_profile?.bio || '');
  const [savedMsg, setSavedMsg] = useState('');
  const [installPrompt, setInstallPrompt] = useState<BeforeInstallPromptEvent | null>(null);

  useEffect(() => {
    const handler = (e: Event) => {
      e.preventDefault();
      setInstallPrompt(e as BeforeInstallPromptEvent);
    };
    window.addEventListener('beforeinstallprompt', handler);
    return () => window.removeEventListener('beforeinstallprompt', handler);
  }, []);

  async function saveProfile(e: FormEvent) {
    e.preventDefault();
    setSavedMsg('');
    await authApi.updateMe({
      full_name: fullName,
      phone: phone.trim() || undefined,
      preferred_language: language,
      village: user?.role === 'farmer' ? village : undefined,
      district: user?.role === 'farmer' ? district : undefined,
      specialization: user?.role === 'expert' ? specialization : undefined,
      bio: user?.role === 'expert' ? bio : undefined,
    });
    await refreshUser();
    setSavedMsg('Profile saved.');
  }

  return (
    <div className="space-y-4">
      <div className="green-gradient text-white rounded-3xl p-5 flex items-center gap-3.5">
        <div className="w-12 h-12 rounded-2xl bg-white/20 flex items-center justify-center font-bold text-lg">
          <UserIcon size={24} />
        </div>
        <div>
          <h2 className="font-bold text-lg">{user?.full_name}</h2>
          <p className="text-xs text-[#d6ecd9] capitalize">
            {user?.role} • {user?.email}
          </p>
          {user?.role === 'expert' && (
            <span className="inline-flex items-center gap-1 mt-1 px-2 py-0.5 rounded-full bg-white/20 text-[10px] font-bold">
              <ShieldCheck size={12} />
              {user.expert_profile?.verified ? t('verified') : t('pendingVerification')}
            </span>
          )}
        </div>
      </div>

      {installPrompt && (
        <button
          type="button"
          onClick={() => installPrompt.prompt()}
          className="w-full py-3.5 rounded-2xl cream-card text-[#1b6b3a] text-xs font-bold flex items-center justify-center gap-2"
        >
          <Download size={16} />
          {t('installApp')} (PWA)
        </button>
      )}

      <div className="rounded-3xl border border-[#e3ebe1] bg-white p-4 flex items-center justify-between">
        <span className="flex items-center gap-2 text-xs font-bold text-[#1e3124]">
          <Globe2 size={17} className="text-[#1b6b3a]" />
          App Language
        </span>
        <div className="flex gap-1.5">
          <button
            type="button"
            onClick={() => setLanguage('en')}
            className={`px-3 py-1.5 rounded-xl text-xs font-bold ${
              language === 'en' ? 'bg-[#1b6b3a] text-white' : 'bg-[#f8f6ee] text-[#617366]'
            }`}
          >
            English
          </button>
          <button
            type="button"
            onClick={() => setLanguage('te')}
            className={`px-3 py-1.5 rounded-xl text-xs font-bold ${
              language === 'te' ? 'bg-[#1b6b3a] text-white' : 'bg-[#f8f6ee] text-[#617366]'
            }`}
          >
            తెలుగు
          </button>
        </div>
      </div>

      <form onSubmit={saveProfile} className="rounded-3xl border border-[#e3ebe1] bg-white p-4 space-y-3">
        <h3 className="font-bold text-sm text-[#1e3124]">Account Details</h3>
        <div>
          <label className="block text-[11px] font-bold text-[#617366] mb-1">Full Name</label>
          <input
            required
            value={fullName}
            onChange={(e) => setFullName(e.target.value)}
            className="w-full px-3.5 py-2.5 rounded-xl border border-[#e3ebe1] text-xs"
          />
        </div>
        <div>
          <label className="block text-[11px] font-bold text-[#617366] mb-1">Phone</label>
          <input
            value={phone}
            onChange={(e) => setPhone(e.target.value)}
            className="w-full px-3.5 py-2.5 rounded-xl border border-[#e3ebe1] text-xs"
          />
        </div>

        {user?.role === 'farmer' && (
          <div className="grid grid-cols-2 gap-2">
            <div>
              <label className="block text-[11px] font-bold text-[#617366] mb-1">Village</label>
              <input
                value={village}
                onChange={(e) => setVillage(e.target.value)}
                className="w-full px-3.5 py-2.5 rounded-xl border border-[#e3ebe1] text-xs"
              />
            </div>
            <div>
              <label className="block text-[11px] font-bold text-[#617366] mb-1">District</label>
              <input
                value={district}
                onChange={(e) => setDistrict(e.target.value)}
                className="w-full px-3.5 py-2.5 rounded-xl border border-[#e3ebe1] text-xs"
              />
            </div>
          </div>
        )}

        {user?.role === 'expert' && (
          <>
            <div>
              <label className="block text-[11px] font-bold text-[#617366] mb-1">Specialization</label>
              <input
                value={specialization}
                onChange={(e) => setSpecialization(e.target.value)}
                className="w-full px-3.5 py-2.5 rounded-xl border border-[#e3ebe1] text-xs"
              />
            </div>
            <div>
              <label className="block text-[11px] font-bold text-[#617366] mb-1">Bio</label>
              <textarea
                rows={3}
                value={bio}
                onChange={(e) => setBio(e.target.value)}
                className="w-full px-3.5 py-2.5 rounded-xl border border-[#e3ebe1] text-xs"
              />
            </div>
          </>
        )}

        {savedMsg && <p className="text-xs font-semibold text-[#1b6b3a]">{savedMsg}</p>}
        <button
          type="submit"
          className="w-full py-3 rounded-2xl bg-[#1b6b3a] text-white text-xs font-bold flex items-center justify-center gap-2"
        >
          <Save size={15} /> {t('save')}
        </button>
      </form>

      <button
        type="button"
        onClick={logout}
        className="w-full py-3.5 rounded-2xl border border-red-200 bg-white text-red-700 text-xs font-bold flex items-center justify-center gap-2"
      >
        <LogOut size={16} />
        {t('logout')}
      </button>
    </div>
  );
}
