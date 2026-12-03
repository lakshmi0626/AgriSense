import { FormEvent, useEffect, useRef, useState } from 'react';
import { useSearchParams } from 'react-router-dom';
import {
  CheckCircle2,
  MessageSquare,
  Phone,
  PhoneOff,
  Search,
  Send,
  ShieldCheck,
  Star,
  Users,
  Video,
  X,
} from 'lucide-react';
import { useTranslation } from 'react-i18next';
import { buildWsUrl, expertsApi } from '../api';
import { useAuth } from '../context/AuthContext';
import type { Consultation, ConsultationMessage, ExpertDirectoryItem } from '../types';

export default function ExpertsPage() {
  const { t } = useTranslation();
  const { user } = useAuth();
  const [searchParams] = useSearchParams();

  const [tab, setTab] = useState<'directory' | 'consultations'>(
    user?.role === 'expert' ? 'consultations' : 'directory'
  );
  const [experts, setExperts] = useState<ExpertDirectoryItem[]>([]);
  const [consultations, setConsultations] = useState<Consultation[]>([]);
  const [query, setQuery] = useState('');
  const [langFilter, setLangFilter] = useState('');

  // New consultation form
  const [requestExpert, setRequestExpert] = useState<ExpertDirectoryItem | null>(null);
  const [cropType, setCropType] = useState(searchParams.get('crop') || 'Rice');
  const [topic, setTopic] = useState('');
  const [description, setDescription] = useState('');
  const [callType, setCallType] = useState<'chat' | 'voice' | 'video'>('chat');
  const [feedback, setFeedback] = useState('');

  // Active chat & WebRTC call state
  const [activeCons, setActiveCons] = useState<Consultation | null>(null);
  const [messages, setMessages] = useState<ConsultationMessage[]>([]);
  const [chatInput, setChatInput] = useState('');
  const [callActive, setCallActive] = useState<'voice' | 'video' | null>(null);
  const [callStatus, setCallStatus] = useState('');

  const wsRef = useRef<WebSocket | null>(null);
  const pcRef = useRef<RTCPeerConnection | null>(null);
  const localStreamRef = useRef<MediaStream | null>(null);
  const localVideoRef = useRef<HTMLVideoElement | null>(null);
  const remoteVideoRef = useRef<HTMLVideoElement | null>(null);

  const loadExperts = (q?: string, lang?: string) => {
    expertsApi.list({ q, language: lang }).then(setExperts).catch(() => setExperts([]));
  };

  const loadConsultations = () => {
    expertsApi.consultations().then(setConsultations).catch(() => setConsultations([]));
  };

  useEffect(() => {
    loadExperts();
    loadConsultations();
  }, []);

  useEffect(() => {
    if (!activeCons) return;
    expertsApi.messages(activeCons.id).then(setMessages).catch(() => setMessages([]));

    const ws = new WebSocket(buildWsUrl(activeCons.id));
    wsRef.current = ws;

    ws.onmessage = async (event) => {
      try {
        const data = JSON.parse(event.data);
        if (data.type === 'chat_message' && data.message) {
          setMessages((prev) =>
            prev.some((m) => m.id === data.message.id) ? prev : [...prev, data.message]
          );
        } else if (data.type === 'webrtc_offer' && pcRef.current) {
          await pcRef.current.setRemoteDescription(new RTCSessionDescription(data.sdp));
          const answer = await pcRef.current.createAnswer();
          await pcRef.current.setLocalDescription(answer);
          ws.send(JSON.stringify({ type: 'webrtc_answer', sdp: answer }));
          setCallStatus('Connected');
        } else if (data.type === 'webrtc_answer' && pcRef.current) {
          await pcRef.current.setRemoteDescription(new RTCSessionDescription(data.sdp));
          setCallStatus('Connected');
        } else if (data.type === 'webrtc_ice' && pcRef.current && data.candidate) {
          await pcRef.current.addIceCandidate(new RTCIceCandidate(data.candidate));
        } else if (data.type === 'call_ended') {
          endCall(false);
        }
      } catch {
        // Ignore malformed signaling frame
      }
    };

    return () => {
      ws.close();
      wsRef.current = null;
    };
  }, [activeCons?.id]);

  async function submitRequest(e: FormEvent) {
    e.preventDefault();
    try {
      const created = await expertsApi.createConsultation({
        expert_id: requestExpert?.user_id || null,
        diagnosis_id: searchParams.get('diagnosis') || null,
        crop_type: cropType,
        topic,
        description,
        call_type: callType,
      });
      setConsultations((prev) => [created, ...prev]);
      setRequestExpert(null);
      setTopic('');
      setDescription('');
      setFeedback('Consultation request sent successfully.');
      setTab('consultations');
      setActiveCons(created);
    } catch (err: unknown) {
      setFeedback(err instanceof Error ? err.message : 'Failed to request consultation');
    }
  }

  async function sendChatMessage(e: FormEvent) {
    e.preventDefault();
    if (!activeCons || !chatInput.trim()) return;
    const text = chatInput.trim();
    setChatInput('');
    try {
      const msg = await expertsApi.sendMessage(activeCons.id, text);
      setMessages((prev) => (prev.some((m) => m.id === msg.id) ? prev : [...prev, msg]));
    } catch {
      // ignore
    }
  }

  async function updateStatus(cons: Consultation, status: string) {
    const updated = await expertsApi.updateStatus(cons.id, status);
    setConsultations((prev) => prev.map((c) => (c.id === cons.id ? updated : c)));
    if (activeCons?.id === cons.id) setActiveCons(updated);
  }

  async function startCall(mode: 'voice' | 'video') {
    if (!activeCons) return;
    setCallActive(mode);
    setCallStatus('Starting media...');
    try {
      const stream = await navigator.mediaDevices.getUserMedia({
        audio: true,
        video: mode === 'video',
      });
      localStreamRef.current = stream;
      if (localVideoRef.current && mode === 'video') {
        localVideoRef.current.srcObject = stream;
      }

      const pc = new RTCPeerConnection({
        iceServers: [{ urls: 'stun:stun.l.google.com:19302' }],
      });
      pcRef.current = pc;

      stream.getTracks().forEach((tr) => pc.addTrack(tr, stream));
      pc.ontrack = (ev) => {
        if (remoteVideoRef.current && ev.streams[0]) {
          remoteVideoRef.current.srcObject = ev.streams[0];
        }
      };
      pc.onicecandidate = (ev) => {
        if (ev.candidate && wsRef.current?.readyState === WebSocket.OPEN) {
          wsRef.current.send(JSON.stringify({ type: 'webrtc_ice', candidate: ev.candidate }));
        }
      };

      const offer = await pc.createOffer();
      await pc.setLocalDescription(offer);
      if (wsRef.current?.readyState === WebSocket.OPEN) {
        wsRef.current.send(JSON.stringify({ type: 'webrtc_offer', sdp: offer }));
      }
      setCallStatus('Ringing / waiting for peer...');
      await expertsApi.sendMessage(
        activeCons.id,
        `Started ${mode} call in room ${activeCons.call_room_id || ''}`,
        'call_event'
      );
    } catch {
      setCallStatus('Microphone/camera permission unavailable on this device.');
    }
  }

  function endCall(notifyPeer = true) {
    if (notifyPeer && wsRef.current?.readyState === WebSocket.OPEN) {
      wsRef.current.send(JSON.stringify({ type: 'call_ended' }));
    }
    if (pcRef.current) {
      pcRef.current.close();
      pcRef.current = null;
    }
    if (localStreamRef.current) {
      localStreamRef.current.getTracks().forEach((tr) => tr.stop());
      localStreamRef.current = null;
    }
    setCallActive(null);
    setCallStatus('');
  }

  return (
    <div className="space-y-4">
      <div className="cream-card rounded-3xl p-4 flex items-center justify-between gap-2">
        <div>
          <h2 className="text-lg font-bold text-[#1e3124]">{t('experts')}</h2>
          <p className="text-xs text-[#617366]">
            {user?.role === 'expert'
              ? 'Manage farmer consultation requests & calls'
              : 'Verified specialists • Chat, Voice & Video'}
          </p>
        </div>
        {user?.role === 'expert' && (
          <span
            className={`px-3 py-1 rounded-full text-[11px] font-bold ${
              user.expert_profile?.verified
                ? 'bg-[#eaf4ec] text-[#1b6b3a]'
                : 'bg-amber-100 text-amber-800'
            }`}
          >
            {user.expert_profile?.verified ? t('verified') : t('pendingVerification')}
          </span>
        )}
      </div>

      {/* Tabs */}
      <div className="grid grid-cols-2 gap-2 p-1 rounded-2xl bg-[#f8f6ee] border border-[#ebe6d5]">
        <button
          type="button"
          onClick={() => setTab('directory')}
          className={`py-2.5 rounded-xl text-xs font-bold ${
            tab === 'directory' ? 'bg-[#1b6b3a] text-white' : 'text-[#617366]'
          }`}
        >
          Verified Experts ({experts.length})
        </button>
        <button
          type="button"
          onClick={() => setTab('consultations')}
          className={`py-2.5 rounded-xl text-xs font-bold ${
            tab === 'consultations' ? 'bg-[#1b6b3a] text-white' : 'text-[#617366]'
          }`}
        >
          Consultations ({consultations.length})
        </button>
      </div>

      {feedback && (
        <div className="p-3 rounded-2xl bg-[#eaf4ec] text-xs font-semibold text-[#1b6b3a]">
          {feedback}
        </div>
      )}

      {/* Directory Tab */}
      {tab === 'directory' && (
        <div className="space-y-3">
          <div className="flex gap-2">
            <div className="relative flex-1">
              <Search size={16} className="absolute left-3.5 top-3.5 text-[#617366]" />
              <input
                value={query}
                onChange={(e) => {
                  setQuery(e.target.value);
                  loadExperts(e.target.value, langFilter);
                }}
                placeholder="Search specialization, crop or name..."
                className="w-full pl-9 pr-3 py-3 rounded-2xl border border-[#e3ebe1] bg-white text-xs"
              />
            </div>
            <select
              value={langFilter}
              onChange={(e) => {
                setLangFilter(e.target.value);
                loadExperts(query, e.target.value);
              }}
              className="px-3 py-2.5 rounded-2xl border border-[#e3ebe1] bg-white text-xs font-semibold"
            >
              <option value="">All Lang</option>
              <option value="te">తెలుగు</option>
              <option value="en">English</option>
            </select>
          </div>

          {experts.length === 0 ? (
            <div className="rounded-3xl border border-[#e3ebe1] bg-white p-6 text-center space-y-3">
              <Users size={30} className="mx-auto text-[#1b6b3a]" />
              <p className="text-sm font-bold text-[#1e3124]">No verified experts matched yet</p>
              <p className="text-xs text-[#617366]">
                You can still submit a general consultation request for the next available verified officer.
              </p>
              <button
                type="button"
                onClick={() => setRequestExpert(null)}
                className="hidden"
              />
              <button
                type="button"
                onClick={() => {
                  setRequestExpert({
                    user_id: '',
                    full_name: 'Next Available Verified Expert',
                    email: '',
                    specialization: 'General Agronomy',
                    experience_years: 0,
                    languages: ['en', 'te'],
                    verified: true,
                    rating: 0,
                    consultation_count: 0,
                  });
                }}
                className="px-4 py-2.5 rounded-xl bg-[#1b6b3a] text-white text-xs font-bold"
              >
                Request Open Consultation
              </button>
            </div>
          ) : (
            experts.map((exp) => (
              <div
                key={exp.user_id}
                className="rounded-3xl border border-[#e3ebe1] bg-white p-4 space-y-3"
              >
                <div className="flex items-start justify-between gap-2">
                  <div>
                    <div className="flex items-center gap-1.5">
                      <h3 className="font-bold text-sm text-[#1e3124]">{exp.full_name}</h3>
                      <ShieldCheck size={15} className="text-[#1b6b3a]" />
                    </div>
                    <p className="text-xs font-semibold text-[#1b6b3a]">{exp.specialization}</p>
                    <p className="text-[11px] text-[#617366] mt-0.5">
                      {exp.qualification || 'Agronomy Specialist'} • {exp.experience_years} yrs exp •{' '}
                      {exp.languages.join(', ').toUpperCase()}
                    </p>
                  </div>
                  <span className="inline-flex items-center gap-1 px-2 py-1 rounded-xl bg-[#f8f6ee] text-xs font-bold text-[#1e3124]">
                    <Star size={12} className="text-amber-500 fill-amber-500" />
                    {exp.rating > 0 ? exp.rating.toFixed(1) : 'New'}
                  </span>
                </div>
                {exp.bio && <p className="text-xs text-[#617366]">{exp.bio}</p>}
                <button
                  type="button"
                  onClick={() => setRequestExpert(exp)}
                  className="w-full py-3 rounded-2xl bg-[#1b6b3a] text-white text-xs font-bold"
                >
                  Request Chat / Voice / Video Consultation
                </button>
              </div>
            ))
          )}
        </div>
      )}

      {/* Consultations & Live Room Tab */}
      {tab === 'consultations' && (
        <div className="space-y-3">
          {activeCons ? (
            <div className="rounded-3xl border border-[#d6e5d4] bg-white p-4 space-y-3">
              <div className="flex items-center justify-between gap-2 pb-2 border-b border-[#e3ebe1]">
                <div>
                  <button
                    type="button"
                    onClick={() => {
                      endCall();
                      setActiveCons(null);
                    }}
                    className="text-xs font-bold text-[#1b6b3a]"
                  >
                    ← Back to list
                  </button>
                  <h3 className="font-bold text-sm text-[#1e3124] mt-1">{activeCons.topic}</h3>
                  <p className="text-[11px] text-[#617366]">
                    {activeCons.crop_type} • Status: {activeCons.status}
                  </p>
                </div>
                <div className="flex items-center gap-1.5">
                  <button
                    type="button"
                    onClick={() => startCall('voice')}
                    className="p-2.5 rounded-xl bg-[#eaf4ec] text-[#1b6b3a]"
                    aria-label="Voice call"
                  >
                    <Phone size={17} />
                  </button>
                  <button
                    type="button"
                    onClick={() => startCall('video')}
                    className="p-2.5 rounded-xl bg-[#1b6b3a] text-white"
                    aria-label="Video call"
                  >
                    <Video size={17} />
                  </button>
                </div>
              </div>

              {user?.role === 'expert' && activeCons.status === 'pending' && (
                <button
                  type="button"
                  onClick={() => updateStatus(activeCons, 'accepted')}
                  className="w-full py-2.5 rounded-xl bg-[#1b6b3a] text-white text-xs font-bold flex items-center justify-center gap-1.5"
                >
                  <CheckCircle2 size={15} /> Accept Consultation
                </button>
              )}

              {callActive && (
                <div className="rounded-2xl bg-[#143922] text-white p-3 space-y-2">
                  <div className="flex items-center justify-between text-xs">
                    <span className="font-bold uppercase">
                      {callActive} Call • {callStatus}
                    </span>
                    <button
                      type="button"
                      onClick={() => endCall()}
                      className="px-3 py-1.5 rounded-xl bg-red-600 text-white font-bold flex items-center gap-1"
                    >
                      <PhoneOff size={14} /> End
                    </button>
                  </div>
                  {callActive === 'video' && (
                    <div className="grid grid-cols-2 gap-2">
                      <video
                        ref={localVideoRef}
                        autoPlay
                        muted
                        playsInline
                        className="w-full h-32 rounded-xl bg-black object-cover"
                      />
                      <video
                        ref={remoteVideoRef}
                        autoPlay
                        playsInline
                        className="w-full h-32 rounded-xl bg-black object-cover"
                      />
                    </div>
                  )}
                </div>
              )}

              <div className="max-h-64 overflow-y-auto space-y-2 p-2 bg-[#fafcf9] rounded-2xl">
                {messages.map((m) => (
                  <div
                    key={m.id}
                    className={`max-w-[85%] rounded-2xl px-3.5 py-2.5 text-xs ${
                      m.sender_id === user?.id
                        ? 'ml-auto bg-[#1b6b3a] text-white'
                        : 'mr-auto bg-white border border-[#e3ebe1] text-[#1e3124]'
                    }`}
                  >
                    <p className="font-bold text-[10px] opacity-80 mb-0.5">{m.sender_name}</p>
                    <p>{m.content}</p>
                  </div>
                ))}
              </div>

              <form onSubmit={sendChatMessage} className="flex gap-2">
                <input
                  value={chatInput}
                  onChange={(e) => setChatInput(e.target.value)}
                  placeholder="Write a message..."
                  className="flex-1 px-3.5 py-2.5 rounded-xl border border-[#e3ebe1] text-xs"
                />
                <button
                  type="submit"
                  className="px-4 py-2.5 rounded-xl bg-[#1b6b3a] text-white text-xs font-bold"
                >
                  <Send size={15} />
                </button>
              </form>
            </div>
          ) : consultations.length === 0 ? (
            <div className="rounded-3xl border border-[#e3ebe1] bg-white p-6 text-center text-xs text-[#617366]">
              No consultations yet. Choose a verified expert to start a consultation.
            </div>
          ) : (
            consultations.map((c) => (
              <div
                key={c.id}
                className="rounded-3xl border border-[#e3ebe1] bg-white p-4 space-y-2"
              >
                <div className="flex items-start justify-between gap-2">
                  <div>
                    <span className="px-2.5 py-0.5 rounded-full bg-[#eaf4ec] text-[#1b6b3a] text-[10px] font-bold uppercase">
                      {c.crop_type} • {c.call_type}
                    </span>
                    <h3 className="font-bold text-sm text-[#1e3124] mt-1">{c.topic}</h3>
                    <p className="text-xs text-[#617366]">
                      {user?.role === 'expert' ? `Farmer: ${c.farmer_name}` : `Expert: ${c.expert_name || 'Pending assignment'}`}
                    </p>
                  </div>
                  <span className="px-2.5 py-1 rounded-xl bg-[#f8f6ee] text-[11px] font-bold text-[#1e3124] capitalize">
                    {c.status}
                  </span>
                </div>
                <button
                  type="button"
                  onClick={() => setActiveCons(c)}
                  className="w-full py-2.5 rounded-2xl border border-[#1b6b3a] text-[#1b6b3a] text-xs font-bold flex items-center justify-center gap-1.5"
                >
                  <MessageSquare size={15} /> Open Chat & Call Room
                </button>
              </div>
            ))
          )}
        </div>
      )}

      {/* Request Modal */}
      {requestExpert && (
        <div className="fixed inset-0 z-50 bg-black/45 flex items-end sm:items-center justify-center p-3">
          <form
            onSubmit={submitRequest}
            className="w-full max-w-md bg-white rounded-3xl p-5 space-y-3 shadow-xl"
          >
            <div className="flex items-center justify-between">
              <h3 className="font-bold text-base text-[#1e3124]">
                Consult {requestExpert.full_name}
              </h3>
              <button type="button" onClick={() => setRequestExpert(null)} className="p-1.5">
                <X size={18} />
              </button>
            </div>
            <div className="grid grid-cols-2 gap-2">
              <input
                required
                value={cropType}
                onChange={(e) => setCropType(e.target.value)}
                placeholder="Crop (e.g. Rice)"
                className="px-3 py-2.5 rounded-xl border border-[#e3ebe1] text-xs"
              />
              <select
                value={callType}
                onChange={(e) => setCallType(e.target.value as 'chat' | 'voice' | 'video')}
                className="px-3 py-2.5 rounded-xl border border-[#e3ebe1] text-xs"
              >
                <option value="chat">Chat</option>
                <option value="voice">Voice Call</option>
                <option value="video">Video Call</option>
              </select>
            </div>
            <input
              required
              minLength={3}
              value={topic}
              onChange={(e) => setTopic(e.target.value)}
              placeholder="Topic (e.g. Yellow spots on rice leaves)"
              className="w-full px-3 py-2.5 rounded-xl border border-[#e3ebe1] text-xs"
            />
            <textarea
              required
              minLength={5}
              rows={4}
              value={description}
              onChange={(e) => setDescription(e.target.value)}
              placeholder="Describe symptoms, crop age, and recent weather..."
              className="w-full px-3 py-2.5 rounded-xl border border-[#e3ebe1] text-xs"
            />
            <button
              type="submit"
              className="w-full py-3.5 rounded-2xl bg-[#1b6b3a] text-white text-xs font-bold"
            >
              Send Consultation Request
            </button>
          </form>
        </div>
      )}
    </div>
  );
}
