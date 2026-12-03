import React, { createContext, useCallback, useContext, useEffect, useState } from 'react';
import i18n from '../i18n';
import { authApi, clearTokens, getAccessToken, setTokens } from '../api';
import type { Language, TokenResponse, User } from '../types';

interface AuthContextValue {
  user: User | null;
  loading: boolean;
  language: Language;
  setLanguage: (lang: Language) => void;
  login: (identifier: string, password: string) => Promise<User>;
  register: (payload: Record<string, unknown>) => Promise<User>;
  refreshUser: () => Promise<void>;
  logout: () => void;
}

const AuthContext = createContext<AuthContextValue | null>(null);

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState<boolean>(true);
  const [language, setLanguageState] = useState<Language>(
    (localStorage.getItem('agrisense-language') as Language) || 'en'
  );

  const applyLanguage = useCallback((lang: Language) => {
    i18n.changeLanguage(lang);
    localStorage.setItem('agrisense-language', lang);
    setLanguageState(lang);
  }, []);

  const refreshUser = useCallback(async () => {
    if (!getAccessToken()) {
      setUser(null);
      setLoading(false);
      return;
    }
    try {
      const me = await authApi.me();
      setUser(me);
      if (me.preferred_language === 'en' || me.preferred_language === 'te') {
        applyLanguage(me.preferred_language);
      }
    } catch {
      clearTokens();
      setUser(null);
    } finally {
      setLoading(false);
    }
  }, [applyLanguage]);

  useEffect(() => {
    refreshUser();
  }, [refreshUser]);

  const handleAuthSuccess = (res: TokenResponse): User => {
    setTokens(res.access_token, res.refresh_token);
    setUser(res.user);
    applyLanguage(res.user.preferred_language);
    return res.user;
  };

  const login = async (identifier: string, password: string) => {
    const res = await authApi.login(identifier, password);
    return handleAuthSuccess(res);
  };

  const register = async (payload: Record<string, unknown>) => {
    const res = await authApi.register(payload);
    return handleAuthSuccess(res);
  };

  const setLanguage = async (lang: Language) => {
    applyLanguage(lang);
    if (user) {
      try {
        const updated = await authApi.updateMe({ preferred_language: lang });
        setUser(updated);
      } catch {
        // Keep local language change even if offline
      }
    }
  };

  const logout = () => {
    clearTokens();
    setUser(null);
  };

  return (
    <AuthContext.Provider
      value={{ user, loading, language, setLanguage, login, register, refreshUser, logout }}
    >
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth(): AuthContextValue {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error('useAuth must be used inside AuthProvider');
  return ctx;
}
