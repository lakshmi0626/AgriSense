import type {
  AdminStats,
  AIConversation,
  AIMessage,
  Consultation,
  ConsultationMessage,
  Crop,
  CropCatalogItem,
  CropDiagnosis,
  ExpertDirectoryItem,
  ExpertVerificationItem,
  FarmingTip,
  Language,
  NotificationItem,
  TokenResponse,
  User,
  WeatherData,
} from './types';

export const API_BASE = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8080/api/v1';

const ACCESS_KEY = 'agrisense_access_token';
const REFRESH_KEY = 'agrisense_refresh_token';

export function getAccessToken(): string | null {
  return localStorage.getItem(ACCESS_KEY);
}

export function setTokens(access: string, refresh: string) {
  localStorage.setItem(ACCESS_KEY, access);
  localStorage.setItem(REFRESH_KEY, refresh);
}

export function clearTokens() {
  localStorage.removeItem(ACCESS_KEY);
  localStorage.removeItem(REFRESH_KEY);
}

export function buildWsUrl(consultationId: string): string {
  const token = getAccessToken() || '';
  const base = API_BASE.replace(/^http/, 'ws');
  return `${base}/ws/consultations/${consultationId}?token=${encodeURIComponent(token)}`;
}

async function tryRefresh(): Promise<string | null> {
  const refresh = localStorage.getItem(REFRESH_KEY);
  if (!refresh) return null;
  try {
    const res = await fetch(`${API_BASE}/auth/refresh`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ refresh_token: refresh }),
    });
    if (!res.ok) {
      clearTokens();
      return null;
    }
    const data: TokenResponse = await res.json();
    setTokens(data.access_token, data.refresh_token);
    return data.access_token;
  } catch {
    return null;
  }
}

export async function apiFetch<T>(path: string, init: RequestInit = {}, retry = true): Promise<T> {
  const token = getAccessToken();
  const isForm = init.body instanceof FormData;
  const headers: Record<string, string> = {
    ...(isForm ? {} : { 'Content-Type': 'application/json' }),
    ...((init.headers as Record<string, string>) || {}),
  };
  if (token) {
    headers.Authorization = `Bearer ${token}`;
  }

  const res = await fetch(`${API_BASE}${path}`, { ...init, headers });
  if (res.status === 401 && retry && localStorage.getItem(REFRESH_KEY)) {
    const refreshed = await tryRefresh();
    if (refreshed) {
      return apiFetch<T>(path, init, false);
    }
  }
  if (!res.ok) {
    let detail = `Request failed (${res.status})`;
    try {
      const err = await res.json();
      if (typeof err.detail === 'string') detail = err.detail;
      else if (Array.isArray(err.detail) && err.detail[0]?.msg) detail = err.detail[0].msg;
    } catch {
      const text = await res.text();
      if (text) detail = text;
    }
    throw new Error(detail);
  }
  if (res.status === 204) return undefined as T;
  return res.json();
}

export const authApi = {
  register: (payload: Record<string, unknown>) =>
    apiFetch<TokenResponse>('/auth/register', { method: 'POST', body: JSON.stringify(payload) }),
  login: (identifier: string, password: string) =>
    apiFetch<TokenResponse>('/auth/login', {
      method: 'POST',
      body: JSON.stringify({ identifier, password }),
    }),
  me: () => apiFetch<User>('/auth/me'),
  updateMe: (payload: Record<string, unknown>) =>
    apiFetch<User>('/auth/me', { method: 'PUT', body: JSON.stringify(payload) }),
};

export const cropsApi = {
  catalog: () => apiFetch<CropCatalogItem[]>('/crops/catalog'),
  list: () => apiFetch<Crop[]>('/crops'),
  create: (payload: Record<string, unknown>) =>
    apiFetch<Crop>('/crops', { method: 'POST', body: JSON.stringify(payload) }),
  detail: (cropId: string) =>
    apiFetch<{ crop: Crop; guidance: { en: string; te: string }; diagnoses: CropDiagnosis[] }>(
      `/crops/${cropId}`
    ),
  update: (cropId: string, payload: Record<string, unknown>) =>
    apiFetch<Crop>(`/crops/${cropId}`, { method: 'PUT', body: JSON.stringify(payload) }),
  remove: (cropId: string) => apiFetch<void>(`/crops/${cropId}`, { method: 'DELETE' }),
};

export const diagnosesApi = {
  analyze: (formData: FormData) =>
    apiFetch<CropDiagnosis>('/diagnoses/analyze', { method: 'POST', body: formData }),
  list: (cropId?: string) =>
    apiFetch<CropDiagnosis[]>(cropId ? `/diagnoses?crop_id=${cropId}` : '/diagnoses'),
  get: (id: string) => apiFetch<CropDiagnosis>(`/diagnoses/${id}`),
  imageUrl: (apiRelativeUrl: string) => {
    const clean = apiRelativeUrl.replace(/^\/api\/v1/, '');
    return `${API_BASE}${clean}`;
  },
};

