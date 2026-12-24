/**
 * IndexedDB Backup/Restore utilities for RadReport
 * Handles export/import of all local offline data
 */

export interface BackupData {
  version: string;
  timestamp: string;
  offlineStore: {
    pendingActions: any[];
    lastSync: string | null;
  } | null;
  authToken: string | null;
  userPreferences: {
    theme: "light" | "dark" | "system";
  } | null;
  // Add other localStorage keys as needed
  [key: string]: any;
}

const STORAGE_NAME = "radreport-offline";
const AUTH_TOKEN_KEY = "access_token";
const THEME_KEY = "theme";
const USER_PREFERENCES_KEY = "user_preferences";

/**
 * Get all data from IndexedDB (Zustand persist storage)
 */
export async function getIndexedDBData(dbName: string): Promise<any> {
  return new Promise((resolve, reject) => {
    const request = indexedDB.open(dbName);
    
    request.onsuccess = (event) => {
      const db = (event.target as IDBOpenDBRequest).result;
      const transaction = db.transaction([dbName], "readonly");
      const store = transaction.objectStore(dbName);
      const getRequest = store.get(dbName);
      
      getRequest.onsuccess = () => {
        resolve(getRequest.result?.state || null);
      };
      getRequest.onerror = () => reject(getRequest.error);
    };
    
    request.onerror = () => reject(request.error);
  });
}

/**
 * Export all local data to a JSON file
 */
export async function exportLocalData(): Promise<BackupData> {
  const backup: BackupData = {
    version: "1.0",
    timestamp: new Date().toISOString(),
    offlineStore: null,
    authToken: null,
    userPreferences: null,
  };

  try {
    // Get offline store data from IndexedDB
    const offlineData = await getIndexedDBData(STORAGE_NAME);
    if (offlineData) {
      backup.offlineStore = {
        pendingActions: offlineData.pendingActions || [],
        lastSync: offlineData.lastSync || null,
      };
    }
  } catch (error) {
    console.warn("Could not read offline store from IndexedDB:", error);
  }

  // Get auth token from localStorage
  backup.authToken = localStorage.getItem(AUTH_TOKEN_KEY);

  // Get theme preference
  const theme = localStorage.getItem(THEME_KEY);
  if (theme) {
    backup.userPreferences = { theme: theme as "light" | "dark" | "system" };
  }

  // Get any other user preferences
  const userPrefs = localStorage.getItem(USER_PREFERENCES_KEY);
  if (userPrefs) {
    try {
      backup.userPreferences = { ...backup.userPreferences, ...JSON.parse(userPrefs) };
    } catch (e) {
      console.warn("Could not parse user preferences:", e);
    }
  }

  return backup;
}

/**
 * Download backup as JSON file
 */
export function downloadBackup(backup: BackupData, filename?: string): void {
  const blob = new Blob([JSON.stringify(backup, null, 2)], { type: "application/json" });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = filename || `radreport-backup-${new Date().toISOString().split("T")[0]}.json`;
  document.body.appendChild(a);
  a.click();
  document.body.removeChild(a);
  URL.revokeObjectURL(url);
}

/**
 * Import/Restore local data from backup
 */
export async function importLocalData(backup: BackupData): Promise<{ success: boolean; message: string }> {
  try {
    // Validate backup structure
    if (!backup.version || !backup.timestamp) {
      return { success: false, message: "Archivo de backup inválido: falta versión o timestamp" };
    }

    // Restore offline store to IndexedDB
    if (backup.offlineStore) {
      await setIndexedDBData(STORAGE_NAME, {
        state: {
          pendingActions: backup.offlineStore.pendingActions || [],
          lastSync: backup.offlineStore.lastSync || null,
        },
        version: 0, // Zustand version
      });
    }

    // Restore auth token
    if (backup.authToken) {
      localStorage.setItem(AUTH_TOKEN_KEY, backup.authToken);
    }

    // Restore theme
    if (backup.userPreferences?.theme) {
      localStorage.setItem(THEME_KEY, backup.userPreferences.theme);
      // Apply theme immediately
      document.documentElement.classList.remove("light", "dark");
      const theme = backup.userPreferences.theme;
      if (theme === "system") {
        const prefersDark = window.matchMedia("(prefers-color-scheme: dark)").matches;
        document.documentElement.classList.add(prefersDark ? "dark" : "light");
      } else {
        document.documentElement.classList.add(theme);
      }
    }

    // Restore other user preferences
    if (backup.userPreferences) {
      const { theme, ...otherPrefs } = backup.userPreferences;
      if (Object.keys(otherPrefs).length > 0) {
        localStorage.setItem(USER_PREFERENCES_KEY, JSON.stringify(otherPrefs));
      }
    }

    return { success: true, message: "Backup restaurado correctamente. Recargue la página para aplicar cambios." };
  } catch (error: any) {
    console.error("Error importing backup:", error);
    return { success: false, message: `Error restaurando backup: ${error.message}` };
  }
}

