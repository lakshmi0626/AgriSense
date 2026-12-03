import { FormEvent, useEffect, useState } from 'react';
import { useSearchParams } from 'react-router-dom';
import { History, Mic, MicOff, Plus, Send, Sprout, Volume2, VolumeX } from 'lucide-react';
import { useTranslation } from 'react-i18next';
import { agriBotApi } from '../api';
import { useAuth } from '../context/AuthContext';
import type { AIConversation, AIMessage } from '../types';

export default function AgriBotPage() {
  const { t } = useTranslation();
  const { language, setLanguage } = useAuth();
  const [searchParams] = useSearchParams();
  const diagnosisId = searchParams.get('diagnosis');

  const [conversations, setConversations] = useState<AIConversation[]>([]);
  const [activeConvId, setActiveConvId] = useState<string | null>(null);
  const [messages, setMessages] = useState<AIMessage[]>([]);
  const [suggestions, setSuggestions] = useState<string[]>([]);
  const [input, setInput] = useState('');
  const [busy, setBusy] = useState(false);
  const [listening, setListening] = useState(false);
  const [speakingId, setSpeakingId] = useState<string | null>(null);
  const [voiceUsed, setVoiceUsed] = useState(false);
  const [voiceNote, setVoiceNote] = useState('');
  const [showHistory, setShowHistory] = useState(false);

  useEffect(() => {
    agriBotApi.suggestions(language).then((r) => setSuggestions(r.questions)).catch(() => {});
  }, [language]);

  useEffect(() => {
    agriBotApi.conversations().then(setConversations).catch(() => {});
  }, []);

  async function openConversation(convId: string) {
    setActiveConvId(convId);
    setShowHistory(false);
    try {
      const msgs = await agriBotApi.messages(convId);
      setMessages(msgs);
    } catch {
      setMessages([]);
    }
  }

  function startNewChat() {
    setActiveConvId(null);
    setMessages([]);
    setShowHistory(false);
  }

  async function sendQuestion(text: string) {
    const clean = text.trim();
    if (!clean || busy) return;
    setBusy(true);
    setInput('');
    setVoiceNote('');
    try {
      const res = await agriBotApi.chat({
        message: clean,
        language,
        conversation_id: activeConvId,
        crop_diagnosis_id: diagnosisId,
        voice_used: voiceUsed,
      });
      setActiveConvId(res.conversation_id);
      setMessages((prev) => [...prev, res.user_message, res.assistant_message]);
      setVoiceUsed(false);
      agriBotApi.conversations().then(setConversations).catch(() => {});
    } catch (err: unknown) {
      setVoiceNote(err instanceof Error ? err.message : 'AgriBot is currently unreachable.');
    } finally {
      setBusy(false);
    }
  }

  function handleSubmit(e: FormEvent) {
    e.preventDefault();
    sendQuestion(input);
  }

  function toggleVoiceInput() {
    const w = window as unknown as {
      SpeechRecognition?: new () => SpeechRecognitionLike;
      webkitSpeechRecognition?: new () => SpeechRecognitionLike;
    };
    const SR = w.SpeechRecognition || w.webkitSpeechRecognition;
    if (!SR) {
      setVoiceNote(
        language === 'te'
          ? 'ఈ బ్రౌజర్‌లో వాయిస్ ఇన్‌పుట్ సపోర్ట్ లేదు. దయచేసి టైప్ చేయండి.'
          : 'Speech-to-text is not supported in this browser. Please type your question.'
      );
      return;
    }
    const rec = new SR();
    rec.lang = language === 'te' ? 'te-IN' : 'en-IN';
    rec.interimResults = false;
    rec.onresult = (event) => {
      const transcript = event.results?.[0]?.[0]?.transcript || '';
      if (transcript) {
        setInput(transcript);
        setVoiceUsed(true);
      }
      setListening(false);
    };
    rec.onerror = () => {
      setListening(false);
      setVoiceNote('Could not capture voice clearly. Please try again or type.');
    };
    rec.onend = () => setListening(false);
    setListening(true);
    setVoiceNote('');
    rec.start();
  }

  function speakMessage(msg: AIMessage) {
    if (!('speechSynthesis' in window)) {
      setVoiceNote('Text-to-speech is not supported on this device.');
      return;
    }
    if (speakingId === msg.id) {
      window.speechSynthesis.cancel();
      setSpeakingId(null);
      return;
    }
    window.speechSynthesis.cancel();
    const utterance = new SpeechSynthesisUtterance(msg.content);
    utterance.lang = msg.language === 'te' ? 'te-IN' : 'en-IN';
    utterance.onend = () => setSpeakingId(null);
    utterance.onerror = () => setSpeakingId(null);
    setSpeakingId(msg.id);
    window.speechSynthesis.speak(utterance);
  }

  return (
    <div className="flex flex-col h-[calc(100vh-11.5rem)] space-y-3">
      {/* Header */}
      <div className="flex items-center justify-between gap-2">
        <div className="flex items-center gap-2.5">
          <div className="w-10 h-10 rounded-2xl bg-[#eaf4ec] text-[#1b6b3a] flex items-center justify-center">
            <Sprout size={20} />
          </div>
          <div>
            <h2 className="font-bold text-base text-[#1e3124]">{t('agriBot')}</h2>
            <p className="text-[11px] text-[#617366]">
              {diagnosisId ? 'Diagnosis follow-up active' : 'Telugu & English Voice Assistant'}
            </p>
          </div>
        </div>

        <div className="flex items-center gap-1.5">
          <button
            type="button"
            onClick={() => setLanguage(language === 'en' ? 'te' : 'en')}
            className="px-2.5 py-1.5 rounded-xl bg-[#f8f6ee] border border-[#ebe6d5] text-xs font-bold text-[#1b6b3a]"
          >
            {language === 'en' ? 'తెలుగు' : 'EN'}
          </button>
          <button
            type="button"
            onClick={() => setShowHistory(!showHistory)}
            className="p-2 rounded-xl border border-[#e3ebe1] bg-white text-[#1e3124]"
            aria-label="Chat history"
          >
            <History size={17} />
          </button>
          <button
            type="button"
            onClick={startNewChat}
            className="p-2 rounded-xl bg-[#eaf4ec] text-[#1b6b3a]"
            aria-label="New chat"
          >
            <Plus size={17} />
          </button>
        </div>
      </div>

      {/* History Drawer */}
      {showHistory && (
        <div className="rounded-2xl border border-[#e3ebe1] bg-[#f8f6ee] p-3 max-h-48 overflow-y-auto space-y-1.5">
          <p className="text-[11px] font-bold uppercase text-[#617366]">Past Conversations</p>
          {conversations.length === 0 ? (
            <p className="text-xs text-[#617366]">No saved chats yet.</p>
          ) : (
            conversations.map((c) => (
              <button
                key={c.id}
                type="button"
                onClick={() => openConversation(c.id)}
                className="w-full text-left px-3 py-2 rounded-xl bg-white border border-[#e3ebe1] text-xs font-medium text-[#1e3124] truncate"
              >
                {c.title}
              </button>
            ))
          )}
        </div>
      )}

      {/* Messages */}
      <div className="flex-1 overflow-y-auto rounded-3xl border border-[#e3ebe1] bg-white p-4 space-y-3">
        {messages.length === 0 ? (
          <div className="text-center py-6 space-y-4">
            <p className="text-sm font-bold text-[#1e3124]">
              {language === 'te' ? 'వ్యవసాయ సందేహం అడగండి' : 'Ask any crop or disease question'}
            </p>
            <div className="flex flex-wrap gap-2 justify-center">
              {suggestions.map((q) => (
                <button
                  key={q}
                  type="button"
                  onClick={() => sendQuestion(q)}
                  className="text-left px-3.5 py-2.5 rounded-2xl cream-card text-xs font-medium text-[#1e3124] hover:border-[#1b6b3a] transition"
                >
                  {q}
                </button>
              ))}
            </div>
          </div>
        ) : (
          messages.map((m) => (
            <div
              key={m.id}
              className={`max-w-[85%] rounded-2xl px-4 py-3 text-sm leading-relaxed ${
                m.sender === 'user'
                  ? 'ml-auto bg-[#1b6b3a] text-white'
                  : 'mr-auto bg-[#f8f6ee] border border-[#ebe6d5] text-[#1e3124]'
              }`}
            >
              <p className="whitespace-pre-wrap">{m.content}</p>
              {m.sender === 'assistant' && (
                <div className="mt-2 flex items-center justify-between gap-2 pt-1.5 border-t border-[#e7e1ce]">
                  <span className="text-[10px] text-[#617366]">
                    {String(m.metadata_json?.source || 'AgriBot')}
                  </span>
                  <button
                    type="button"
                    onClick={() => speakMessage(m)}
                    className="inline-flex items-center gap-1 text-[11px] font-bold text-[#1b6b3a]"
                  >
                    {speakingId === m.id ? <VolumeX size={14} /> : <Volume2 size={14} />}
                    {speakingId === m.id ? t('stopSpeaking') : t('readAloud')}
                  </button>
                </div>
              )}
            </div>
          ))
        )}
        {busy && (
          <div className="mr-auto bg-[#f8f6ee] rounded-2xl px-4 py-2.5 text-xs text-[#617366]">
            Thinking...
          </div>
        )}
      </div>

      {voiceNote && <p className="text-xs text-amber-700 px-1">{voiceNote}</p>}

      {/* Input Bar */}
      <form onSubmit={handleSubmit} className="flex items-center gap-2">
        <button
          type="button"
          onClick={toggleVoiceInput}
          className={`p-3.5 rounded-2xl border transition ${
            listening
              ? 'bg-red-600 text-white border-red-600'
              : 'bg-[#eaf4ec] text-[#1b6b3a] border-[#d2e7d5]'
          }`}
          aria-label={t('listenVoice')}
        >
          {listening ? <MicOff size={20} /> : <Mic size={20} />}
        </button>
        <input
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder={listening ? t('stopListening') : t('askPlaceholder')}
          className="flex-1 px-4 py-3.5 rounded-2xl border border-[#e3ebe1] bg-white text-sm focus:outline-none focus:border-[#1b6b3a]"
        />
        <button
          type="submit"
          disabled={busy || input.trim().length < 2}
          className="p-3.5 rounded-2xl bg-[#1b6b3a] text-white disabled:opacity-50"
          aria-label={t('send')}
        >
          <Send size={20} />
        </button>
      </form>
    </div>
  );
}

interface SpeechRecognitionLike {
  lang: string;
  interimResults: boolean;
  onresult: (event: { results: ArrayLike<ArrayLike<{ transcript: string }>> }) => void;
  onerror: () => void;
  onend: () => void;
  start: () => void;
}
