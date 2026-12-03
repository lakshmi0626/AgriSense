import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { Bell, CheckCheck } from 'lucide-react';
import { useTranslation } from 'react-i18next';
import { notificationsApi } from '../api';
import type { NotificationItem } from '../types';

export default function NotificationsPage() {
  const { t } = useTranslation();
  const [items, setItems] = useState<NotificationItem[]>([]);

  const load = () => {
    notificationsApi.list().then(setItems).catch(() => setItems([]));
  };

  useEffect(() => {
    load();
  }, []);

  async function markAll() {
    await notificationsApi.markAllRead();
    load();
  }

  async function markOne(n: NotificationItem) {
    if (!n.is_read) {
      await notificationsApi.markRead(n.id);
      setItems((prev) => prev.map((x) => (x.id === n.id ? { ...x, is_read: true } : x)));
    }
  }

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <h2 className="text-lg font-bold text-[#1e3124]">{t('notifications')}</h2>
        {items.some((i) => !i.is_read) && (
          <button
            type="button"
            onClick={markAll}
            className="flex items-center gap-1.5 text-xs font-bold text-[#1b6b3a]"
          >
            <CheckCheck size={15} /> Mark all read
          </button>
        )}
      </div>

      {items.length === 0 ? (
        <div className="cream-card rounded-3xl p-6 text-center space-y-2">
          <Bell size={28} className="mx-auto text-[#1b6b3a]" />
          <p className="text-xs text-[#617366]">No notifications yet.</p>
        </div>
      ) : (
        <div className="space-y-2.5">
          {items.map((n) => (
            <div
              key={n.id}
              onClick={() => markOne(n)}
              className={`rounded-2xl p-4 border cursor-pointer transition ${
                n.is_read ? 'bg-white border-[#e3ebe1]' : 'cream-card border-[#1b6b3a]/40'
              }`}
            >
              <div className="flex items-center justify-between">
                <h3 className="font-bold text-sm text-[#1e3124]">{n.title}</h3>
                {!n.is_read && <span className="w-2.5 h-2.5 rounded-full bg-[#1b6b3a]" />}
              </div>
              <p className="text-xs text-[#617366] mt-1">{n.body}</p>
              {n.link && (
                <Link to={n.link} className="inline-block mt-2 text-xs font-bold text-[#1b6b3a]">
                  Open →
                </Link>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
