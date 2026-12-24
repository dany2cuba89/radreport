import { useState, useRef, useEffect } from "react";
import { useNavigate } from "react-router-dom";
import { Bell, X, Check, Loader2, ExternalLink } from "lucide-react";
import { useNotifications } from "../hooks/useNotifications";
import { format, parseISO } from "date-fns";
import { es } from "date-fns/locale";

interface Notification {
  id: string;
  type: string;
  title: string;
  message: string | null;
  related_entity_type: string | null;
  related_entity_id: string | null;
  read: boolean;
  created_at: string;
}

const typeIcons: Record<string, React.ReactNode> = {
  study_assigned: <span className="text-blue-600">📋</span>,
  review_requested: <span className="text-orange-600">🔍</span>,
  study_approved: <span className="text-green-600">✅</span>,
  study_returned: <span className="text-red-600">↩️</span>,
  license_expiring: <span className="text-yellow-600">⚠️</span>,
  sync_completed: <span className="text-purple-600">🔄</span>,
};

const typeLabels: Record<string, string> = {
  study_assigned: "Asignación",
  review_requested: "Revisión",
  study_approved: "Aprobado",
  study_returned: "Devuelto",
  license_expiring: "Licencia",
  sync_completed: "Sync",
};

export function NotificationBell() {
  const navigate = useNavigate();
  const { notifications, unreadCount, markAsRead, markAllAsRead, deleteNotification, loading } = useNotifications();
  const [open, setOpen] = useState(false);
  const [localNotifications, setLocalNotifications] = useState<Notification[]>(notifications);
  const dropdownRef = useRef<HTMLDivElement>(null);

  // Sync with hook notifications
  useEffect(() => {
    setLocalNotifications(notifications);
  }, [notifications]);

  // Close dropdown when clicking outside
  useEffect(() => {
    const handleClickOutside = (event: MouseEvent) => {
      if (dropdownRef.current && !dropdownRef.current.contains(event.target as Node)) {
        setOpen(false);
      }
    };
    document.addEventListener("mousedown", handleClickOutside);
    return () => document.removeEventListener("mousedown", handleClickOutside);
  }, []);

  const handleMarkAsRead = async (id: string, e: React.MouseEvent) => {
    e.stopPropagation();
    await markAsRead(id);
    setLocalNotifications((prev) => prev.map((n) => (n.id === id ? { ...n, read: true } : n)));
  };

  const handleDelete = async (id: string, e: React.MouseEvent) => {
    e.stopPropagation();
    await deleteNotification(id);
    setLocalNotifications((prev) => prev.filter((n) => n.id !== id));
  };

  const handleNotificationClick = (notification: Notification) => {
    if (!notification.read) {
      markAsRead(notification.id);
    }
    // Navigate to related entity
    if (notification.related_entity_type === "Study" && notification.related_entity_id) {
      navigate(`/studies/${notification.related_entity_id}`);
    } else if (notification.related_entity_type === "License" && notification.related_entity_id) {
      navigate(`/settings?tab=license`);
    }
    setOpen(false);
  };

  const formatTime = (isoString: string) => {
    try {
      const date = parseISO(isoString);
      const now = new Date();
      const diffMs = now.getTime() - date.getTime();
      const diffMins = Math.floor(diffMs / 60000);
      const diffHours = Math.floor(diffMs / 3600000);
      const diffDays = Math.floor(diffMs / 86400000);

      if (diffMins < 1) return "Ahora";
      if (diffMins < 60) return `Hace ${diffMins} min`;
      if (diffHours < 24) return `Hace ${diffHours} h`;
      if (diffDays < 7) return `Hace ${diffDays} d`;
      return format(date, "dd MMM yyyy", { locale: es });
    } catch {
      return isoString;
    }
  };

  return (
    <div className="relative" ref={dropdownRef}>
      {/* Bell Button */}
      <button
        onClick={() => setOpen(!open)}
        aria-expanded={open}
        className={`relative p-2 rounded-xl transition-colors ${
          open
            ? "bg-primary-100 text-primary-700"
            : "text-gray-400 hover:text-gray-600 hover:bg-gray-100"
        }`}
        aria-label={`Notificaciones${unreadCount > 0 ? ` (${unreadCount} sin leer)` : ""}`}
      >
        <Bell size={22} className={unreadCount > 0 ? "text-primary-600" : ""} />
        {unreadCount > 0 && (
          <span className="absolute -top-1 -right-1 w-5 h-5 bg-red-500 text-white text-xs font-bold rounded-full flex items-center justify-center">
            {unreadCount > 9 ? "9+" : unreadCount}
          </span>
        )}
      </button>

      {/* Dropdown */}
      {open && (
        <div className="absolute right-0 mt-2 w-80 md:w-96 bg-white rounded-xl shadow-lg border border-gray-200 overflow-hidden z-50 animate-in fade-in-20 slide-in-from-top-4">
          {/* Header */}
          <div className="flex items-center justify-between px-4 py-3 border-b border-slate-100 bg-slate-50/60">
            <h3 className="font-semibold text-gray-900">Notificaciones</h3>
            <div className="flex items-center gap-2">
              {unreadCount > 0 && (
                <button
                  onClick={async () => {
                    await markAllAsRead();
                    setLocalNotifications((prev) => prev.map((n) => ({ ...n, read: true })));
                  }}
                  disabled={loading}
                  className="text-xs text-primary-600 hover:underline disabled:opacity-50"
                >
                  Marcar todas leídas
                </button>
              )}
              <button
                onClick={() => setOpen(false)}
                className="p-1 text-gray-400 hover:text-gray-600 rounded"
              >
                <X size={16} />
              </button>
            </div>
          </div>

          {/* List */}
          <div className="max-h-96 overflow-y-auto">
            {loading && localNotifications.length === 0 ? (
              <div className="flex items-center justify-center p-8">
                <Loader2 size={24} className="animate-spin text-primary-600" />
              </div>
            ) : localNotifications.length === 0 ? (
              <div className="p-8 text-center text-gray-500">
                <Bell size={32} className="mx-auto mb-2 opacity-30" />
                <p>No hay notificaciones</p>
              </div>
            ) : (
              <ul className="divide-y divide-gray-100">
                {localNotifications.map((notification) => (
                  <li
                    key={notification.id}
                    onClick={() => handleNotificationClick(notification)}
                    className={`group p-3 hover:bg-slate-50 cursor-pointer transition-colors ${
                      !notification.read ? "bg-primary-50/50" : ""
                    }`}
                  >
                    <div className="flex items-start gap-3">
                      <div className="flex-shrink-0 mt-0.5">
                        {typeIcons[notification.type] || <Bell size={18} className="text-gray-400" />}
                      </div>
                      <div className="flex-1 min-w-0">
                        <div className="flex items-start justify-between gap-2">
                          <p className={`font-medium text-sm ${!notification.read ? "text-gray-900" : "text-gray-700"}`}>
                            {notification.title}
                          </p>
                          <span className="flex-shrink-0 text-xs text-gray-400 whitespace-nowrap">
                            {formatTime(notification.created_at)}
                          </span>
                        </div>
                        {notification.message && (
                          <p className="text-sm text-gray-600 mt-1 line-clamp-2">
                            {notification.message}
                          </p>
                        )}
                        <div className="flex items-center gap-2 mt-1.5">
                          <span className="px-2 py-0.5 text-xs rounded-full bg-gray-100 text-gray-600">
                            {typeLabels[notification.type] || notification.type}
                          </span>
                          {!notification.read && (
                            <span className="w-2 h-2 rounded-full bg-primary-500 flex-shrink-0" />
                          )}
                        </div>
                      </div>
                      <button
                        onClick={(e) => handleDelete(notification.id, e)}
                        className="flex-shrink-0 p-1 text-slate-300 hover:text-red-500 hover:bg-red-50 rounded opacity-100 sm:opacity-0 sm:group-hover:opacity-100 transition-opacity"
                        aria-label="Eliminar"
                      >
                        <X size={14} />
                      </button>
                    </div>
                  </li>
                ))}
              </ul>
            )}
          </div>

        </div>
      )}
    </div>
  );
}