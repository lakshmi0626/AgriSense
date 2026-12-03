import { ChangeEvent, useEffect, useRef, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  AlertTriangle,
  Camera,
  CheckCircle2,
  Image as ImageIcon,
  MessageCircle,
  RefreshCw,
  ShieldAlert,
  Sparkles,
  Trash2,
  Users,
  Video,
  X,
} from 'lucide-react';
import { useTranslation } from 'react-i18next';
import { cropsApi, diagnosesApi } from '../api';
import { useAuth } from '../context/AuthContext';
import type { Crop, CropCatalogItem, CropDiagnosis } from '../types';

const FALLBACK_CROPS: CropCatalogItem[] = [
  { key: 'Rice', name_en: 'Rice (Paddy)', name_te: 'వరి', seasons: ['Kharif', 'Rabi'] },
  { key: 'Tomato', name_en: 'Tomato', name_te: 'టమాటా', seasons: ['Kharif', 'Rabi', 'Summer'] },
  { key: 'Cotton', name_en: 'Cotton', name_te: 'పత్తి', seasons: ['Kharif'] },
  { key: 'Chilli', name_en: 'Chilli', name_te: 'మిరప', seasons: ['Kharif', 'Rabi'] },
  { key: 'Maize', name_en: 'Maize', name_te: 'మొక్కజొన్న', seasons: ['Kharif', 'Rabi'] },
  { key: 'Groundnut', name_en: 'Groundnut', name_te: 'వేరుశెనగ', seasons: ['Kharif', 'Rabi'] },
  { key: 'Mango', name_en: 'Mango', name_te: 'మామిడి', seasons: ['Perennial'] },
  { key: 'Banana', name_en: 'Banana', name_te: 'అరటి', seasons: ['Perennial'] },
];

