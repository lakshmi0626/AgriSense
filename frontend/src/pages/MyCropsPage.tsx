import { FormEvent, useEffect, useState } from 'react';
import { Calendar, Edit3, Info, MapPin, Plus, Sprout, Trash2, X } from 'lucide-react';
import { useTranslation } from 'react-i18next';
import { cropsApi } from '../api';
import { useAuth } from '../context/AuthContext';
import type { Crop, CropDiagnosis } from '../types';

const CROP_OPTIONS = ['Rice', 'Tomato', 'Cotton', 'Chilli', 'Maize', 'Groundnut', 'Mango', 'Banana'];
const SOIL_OPTIONS = ['Alluvial', 'Black Cotton', 'Red Loam', 'Sandy Loam', 'Clay Loam'];

export default function MyCropsPage() {
  const { t } = useTranslation();
  const { language } = useAuth();
  const [crops, setCrops] = useState<Crop[]>([]);
  const [showForm, setShowForm] = useState(false);
  const [editing, setEditing] = useState<Crop | null>(null);
  const [detail, setDetail] = useState<{
    crop: Crop;
    guidance: { en: string; te: string };
    diagnoses: CropDiagnosis[];
  } | null>(null);

  const [cropName, setCropName] = useState('Rice');
  const [variety, setVariety] = useState('');
  const [sowingDate, setSowingDate] = useState('');
  const [area, setArea] = useState('2.0');
  const [soilType, setSoilType] = useState('Alluvial');
  const [location, setLocation] = useState('');
  const [error, setError] = useState('');

  const load = () => {
    cropsApi.list().then(setCrops).catch(() => setCrops([]));
  };

  useEffect(() => {
    load();
  }, []);

  function openNew() {
    setEditing(null);
    setCropName('Rice');
    setVariety('');
    setSowingDate('');
    setArea('2.0');
    setSoilType('Alluvial');
    setLocation('');
    setError('');
    setShowForm(true);
  }

  function openEdit(c: Crop) {
    setEditing(c);
    setCropName(c.crop_name);
    setVariety(c.variety || '');
    setSowingDate(c.sowing_date || '');
    setArea(String(c.land_area_acres));
    setSoilType(c.soil_type || 'Alluvial');
    setLocation(c.location || '');
    setError('');
    setShowForm(true);
  }

  async function saveCrop(e: FormEvent) {
    e.preventDefault();
    setError('');
    const payload = {
      crop_name: cropName,
      variety: variety.trim() || null,
      sowing_date: sowingDate || null,
      land_area_acres: Number(area),
      soil_type: soilType,
      location: location.trim() || null,
    };
    try {
      if (editing) {
        const updated = await cropsApi.update(editing.id, payload);
        setCrops((prev) => prev.map((c) => (c.id === editing.id ? updated : c)));
      } else {
        const created = await cropsApi.create(payload);
        setCrops((prev) => [created, ...prev]);
      }
      setShowForm(false);
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : 'Could not save crop');
    }
  }

  async function removeCrop(id: string) {
    await cropsApi.remove(id);
    setCrops((prev) => prev.filter((c) => c.id !== id));
    if (detail?.crop.id === id) setDetail(null);
  }

  async function viewDetail(id: string) {
    const res = await cropsApi.detail(id);
    setDetail(res);
  }

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-lg font-bold text-[#1e3124]">{t('myCrops')}</h2>
          <p className="text-xs text-[#617366]">Varieties, sowing dates & past disease scans</p>
        </div>
        <button
          type="button"
          onClick={openNew}
          className="flex items-center gap-1.5 px-4 py-2.5 rounded-2xl bg-[#1b6b3a] text-white text-xs font-bold"
        >
          <Plus size={16} />
          {t('addCrop')}
        </button>
      </div>

      {crops.length === 0 ? (
        <div className="cream-card rounded-3xl p-6 text-center space-y-3">
          <Sprout size={32} className="mx-auto text-[#1b6b3a]" />
          <p className="text-sm font-bold text-[#1e3124]">No crops registered yet</p>
          <p className="text-xs text-[#617366]">
            Add your crops to track sowing dates, soil types, and leaf diagnosis history.
          </p>
        </div>
      ) : (
        <div className="space-y-3">
          {crops.map((c) => (
            <div key={c.id} className="rounded-3xl border border-[#e3ebe1] bg-white p-4 space-y-2.5">
              <div className="flex items-start justify-between gap-2">
                <div>
                  <h3 className="font-bold text-base text-[#1e3124]">
                    {c.crop_name} {c.variety ? `• ${c.variety}` : ''}
                  </h3>
                  <div className="flex flex-wrap gap-3 text-[11px] text-[#617366] mt-1">
                    <span>{c.land_area_acres} acres</span>
                    {c.soil_type && <span>{c.soil_type}</span>}
                    {c.sowing_date && (
                      <span className="inline-flex items-center gap-1">
                        <Calendar size={12} /> {c.sowing_date}
                      </span>
                    )}
                    {c.location && (
                      <span className="inline-flex items-center gap-1">
                        <MapPin size={12} /> {c.location}
                      </span>
                    )}
                  </div>
                </div>
                <span className="px-2.5 py-1 rounded-full bg-[#eaf4ec] text-[#1b6b3a] text-[11px] font-bold">
                  {c.diagnosis_count} scans
                </span>
              </div>

              <div className="flex gap-2 pt-1">
                <button
                  type="button"
                  onClick={() => viewDetail(c.id)}
                  className="flex-1 py-2 rounded-xl bg-[#f8f6ee] text-[#1b6b3a] text-xs font-bold flex items-center justify-center gap-1"
                >
                  <Info size={14} /> Guidance & Reports
                </button>
                <button
                  type="button"
                  onClick={() => openEdit(c)}
                  className="p-2 rounded-xl border border-[#e3ebe1] text-[#1e3124]"
                  aria-label="Edit crop"
                >
                  <Edit3 size={15} />
                </button>
                <button
                  type="button"
                  onClick={() => removeCrop(c.id)}
                  className="p-2 rounded-xl border border-red-200 text-red-700"
                  aria-label="Delete crop"
                >
                  <Trash2 size={15} />
                </button>
              </div>
            </div>
          ))}
        </div>
      )}

      {/* Guidance & Reports Drawer */}
      {detail && (
        <div className="rounded-3xl border border-[#1b6b3a]/40 bg-[#f8f6ee] p-4 space-y-3">
          <div className="flex items-center justify-between">
            <h3 className="font-bold text-sm text-[#1e3124]">
              {detail.crop.crop_name} — Crop Guidance
            </h3>
            <button type="button" onClick={() => setDetail(null)}>
              <X size={16} />
            </button>
          </div>
          <p className="text-xs text-[#1e3124] leading-relaxed">
            {language === 'te' ? detail.guidance.te : detail.guidance.en}
          </p>
          <div className="space-y-1.5">
            <p className="text-[11px] font-bold uppercase text-[#617366]">
              Previous Disease Reports ({detail.diagnoses.length})
            </p>
            {detail.diagnoses.length === 0 ? (
              <p className="text-xs text-[#617366]">No disease scans linked to this crop yet.</p>
            ) : (
              detail.diagnoses.map((d) => (
                <div key={d.id} className="rounded-xl bg-white p-2.5 border border-[#e3ebe1] text-xs">
                  <span className="font-bold">{d.predicted_disease}</span> •{' '}
                  {(d.confidence * 100).toFixed(0)}% ({new Date(d.created_at).toLocaleDateString()})
                </div>
              ))
            )}
          </div>
        </div>
      )}

      {/* Add/Edit Crop Modal */}
      {showForm && (
        <div className="fixed inset-0 z-50 bg-black/45 flex items-end sm:items-center justify-center p-3">
          <form onSubmit={saveCrop} className="w-full max-w-md bg-white rounded-3xl p-5 space-y-3">
            <div className="flex items-center justify-between">
              <h3 className="font-bold text-base text-[#1e3124]">
                {editing ? 'Edit Crop' : t('addCrop')}
              </h3>
              <button type="button" onClick={() => setShowForm(false)}>
                <X size={18} />
              </button>
            </div>
            <div className="grid grid-cols-2 gap-2.5">
              <div>
                <label className="block text-[11px] font-bold text-[#617366] mb-1">Crop</label>
                <select
                  value={cropName}
                  onChange={(e) => setCropName(e.target.value)}
                  className="w-full px-3 py-2.5 rounded-xl border border-[#e3ebe1] text-xs"
                >
                  {CROP_OPTIONS.map((c) => (
                    <option key={c}>{c}</option>
                  ))}
                </select>
              </div>
              <div>
                <label className="block text-[11px] font-bold text-[#617366] mb-1">Variety</label>
                <input
                  value={variety}
                  onChange={(e) => setVariety(e.target.value)}
                  placeholder="e.g. BPT 5204"
                  className="w-full px-3 py-2.5 rounded-xl border border-[#e3ebe1] text-xs"
                />
              </div>
              <div>
                <label className="block text-[11px] font-bold text-[#617366] mb-1">Sowing Date</label>
                <input
                  type="date"
                  value={sowingDate}
                  onChange={(e) => setSowingDate(e.target.value)}
                  className="w-full px-3 py-2.5 rounded-xl border border-[#e3ebe1] text-xs"
                />
              </div>
              <div>
                <label className="block text-[11px] font-bold text-[#617366] mb-1">Area (acres)</label>
                <input
                  required
                  type="number"
                  min="0.1"
                  step="0.1"
                  value={area}
                  onChange={(e) => setArea(e.target.value)}
                  className="w-full px-3 py-2.5 rounded-xl border border-[#e3ebe1] text-xs"
                />
              </div>
              <div>
                <label className="block text-[11px] font-bold text-[#617366] mb-1">Soil Type</label>
                <select
                  value={soilType}
                  onChange={(e) => setSoilType(e.target.value)}
                  className="w-full px-3 py-2.5 rounded-xl border border-[#e3ebe1] text-xs"
                >
                  {SOIL_OPTIONS.map((s) => (
                    <option key={s}>{s}</option>
                  ))}
                </select>
              </div>
              <div>
                <label className="block text-[11px] font-bold text-[#617366] mb-1">Location</label>
                <input
                  value={location}
                  onChange={(e) => setLocation(e.target.value)}
                  placeholder="Village / Mandal"
                  className="w-full px-3 py-2.5 rounded-xl border border-[#e3ebe1] text-xs"
                />
              </div>
            </div>
            {error && <p className="text-xs text-red-700">{error}</p>}
            <button
              type="submit"
              className="w-full py-3.5 rounded-2xl bg-[#1b6b3a] text-white text-xs font-bold"
            >
              {t('save')}
            </button>
          </form>
        </div>
      )}
    </div>
  );
}
