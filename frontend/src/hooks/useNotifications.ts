import { useEffect, useState, useCallback } from "react";
import { notificationService } from "../services/api";
import { useAuth } from "../contexts/AuthContext";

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

interface UseNotificationsReturn {
  notifications: Notification[];
  unreadCount: number;
  loading: boolean;
  fetchNotifications: () => Promise<void>;
  fetchUnreadCount: () => Promise<void>;
  markAsRead: (id: string) => Promise<void>;
  markAllAsRead: () => Promise<void>;
  deleteNotification: (id: string) => Promise<void>;
}

export function useNotifications(): UseNotificationsReturn {
  const { user } = useAuth();
  const [notifications, setNotifications] = useState<Notification[]>([]);
  const [unreadCount, setUnreadCount] = useState(0);
  const [loading, setLoading] = useState(false);
  const [eventSource, setEventSource] = useState<EventSource | null>(null);

  const fetchNotifications = useCallback(async () => {
    if (!user) return;
    setLoading(true);
    try {
      const res = await notificationService.getNotifications({ limit: 20 });
      setNotifications(res || []);
    } catch (error) {
      console.error("Error fetching notifications:", error);
    } finally {
      setLoading(false);
    }
  }, [user]);

  const fetchUnreadCount = useCallback(async () => {
    if (!user) return;
    try {
      const res = await notificationService.getUnreadCount();
      setUnreadCount(res?.unread_count || 0);
    } catch (error) {
      console.error("Error fetching unread count:", error);
    }
  }, [user]);

  const markAsRead = useCallback(async (id: string) => {
    try {
      await notificationService.markAsRead(id);
      setNotifications((prev) =>
        prev.map((n) => (n.id === id ? { ...n, read: true } : n))
      );
      setUnreadCount((prev) => Math.max(0, prev - 1));
    } catch (error) {
      console.error("Error marking notification as read:", error);
    }
  }, []);

  const markAllAsRead = useCallback(async () => {
    try {
      await notificationService.markAllAsRead();
      setNotifications((prev) => prev.map((n) => ({ ...n, read: true })));
      setUnreadCount(0);
    } catch (error) {
      console.error("Error marking all as read:", error);
    }
  }, []);

  const deleteNotification = useCallback(async (id: string) => {
    const target = notifications.find((n) => n.id === id);
    try {
      await notificationService.deleteNotification(id);
      setNotifications((prev) => prev.filter((n) => n.id !== id));
      if (target && !target.read) {
        setUnreadCount((prev) => Math.max(0, prev - 1));
      }
    } catch (error) {
      console.error("Error deleting notification:", error);
    }
  }, [notifications]);

  // Initialize SSE connection
  useEffect(() => {
    if (!user) return;

    const apiBaseUrl = import.meta.env.VITE_API_URL || "/api/v1";
    const token = localStorage.getItem("access_token");
    const es = new EventSource(
      `${apiBaseUrl}/notifications/stream?token=${encodeURIComponent(token || "")}`,
      { withCredentials: true }
    );

    es.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data);
        if (data.type === "notification") {
          setNotifications((prev) => [data.notification, ...prev.slice(0, 19)]);
          setUnreadCount((prev) => prev + 1);
          // Show browser notification if permission granted
          if (Notification.permission === "granted" && document.visibilityState === "hidden") {
            new Notification(data.notification.title, {
              body: data.notification.message || "",
              icon: "/favicon.ico",
            });
          }
        } else if (data.type === "unread_count") {
          setUnreadCount(data.count);
        }
      } catch (e) {
        // Ignore parse errors (heartbeats, etc.)
      }
    };

    es.onerror = (error) => {
      console.error("SSE error:", error);
      // Reconnection handled automatically by EventSource
    };

    setEventSource(es);

    // Initial fetch
    fetchNotifications();
    fetchUnreadCount();

    return () => {
      es.close();
      setEventSource(null);
    };
  }, [user, fetchNotifications, fetchUnreadCount]);

  // Request browser notification permission
  useEffect(() => {
    if (typeof Notification !== "undefined" && Notification.permission === "default") {
      Notification.requestPermission();
    }
  }, []);

  return {
    notifications,
    unreadCount,
    loading,
    fetchNotifications,
    fetchUnreadCount,
    markAsRead,
    markAllAsRead,
    deleteNotification,
  };
}