export default function CropDoctorPage() {
  const { t } = useTranslation();
  const { language } = useAuth();
  const navigate = useNavigate();

  const [catalog, setCatalog] = useState<CropCatalogItem[]>(FALLBACK_CROPS);
  const [myCrops, setMyCrops] = useState<Crop[]>([]);
  const [cropType, setCropType] = useState('Tomato');
  const [selectedCropId, setSelectedCropId] = useState('');
  const [file, setFile] = useState<File | null>(null);
  const [previewUrl, setPreviewUrl] = useState('');
  const [notes, setNotes] = useState('');
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const [result, setResult] = useState<CropDiagnosis | null>(null);
  const [history, setHistory] = useState<CropDiagnosis[]>([]);

  // Live camera modal state
  const [cameraOpen, setCameraOpen] = useState(false);
  const videoRef = useRef<HTMLVideoElement | null>(null);
  const streamRef = useRef<MediaStream | null>(null);
  const cameraInputRef = useRef<HTMLInputElement | null>(null);
  const galleryInputRef = useRef<HTMLInputElement | null>(null);

  useEffect(() => {
    cropsApi.catalog().then(setCatalog).catch(() => {});
    cropsApi.list().then(setMyCrops).catch(() => {});
    diagnosesApi.list().then(setHistory).catch(() => {});
  }, []);

  useEffect(() => {
    return () => {
      if (streamRef.current) {
        streamRef.current.getTracks().forEach((tr) => tr.stop());
      }
    };
  }, []);

  function pickFile(chosen: File | null) {
    if (!chosen) return;
    if (!chosen.type.startsWith('image/')) {
      setError('Please choose a valid JPG, PNG, or WEBP leaf image.');
      return;
    }
    if (chosen.size > 5 * 1024 * 1024) {
      setError('Image must be 5 MB or smaller.');
      return;
    }
    setError('');
    setFile(chosen);
    setPreviewUrl(URL.createObjectURL(chosen));
    setResult(null);
  }

  function clearPhoto() {
    setFile(null);
    setPreviewUrl('');
    setResult(null);
    setError('');
  }

  async function openLiveCamera() {
    if (!navigator.mediaDevices?.getUserMedia) {
      cameraInputRef.current?.click();
      return;
    }
    try {
      const stream = await navigator.mediaDevices.getUserMedia({
        video: { facingMode: 'environment' },
        audio: false,
      });
      streamRef.current = stream;
      setCameraOpen(true);
      setTimeout(() => {
        if (videoRef.current) {
          videoRef.current.srcObject = stream;
        }
      }, 60);
    } catch {
      cameraInputRef.current?.click();
    }
  }

  function closeLiveCamera() {
    if (streamRef.current) {
      streamRef.current.getTracks().forEach((tr) => tr.stop());
      streamRef.current = null;
    }
    setCameraOpen(false);
  }

  function captureSnapshot() {
    if (!videoRef.current) return;
    const video = videoRef.current;
    const canvas = document.createElement('canvas');
    canvas.width = video.videoWidth || 640;
    canvas.height = video.videoHeight || 480;
    const ctx = canvas.getContext('2d');
    if (!ctx) return;
    ctx.drawImage(video, 0, 0, canvas.width, canvas.height);
    canvas.toBlob(
      (blob) => {
        if (blob) {
          const captured = new File([blob], `leaf-${Date.now()}.jpg`, { type: 'image/jpeg' });
          pickFile(captured);
        }
        closeLiveCamera();
      },
      'image/jpeg',
      0.92
    );
  }

  async function analyzeCrop() {
    if (!file) return;
    setBusy(true);
    setError('');
    try {
      const fd = new FormData();
      fd.append('file', file);
      fd.append('crop_type', cropType);
      fd.append('language', language);
      if (selectedCropId) fd.append('crop_id', selectedCropId);
      if (notes.trim()) fd.append('notes', notes.trim());

      const diag = await diagnosesApi.analyze(fd);
      setResult(diag);
      setHistory((prev) => [diag, ...prev]);
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : 'Failed to analyze image');
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="space-y-5">
      <div className="cream-card rounded-3xl p-4">
        <span className="text-[11px] font-bold uppercase tracking-wider text-[#1b6b3a]">
          AI Plant Pathology
        </span>
        <h2 className="text-xl font-bold text-[#1e3124] mt-0.5">{t('cropDoctor')}</h2>
        <p className="text-xs text-[#617366] mt-1">
          {language === 'te'
            ? 'మంచి పగటి వెలుతురులో వ్యాధి సోకిన ఆకు ఫోటో తీసి విశ్లేషించండి.'
            : 'Capture or upload a clear photo of an affected leaf in natural daylight.'}
        </p>
      </div>

      {/* Crop Selection */}
      <div className="rounded-3xl border border-[#e3ebe1] bg-white p-4 space-y-3">
        <div>
          <label className="block text-xs font-bold text-[#617366] mb-2">{t('selectCrop')}</label>
          <div className="grid grid-cols-4 gap-2">
            {catalog.map((c) => {
              const active = cropType === c.key;
              return (
                <button
                  key={c.key}
                  type="button"
                  onClick={() => setCropType(c.key)}
                  className={`py-2.5 px-2 rounded-2xl border text-xs font-semibold transition ${
                    active
                      ? 'bg-[#1b6b3a] text-white border-[#1b6b3a]'
                      : 'bg-[#fcfdfb] text-[#1e3124] border-[#e3ebe1]'
                  }`}
                >
                  {language === 'te' ? c.name_te : c.key}
                </button>
              );
            })}
          </div>
        </div>

        {myCrops.length > 0 && (
          <div>
            <label className="block text-xs font-semibold text-[#617366] mb-1">
              Link to My Crop (optional)
            </label>
            <select
              value={selectedCropId}
              onChange={(e) => {
                setSelectedCropId(e.target.value);
                const found = myCrops.find((mc) => mc.id === e.target.value);
                if (found) setCropType(found.crop_name);
              }}
              className="w-full px-3.5 py-2.5 rounded-xl border border-[#e3ebe1] bg-[#fcfdfb] text-sm"
            >
              <option value="">— Not linked —</option>
              {myCrops.map((c) => (
                <option key={c.id} value={c.id}>
                  {c.crop_name} {c.variety ? `(${c.variety})` : ''} — {c.land_area_acres} ac
                </option>
              ))}
            </select>
          </div>
        )}
      </div>

      {/* Camera / Gallery Upload */}
      <div className="rounded-3xl border border-[#e3ebe1] bg-white p-4 space-y-4">
        <input
          ref={cameraInputRef}
          type="file"
          accept="image/*"
          capture="environment"
          className="hidden"
          onChange={(e: ChangeEvent<HTMLInputElement>) => pickFile(e.target.files?.[0] || null)}
        />
        <input
          ref={galleryInputRef}
          type="file"
          accept="image/jpeg,image/png,image/webp"
          className="hidden"
          onChange={(e: ChangeEvent<HTMLInputElement>) => pickFile(e.target.files?.[0] || null)}
        />

        {!previewUrl ? (
          <div className="border-2 border-dashed border-[#c3d9c3] rounded-2xl bg-[#fafcf9] p-6 text-center space-y-4">
            <div className="w-14 h-14 rounded-2xl bg-[#eaf4ec] text-[#1b6b3a] flex items-center justify-center mx-auto">
              <Camera size={28} />
            </div>
            <div>
              <p className="font-bold text-sm text-[#1e3124]">Leaf Photo Required</p>
              <p className="text-xs text-[#617366] mt-0.5">JPG, PNG or WEBP • Max 5 MB</p>
            </div>
            <div className="grid grid-cols-2 gap-2.5">
              <button
                type="button"
                onClick={openLiveCamera}
                className="flex items-center justify-center gap-2 py-3.5 px-3 rounded-2xl bg-[#1b6b3a] text-white text-xs font-bold"
              >
                <Camera size={17} />
                {t('openCamera')}
              </button>
              <button
                type="button"
                onClick={() => galleryInputRef.current?.click()}
                className="flex items-center justify-center gap-2 py-3.5 px-3 rounded-2xl border border-[#1b6b3a] bg-white text-[#1b6b3a] text-xs font-bold"
              >
                <ImageIcon size={17} />
                {t('uploadGallery')}
              </button>
            </div>
          </div>
        ) : (
          <div className="space-y-3">
            <div className="relative rounded-2xl overflow-hidden border border-[#e3ebe1] bg-[#f8f6ee]">
              <img src={previewUrl} alt="Leaf preview" className="w-full max-h-72 object-contain mx-auto" />
            </div>
            <div className="flex items-center gap-2">
              <button
                type="button"
                onClick={() => galleryInputRef.current?.click()}
                className="flex-1 flex items-center justify-center gap-1.5 py-2.5 rounded-xl border border-[#e3ebe1] text-xs font-semibold text-[#1e3124]"
              >
                <RefreshCw size={14} />
                {t('replacePhoto')}
              </button>
              <button
                type="button"
                onClick={clearPhoto}
                className="flex items-center justify-center gap-1.5 px-4 py-2.5 rounded-xl border border-red-200 text-xs font-semibold text-red-700"
              >
                <Trash2 size={14} />
                {t('removePhoto')}
              </button>
            </div>
            <input
              value={notes}
              onChange={(e) => setNotes(e.target.value)}
              placeholder="Optional field notes (e.g. spots appeared 3 days ago)"
              className="w-full px-3.5 py-2.5 rounded-xl border border-[#e3ebe1] bg-[#fcfdfb] text-xs"
            />
            <button
              type="button"
              onClick={analyzeCrop}
              disabled={busy}
              className="w-full py-4 rounded-2xl bg-[#1b6b3a] hover:bg-[#144d2a] text-white font-bold text-sm flex items-center justify-center gap-2 disabled:opacity-60"
            >
              <Sparkles size={18} />
              {busy ? t('analyzing') : t('analyzeCrop')}
            </button>
          </div>
        )}

        {error && (
          <div className="p-3 rounded-xl bg-red-50 border border-red-200 text-xs text-red-700 font-medium">
            {error}
          </div>
        )}
      </div>

      {/* Analysis Result */}
      {result && (
        <section className="rounded-3xl border border-[#d6e5d4] bg-white p-5 space-y-4 shadow-xs">
          <div className="flex items-start justify-between gap-3">
            <div>
              <span className="inline-flex items-center gap-1 px-2.5 py-1 rounded-full text-[11px] font-bold bg-[#eaf4ec] text-[#1b6b3a]">
                {result.crop_type}
              </span>
              <h3 className="text-lg font-bold text-[#1e3124] mt-2">{result.predicted_disease}</h3>
            </div>
            <div className="text-right">
              <span className="text-[11px] font-semibold text-[#617366]">{t('confidence')}</span>
              <p className="text-lg font-bold text-[#1b6b3a]">{(result.confidence * 100).toFixed(1)}%</p>
            </div>
          </div>

          <div className="w-full h-2.5 rounded-full bg-[#eaf4ec] overflow-hidden">
            <div
              className={`h-full rounded-full ${result.is_uncertain ? 'bg-amber-500' : 'bg-[#1b6b3a]'}`}
              style={{ width: `${Math.min(100, Math.max(8, result.confidence * 100))}%` }}
            />
          </div>

          {result.is_uncertain ? (
            <div className="p-3.5 rounded-2xl bg-amber-50 border border-amber-200 flex items-start gap-2.5 text-xs text-amber-900">
              <AlertTriangle size={18} className="shrink-0 mt-0.5 text-amber-700" />
              <div>
                <p className="font-bold">Expert Verification Recommended</p>
                <p className="mt-0.5">{t('uncertainWarning')}</p>
              </div>
            </div>
          ) : (
            <div className="p-3 rounded-2xl bg-[#eaf4ec] flex items-center gap-2 text-xs font-semibold text-[#1b6b3a]">
              <CheckCircle2 size={16} />
              Model: {result.model_name} • Severity: {result.severity}
            </div>
          )}

          <div className="space-y-3">
            <InfoBlock title={t('symptoms')} items={result.symptoms} />
            <InfoBlock title={t('possibleCauses')} items={result.possible_causes} />
            <InfoBlock title={t('preventiveMeasures')} items={result.preventive_measures} />
            <InfoBlock
              title={t('treatmentGuidance')}
              items={result.treatment_guidance}
              highlight
            />
          </div>

          <div className="grid grid-cols-2 gap-2.5 pt-2">
            <button
              type="button"
              onClick={() => navigate(`/agribot?diagnosis=${result.id}`)}
              className="flex items-center justify-center gap-2 py-3 px-3 rounded-2xl bg-[#1b6b3a] text-white text-xs font-bold"
            >
              <MessageCircle size={16} />
              {t('askFollowUp')}
            </button>
            <button
              type="button"
              onClick={() =>
                navigate(`/experts?diagnosis=${result.id}&crop=${encodeURIComponent(result.crop_type)}`)
              }
              className="flex items-center justify-center gap-2 py-3 px-3 rounded-2xl border border-[#1b6b3a] bg-[#f8f6ee] text-[#1b6b3a] text-xs font-bold"
            >
              <Users size={16} />
              {t('consultExpert')}
            </button>
          </div>
        </section>
      )}

      {/* Past Diagnoses */}
      {history.length > 0 && (
        <section className="space-y-2.5">
          <h3 className="font-bold text-sm text-[#1e3124]">Recent Leaf Scans</h3>
          {history.slice(0, 5).map((item) => (
            <button
              key={item.id}
              type="button"
              onClick={() => setResult(item)}
              className="w-full text-left rounded-2xl border border-[#e3ebe1] bg-white p-3.5 flex items-center justify-between hover:border-[#1b6b3a]"
            >
              <div>
                <p className="text-xs font-bold text-[#1b6b3a]">{item.crop_type}</p>
                <p className="text-sm font-semibold text-[#1e3124]">{item.predicted_disease}</p>
                <p className="text-[11px] text-[#617366]">
                  {new Date(item.created_at).toLocaleDateString()} • {(item.confidence * 100).toFixed(0)}%
                </p>
              </div>
              {item.is_uncertain && <ShieldAlert size={18} className="text-amber-600" />}
            </button>
          ))}
        </section>
      )}

      {/* Live Camera Modal */}
      {cameraOpen && (
        <div className="fixed inset-0 z-50 bg-black/85 flex flex-col justify-between p-4">
          <div className="flex justify-between items-center text-white">
            <span className="flex items-center gap-2 font-bold text-sm">
              <Video size={18} /> Camera Capture
            </span>
            <button type="button" onClick={closeLiveCamera} className="p-2 rounded-full bg-white/15">
              <X size={20} />
            </button>
          </div>
          <video ref={videoRef} autoPlay playsInline className="w-full max-h-[65vh] rounded-2xl object-cover" />
          <button
            type="button"
            onClick={captureSnapshot}
            className="w-full py-4 rounded-2xl bg-[#1b6b3a] text-white font-bold text-base"
          >
            Capture Leaf Photo
          </button>
        </div>
      )}
    </div>
  );
}

function InfoBlock({
  title,
  items,
  highlight = false,
}: {
  title: string;
  items: string[];
  highlight?: boolean;
}) {
  if (!items.length) return null;
  return (
    <div className={`rounded-2xl p-3.5 ${highlight ? 'cream-card' : 'bg-[#fafcf9] border border-[#e3ebe1]'}`}>
      <h4 className="text-xs font-bold uppercase tracking-wide text-[#1b6b3a] mb-1.5">{title}</h4>
      <ul className="space-y-1 text-xs text-[#1e3124] list-disc pl-4 leading-relaxed">
        {items.map((item, idx) => (
          <li key={idx}>{item}</li>
        ))}
      </ul>
    </div>
  );
}
