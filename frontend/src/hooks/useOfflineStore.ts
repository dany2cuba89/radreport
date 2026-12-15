import { create } from "zustand";
import { persist } from "zustand/middleware";
import { OfflineAction } from "../types";

interface OfflineState {
  isOnline: boolean;
  pendingActions: OfflineAction[];
  lastSync: string | null;
  setOnline: (online: boolean) => void;
  addAction: (action: OfflineAction) => void;
  clearPending: () => void;
  setLastSync: (date: string) => void;
}

export const useOfflineStore = create<OfflineState>()(
  persist(
    (set) => ({
      isOnline: typeof navigator !== "undefined" ? navigator.onLine : true,
      pendingActions: [],
      lastSync: null,

      setOnline: (online) => set({ isOnline: online }),

      addAction: (action) =>
        set((state) => ({
          pendingActions: [...state.pendingActions, action],
        })),

      clearPending: () => set({ pendingActions: [] }),

      setLastSync: (date) => set({ lastSync: date }),
    }),
    {
      name: "radreport-offline",
      partialize: (state) => ({
        pendingActions: state.pendingActions,
        lastSync: state.lastSync,
      }),
    }
  )
);

// Listen for online/offline events
if (typeof window !== "undefined") {
  window.addEventListener("online", () => useOfflineStore.getState().setOnline(true));
  window.addEventListener("offline", () => useOfflineStore.getState().setOnline(false));
}