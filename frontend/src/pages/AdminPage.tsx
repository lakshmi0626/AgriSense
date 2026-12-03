import { FormEvent, useEffect, useState } from 'react';
import { Check, Plus, ShieldCheck, Trash2, Users, X } from 'lucide-react';
import { Bar, BarChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts';
import { adminApi } from '../api';
import type { AdminStats, Consultation, ExpertVerificationItem, FarmingTip, User } from '../types';

export default function AdminPage() {
  const [tab, setTab] = useState<'overview' | 'verifications' | 'users' | 'content'>('overview');
  const [stats, setStats] = useState<AdminStats | null>(null);
  const [verifications, setVerifications] = useState<ExpertVerificationItem[]>([]);
  const [users, setUsers] = useState<User[]>([]);
  const [consultations, setConsultations] = useState<Consultation[]>([]);
  const [tips, setTips] = useState<FarmingTip[]>([]);

  const [titleEn, setTitleEn] = useState('');
  const [titleTe, setTitleTe] = useState('');
  const [contentEn, setContentEn] = useState('');
  const [contentTe, setContentTe] = useState('');
  const [season, setSeason] = useState('Kharif');
  const [cropType, setCropType] = useState('Rice');

  const loadAll = () => {
    adminApi.stats().then(setStats).catch(() => {});
    adminApi.verifications().then(setVerifications).catch(() => {});
    adminApi.users().then(setUsers).catch(() => {});
    adminApi.consultations().then(setConsultations).catch(() => {});
    adminApi.tips().then(setTips).catch(() => {});
  };

  useEffect(() => {
    loadAll();
  }, []);

  async function decide(id: string, decision: 'approved' | 'rejected') {
    await adminApi.decideVerification(id, decision);
    loadAll();
  }

  async function toggleUser(u: User) {
    await adminApi.setUserActive(u.id, !u.is_active);
    loadAll();
  }

  async function createTip(e: FormEvent) {
    e.preventDefault();
    await adminApi.createTip({
      title_en: titleEn,
      title_te: titleTe,
      content_en: contentEn,
      content_te: contentTe,
      season,
      crop_type: cropType,
      category: 'Advisory',
      is_published: true,
    });
    setTitleEn('');
    setTitleTe('');
    setContentEn('');
    setContentTe('');
    loadAll();
  }

  return (
    <div className="space-y-4">
      <div className="cream-card rounded-3xl p-4">
        <span className="text-[11px] font-bold uppercase tracking-wider text-[#1b6b3a]">
          Administrator Control Center
        </span>
        <h2 className="text-lg font-bold text-[#1e3124]">Platform Operations</h2>
      </div>

      <div className="grid grid-cols-4 gap-1.5 p-1 rounded-2xl bg-[#f8f6ee] border border-[#ebe6d5]">
        {(
          [
            ['overview', 'Stats'],
            ['verifications', 'Experts'],
            ['users', 'Users'],
            ['content', 'Tips'],
          ] as const
        ).map(([key, label]) => (
          <button
            key={key}
            type="button"
            onClick={() => setTab(key)}
            className={`py-2 rounded-xl text-xs font-bold ${
              tab === key ? 'bg-[#1b6b3a] text-white' : 'text-[#617366]'
            }`}
          >
            {label}
          </button>
        ))}
      </div>

      {tab === 'overview' && stats && (
        <div className="space-y-4">
          <div className="grid grid-cols-2 gap-3">
            <StatCard label="Farmers" value={stats.farmers_count} />
            <StatCard label="Verified Experts" value={stats.verified_experts_count} />
            <StatCard label="Crop Diagnoses" value={stats.diagnoses_count} />
            <StatCard label="Consultations" value={stats.consultations_count} />
          </div>

          {stats.diagnoses_by_crop.length > 0 && (
            <div className="rounded-3xl border border-[#e3ebe1] bg-white p-4">
              <h3 className="font-bold text-sm text-[#1e3124] mb-3">Diagnoses by Crop</h3>
              <div className="h-44">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={stats.diagnoses_by_crop}>
                    <XAxis dataKey="crop" tick={{ fontSize: 11 }} />
                    <YAxis allowDecimals={false} tick={{ fontSize: 11 }} />
                    <Tooltip />
                    <Bar dataKey="count" fill="#1b6b3a" radius={[8, 8, 0, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </div>
          )}

          <div className="rounded-3xl border border-[#e3ebe1] bg-white p-4 space-y-2">
            <h3 className="font-bold text-sm text-[#1e3124]">
              Recent Consultations ({consultations.length})
            </h3>
            {consultations.slice(0, 5).map((c) => (
              <div key={c.id} className="text-xs border-b border-[#f0f3ee] py-2 flex justify-between">
                <span>
                  <b>{c.crop_type}</b>: {c.topic} ({c.farmer_name})
                </span>
                <span className="font-bold capitalize text-[#1b6b3a]">{c.status}</span>
              </div>
            ))}
          </div>
        </div>
      )}

      {tab === 'verifications' && (
        <div className="space-y-3">
          {verifications.length === 0 ? (
            <div className="rounded-3xl border border-[#e3ebe1] bg-white p-6 text-center text-xs text-[#617366]">
              No expert verification requests yet.
            </div>
          ) : (
            verifications.map((v) => (
              <div key={v.id} className="rounded-3xl border border-[#e3ebe1] bg-white p-4 space-y-2.5">
                <div className="flex items-start justify-between">
                  <div>
                    <h3 className="font-bold text-sm text-[#1e3124] flex items-center gap-1.5">
                      <ShieldCheck size={15} className="text-[#1b6b3a]" /> {v.expert_name}
                    </h3>
                    <p className="text-xs text-[#617366]">
                      {v.specialization} • {v.experience_years} yrs • License: {v.license_number || 'N/A'}
                    </p>
                  </div>
                  <span className="px-2.5 py-1 rounded-xl bg-[#f8f6ee] text-[11px] font-bold capitalize">
                    {v.status}
                  </span>
                </div>
                {v.status === 'pending' && (
                  <div className="grid grid-cols-2 gap-2">
                    <button
                      type="button"
                      onClick={() => decide(v.id, 'approved')}
                      className="py-2.5 rounded-xl bg-[#1b6b3a] text-white text-xs font-bold flex items-center justify-center gap-1"
                    >
                      <Check size={14} /> Approve
                    </button>
                    <button
                      type="button"
                      onClick={() => decide(v.id, 'rejected')}
                      className="py-2.5 rounded-xl border border-red-200 text-red-700 text-xs font-bold flex items-center justify-center gap-1"
                    >
                      <X size={14} /> Reject
                    </button>
                  </div>
                )}
              </div>
            ))
          )}
        </div>
      )}

      {tab === 'users' && (
        <div className="space-y-2.5">
          {users.map((u) => (
            <div
              key={u.id}
              className="rounded-2xl border border-[#e3ebe1] bg-white p-3.5 flex items-center justify-between gap-2"
            >
              <div>
                <p className="text-sm font-bold text-[#1e3124] flex items-center gap-1.5">
                  <Users size={14} className="text-[#1b6b3a]" /> {u.full_name}
                </p>
                <p className="text-[11px] text-[#617366]">
                  {u.email} • <span className="uppercase font-semibold">{u.role}</span>
                </p>
              </div>
              <button
                type="button"
                onClick={() => toggleUser(u)}
                className={`px-3 py-1.5 rounded-xl text-[11px] font-bold ${
                  u.is_active ? 'bg-[#eaf4ec] text-[#1b6b3a]' : 'bg-red-100 text-red-700'
                }`}
              >
                {u.is_active ? 'Active' : 'Disabled'}
              </button>
            </div>
          ))}
        </div>
      )}

      {tab === 'content' && (
        <div className="space-y-4">
          <form onSubmit={createTip} className="rounded-3xl border border-[#e3ebe1] bg-white p-4 space-y-2.5">
            <h3 className="font-bold text-sm text-[#1e3124]">Publish Farming Tip</h3>
            <input
              required
              minLength={3}
              value={titleEn}
              onChange={(e) => setTitleEn(e.target.value)}
              placeholder="English Title"
              className="w-full px-3 py-2.5 rounded-xl border border-[#e3ebe1] text-xs"
            />
            <input
              required
              minLength={3}
              value={titleTe}
              onChange={(e) => setTitleTe(e.target.value)}
              placeholder="Telugu Title (తెలుగు శీర్షిక)"
              className="w-full px-3 py-2.5 rounded-xl border border-[#e3ebe1] text-xs"
            />
            <textarea
              required
              minLength={10}
              rows={2}
              value={contentEn}
              onChange={(e) => setContentEn(e.target.value)}
              placeholder="English Advisory Content"
              className="w-full px-3 py-2.5 rounded-xl border border-[#e3ebe1] text-xs"
            />
            <textarea
              required
              minLength={10}
              rows={2}
              value={contentTe}
              onChange={(e) => setContentTe(e.target.value)}
              placeholder="Telugu Advisory Content"
              className="w-full px-3 py-2.5 rounded-xl border border-[#e3ebe1] text-xs"
            />
            <div className="grid grid-cols-2 gap-2">
              <input
                value={cropType}
                onChange={(e) => setCropType(e.target.value)}
                placeholder="Crop (e.g. Rice)"
                className="px-3 py-2 rounded-xl border border-[#e3ebe1] text-xs"
              />
              <input
                value={season}
                onChange={(e) => setSeason(e.target.value)}
                placeholder="Season (Kharif/Rabi)"
                className="px-3 py-2 rounded-xl border border-[#e3ebe1] text-xs"
              />
            </div>
            <button
              type="submit"
              className="w-full py-3 rounded-2xl bg-[#1b6b3a] text-white text-xs font-bold flex items-center justify-center gap-1.5"
            >
              <Plus size={15} /> Publish Tip
            </button>
          </form>

          {tips.map((tip) => (
            <div
              key={tip.id}
              className="cream-card rounded-2xl p-3.5 flex items-start justify-between gap-2"
            >
              <div>
                <p className="text-xs font-bold text-[#1e3124]">{tip.title_en}</p>
                <p className="text-[11px] text-[#617366]">{tip.title_te}</p>
              </div>
              <button
                type="button"
                onClick={() => adminApi.deleteTip(tip.id).then(loadAll)}
                className="p-1.5 text-red-700"
              >
                <Trash2 size={15} />
              </button>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

function StatCard({ label, value }: { label: string; value: number }) {
  return (
    <div className="rounded-3xl border border-[#e3ebe1] bg-white p-4">
      <p className="text-xs font-semibold text-[#617366]">{label}</p>
      <p className="text-2xl font-bold text-[#1b6b3a] mt-1">{value}</p>
    </div>
  );
}