export const agriBotApi = {
  suggestions: (language: Language) =>
    apiFetch<{ language: Language; questions: string[] }>(`/agribot/suggestions?language=${language}`),
  conversations: () => apiFetch<AIConversation[]>('/agribot/conversations'),
  messages: (convId: string) => apiFetch<AIMessage[]>(`/agribot/conversations/${convId}/messages`),
  chat: (payload: {
    message: string;
    language: Language;
    conversation_id?: string | null;
    crop_diagnosis_id?: string | null;
    voice_used?: boolean;
  }) =>
    apiFetch<{
      conversation_id: string;
      user_message: AIMessage;
      assistant_message: AIMessage;
      source: string;
      mode: string;
    }>('/agribot/chat', { method: 'POST', body: JSON.stringify(payload) }),
};

export const weatherApi = {
  get: (params?: { location?: string; lat?: number; lon?: number }) => {
    const qs = new URLSearchParams();
    if (params?.location) qs.set('location', params.location);
    if (params?.lat !== undefined) qs.set('lat', String(params.lat));
    if (params?.lon !== undefined) qs.set('lon', String(params.lon));
    const query = qs.toString();
    return apiFetch<WeatherData>(query ? `/weather?${query}` : '/weather');
  },
};

export const expertsApi = {
  list: (params?: { q?: string; specialization?: string; language?: string }) => {
    const qs = new URLSearchParams();
    if (params?.q) qs.set('q', params.q);
    if (params?.specialization) qs.set('specialization', params.specialization);
    if (params?.language) qs.set('language', params.language);
    const query = qs.toString();
    return apiFetch<ExpertDirectoryItem[]>(query ? `/experts?${query}` : '/experts');
  },
  consultations: () => apiFetch<Consultation[]>('/consultations'),
  createConsultation: (payload: Record<string, unknown>) =>
    apiFetch<Consultation>('/consultations', { method: 'POST', body: JSON.stringify(payload) }),
  updateStatus: (id: string, status: string, callType?: string) =>
    apiFetch<Consultation>(`/consultations/${id}/status`, {
      method: 'PATCH',
      body: JSON.stringify({ status, call_type: callType }),
    }),
  messages: (id: string) => apiFetch<ConsultationMessage[]>(`/consultations/${id}/messages`),
  sendMessage: (id: string, content: string, messageType: 'text' | 'call_event' = 'text') =>
    apiFetch<ConsultationMessage>(`/consultations/${id}/messages`, {
      method: 'POST',
      body: JSON.stringify({ content, message_type: messageType }),
    }),
};

export const notificationsApi = {
  list: () => apiFetch<NotificationItem[]>('/notifications'),
  markRead: (id: string) => apiFetch<NotificationItem>(`/notifications/${id}/read`, { method: 'PATCH' }),
  markAllRead: () => apiFetch<{ marked_read: number }>('/notifications/read-all', { method: 'POST' }),
  tips: (season?: string) =>
    apiFetch<FarmingTip[]>(season ? `/farming-tips?season=${encodeURIComponent(season)}` : '/farming-tips'),
};

export const adminApi = {
  stats: () => apiFetch<AdminStats>('/admin/stats'),
  users: (role?: string) => apiFetch<User[]>(role ? `/admin/users?role=${role}` : '/admin/users'),
  setUserActive: (userId: string, is_active: boolean) =>
    apiFetch<User>(`/admin/users/${userId}`, {
      method: 'PATCH',
      body: JSON.stringify({ is_active }),
    }),
  verifications: () => apiFetch<ExpertVerificationItem[]>('/admin/expert-verifications'),
  decideVerification: (id: string, decision: 'approved' | 'rejected', notes?: string) =>
    apiFetch<{ id: string; status: string; verified: boolean }>(
      `/admin/expert-verifications/${id}/decision`,
      { method: 'POST', body: JSON.stringify({ decision, notes }) }
    ),
  consultations: () => apiFetch<Consultation[]>('/admin/consultations'),
  tips: () => apiFetch<FarmingTip[]>('/admin/farming-tips'),
  createTip: (payload: Record<string, unknown>) =>
    apiFetch<FarmingTip>('/admin/farming-tips', { method: 'POST', body: JSON.stringify(payload) }),
  deleteTip: (id: string) => apiFetch<void>(`/admin/farming-tips/${id}`, { method: 'DELETE' }),
};
