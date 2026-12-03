export type UserRole = 'farmer' | 'expert' | 'admin';
export type Language = 'en' | 'te';

export interface FarmerProfile {
  village?: string | null;
  district?: string | null;
  state: string;
  preferred_crops: string[];
  latitude?: number | null;
  longitude?: number | null;
}

export interface ExpertProfile {
  specialization: string;
  qualification?: string | null;
  experience_years: number;
  languages: string[];
  bio?: string | null;
  verified: boolean;
  rating: number;
  consultation_count: number;
}

export interface User {
  id: string;
  full_name: string;
  email: string;
  phone?: string | null;
  role: UserRole;
  preferred_language: Language;
  is_active: boolean;
  created_at: string;
  farmer_profile?: FarmerProfile | null;
  expert_profile?: ExpertProfile | null;
}

export interface TokenResponse {
  access_token: string;
  refresh_token: string;
  token_type: string;
  user: User;
}

export interface CropCatalogItem {
  key: string;
  name_en: string;
  name_te: string;
  seasons: string[];
}

export interface Crop {
  id: string;
  farmer_id: string;
  crop_name: string;
  variety?: string | null;
  sowing_date?: string | null;
  land_area_acres: number;
  soil_type?: string | null;
  location?: string | null;
  notes?: string | null;
  status: string;
  created_at: string;
  updated_at: string;
  diagnosis_count: number;
}

export interface CropDiagnosis {
  id: string;
  farmer_id: string;
  crop_id?: string | null;
  image_id: string;
  image_url: string;
  crop_type: string;
  predicted_disease: string;
  confidence: number;
  is_uncertain: boolean;
  severity: string;
  symptoms: string[];
  possible_causes: string[];
  preventive_measures: string[];
  treatment_guidance: string[];
  model_name: string;
  raw_predictions: { label: string; confidence: number }[];
  notes?: string | null;
  created_at: string;
}

export interface AIConversation {
  id: string;
  user_id: string;
  title: string;
  language: Language;
  crop_diagnosis_id?: string | null;
  created_at: string;
  updated_at: string;
}

export interface AIMessage {
  id: string;
  conversation_id: string;
  sender: 'user' | 'assistant';
  content: string;
  language: Language;
  voice_used: boolean;
  metadata_json: Record<string, unknown>;
  created_at: string;
}

export interface WeatherForecastDay {
  date: string;
  temp_max_c: number;
  temp_min_c: number;
  rainfall_mm: number;
  rain_probability_pct: number;
  condition_code: number;
  condition_text: string;
}

export interface WeatherData {
  id: string;
  location_name: string;
  latitude: number;
  longitude: number;
  temperature_c: number;
  humidity_pct: number;
  rainfall_mm: number;
  wind_speed_kmh: number;
  condition_code: number;
  condition_text: string;
  forecast: WeatherForecastDay[];
  source: string;
  recorded_at: string;
}

export interface ExpertDirectoryItem {
  user_id: string;
  full_name: string;
  email: string;
  specialization: string;
  qualification?: string | null;
  experience_years: number;
  languages: string[];
  bio?: string | null;
  verified: boolean;
  rating: number;
  consultation_count: number;
}

export interface Consultation {
  id: string;
  farmer_id: string;
  farmer_name: string;
  expert_id?: string | null;
  expert_name?: string | null;
  diagnosis_id?: string | null;
  crop_type: string;
  topic: string;
  description: string;
  status: 'pending' | 'accepted' | 'in_progress' | 'completed' | 'cancelled';
  call_type: 'chat' | 'voice' | 'video';
  call_room_id?: string | null;
  scheduled_at?: string | null;
  created_at: string;
  updated_at: string;
}

export interface ConsultationMessage {
  id: string;
  consultation_id: string;
  sender_id: string;
  sender_name: string;
  sender_role: string;
  message_type: 'text' | 'image' | 'call_event';
  content: string;
  attachment_url?: string | null;
  created_at: string;
}

export interface NotificationItem {
  id: string;
  title: string;
  body: string;
  category: string;
  is_read: boolean;
  link?: string | null;
  created_at: string;
}

export interface FarmingTip {
  id: string;
  title_en: string;
  title_te: string;
  content_en: string;
  content_te: string;
  crop_type?: string | null;
  season: string;
  category: string;
  is_published: boolean;
  created_at: string;
  updated_at: string;
}

export interface AdminStats {
  farmers_count: number;
  experts_count: number;
  verified_experts_count: number;
  pending_verifications_count: number;
  crops_count: number;
  diagnoses_count: number;
  uncertain_diagnoses_count: number;
  consultations_count: number;
  pending_consultations_count: number;
  diagnoses_by_crop: { crop: string; count: number }[];
  top_diseases: { disease: string; count: number }[];
}

export interface ExpertVerificationItem {
  id: string;
  expert_id: string;
  expert_name: string;
  expert_email: string;
  specialization: string;
  qualification?: string | null;
  experience_years: number;
  license_number?: string | null;
  notes?: string | null;
  status: 'pending' | 'approved' | 'rejected';
  reviewed_at?: string | null;
  created_at: string;
}