/**
 * Set data in IndexedDB (Zustand persist storage)
 */
function setIndexedDBData(dbName: string, data: any): Promise<void> {
  return new Promise((resolve, reject) => {
    const request = indexedDB.open(dbName, 1);
    
    request.onupgradeneeded = (event) => {
      const db = (event.target as IDBOpenDBRequest).result;
      if (!db.objectStoreNames.contains(dbName)) {
        db.createObjectStore(dbName);
      }
    };
    
    request.onsuccess = (event) => {
      const db = (event.target as IDBOpenDBRequest).result;
      const transaction = db.transaction([dbName], "readwrite");
      const store = transaction.objectStore(dbName);
      const putRequest = store.put(data, dbName);
      
      putRequest.onsuccess = () => resolve();
      putRequest.onerror = () => reject(putRequest.error);
    };
    
    request.onerror = () => reject(request.error);
  });
}

/**
 * Clear all local data (IndexedDB + localStorage)
 */
export async function clearLocalData(): Promise<{ success: boolean; message: string }> {
  try {
    // Clear IndexedDB
    await clearIndexedDB(STORAGE_NAME);
    
    // Clear localStorage (but keep some keys if needed)
    const keysToKeep = ["theme"]; // Keep theme preference
    const allKeys = Object.keys(localStorage);
    for (const key of allKeys) {
      if (!keysToKeep.includes(key)) {
        localStorage.removeItem(key);
      }
    }
    
    // Reload page to reset Zustand store
    return { success: true, message: "Caché local limpiado. Recargue la página." };
  } catch (error: any) {
    console.error("Error clearing local data:", error);
    return { success: false, message: `Error limpiando caché: ${error.message}` };
  }
}

/**
 * Clear IndexedDB database
 */
function clearIndexedDB(dbName: string): Promise<void> {
  return new Promise((resolve, reject) => {
    const request = indexedDB.deleteDatabase(dbName);
    request.onsuccess = () => resolve();
    request.onerror = () => reject(request.error);
    request.onblocked = () => reject(new Error("Database deletion blocked"));
  });
}

/**
 * Get storage usage info
 */
export async function getStorageInfo(): Promise<{
  indexedDBSize: number;
  localStorageSize: number;
  totalSize: number;
}> {
  let indexedDBSize = 0;
  let localStorageSize = 0;

  try {
    // Estimate IndexedDB size
    if ("storage" in navigator && "estimate" in navigator.storage) {
      const estimate = await navigator.storage.estimate();
      indexedDBSize = estimate.usage || 0;
    }
  } catch (e) {
    console.warn("Could not estimate storage:", e);
  }

  try {
    // Calculate localStorage size
    for (const key of Object.keys(localStorage)) {
      localStorageSize += localStorage.getItem(key)?.length || 0;
    }
  } catch (e) {
    console.warn("Could not calculate localStorage size:", e);
  }

  return {
    indexedDBSize,
    localStorageSize,
    totalSize: indexedDBSize + localStorageSize,
  };
}

/**
 * Format bytes to human readable
 */
export function formatBytes(bytes: number): string {
  if (bytes === 0) return "0 B";
  const k = 1024;
  const sizes = ["B", "KB", "MB", "GB"];
  const i = Math.floor(Math.log(bytes) / Math.log(k));
  return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + " " + sizes[i];
}