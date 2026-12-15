import { Outlet, NavLink, useLocation } from "react-router-dom";
import { useAuth } from "../contexts/AuthContext";
import {
  LayoutDashboard,
  FileText,
  Users,
  FileCheck,
  Settings,
  LogOut,
  Menu,
  X,
  Mic,
  WifiOff,
  Brain,
  Shield,
  Sun,
  Moon,
} from "lucide-react";
import { useState } from "react";
import { syncService } from "../services/api";
import { useOfflineStore } from "../hooks/useOfflineStore";

export function Layout() {
  const { user, logout } = useAuth();
  const { theme, toggleTheme } = useAuth();
  const location = useLocation();
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const [isDictating, setIsDictating] = useState(false);
  const { isOnline, pendingActions } = useOfflineStore();
  const pendingCount = pendingActions.length;

  const navItems = [
    { path: "/dashboard", label: "Inicio", icon: LayoutDashboard },
    { path: "/studies", label: "Estudios", icon: FileText },
    { path: "/patients", label: "Pacientes", icon: Users },
    { path: "/templates", label: "Plantillas", icon: FileCheck },
    { path: "/settings", label: "Configuración", icon: Settings },
  ];

  const adminNavItems = [
    { path: "/users", label: "Usuarios", icon: Shield },
  ];

  const handleSync = async () => {
    try {
      await syncService.sync([]);
    } catch (error) {
      console.error("Sync failed:", error);
    }
  };

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Mobile sidebar overlay */}
      {sidebarOpen && (
        <div
          className="fixed inset-0 z-40 bg-black/50 lg:hidden"
          onClick={() => setSidebarOpen(false)}
        />
      )}

      {/* Sidebar */}
      <aside
        className={`fixed inset-y-0 left-0 z-50 w-64 bg-medical-dark transform transition-transform duration-300 lg:translate-x-0 ${
          sidebarOpen ? "translate-x-0" : "-translate-x-full"
        }`}
      >
        <div className="flex flex-col h-full">
          {/* Header */}
          <div className="flex items-center justify-between h-16 px-4 border-b border-medical-light">
            <h1 className="text-xl font-bold text-white">RadReport</h1>
            <button
              className="lg:hidden text-white hover:text-gray-300"
              onClick={() => setSidebarOpen(false)}
            >
              <X size={24} />
            </button>
          </div>

          {/* Navigation */}
          <nav className="flex-1 px-3 py-4 space-y-1 overflow-y-auto">
            {navItems.map((item) => {
              const isActive = location.pathname.startsWith(item.path);
              return (
                <NavLink
                  key={item.path}
                  to={item.path}
                  className={`flex items-center gap-3 px-3 py-2.5 rounded-lg text-white/80 hover:text-white hover:bg-medical-light/50 transition-colors ${
                    isActive
                      ? "bg-primary-600 text-white shadow-lg"
                      : ""
                  }`}
                >
                  <item.icon size={20} />
                  <span>{item.label}</span>
                </NavLink>
              );
            })}
            {user?.role === "admin" &&
              adminNavItems.map((item) => {
                const isActive = location.pathname.startsWith(item.path);
                return (
                  <NavLink
                    key={item.path}
                    to={item.path}
                    className={`flex items-center gap-3 px-3 py-2.5 rounded-lg text-white/80 hover:text-white hover:bg-medical-light/50 transition-colors ${
                      isActive
                        ? "bg-primary-600 text-white shadow-lg"
                        : ""
                    }`}
                  >
                    <item.icon size={20} />
                    <span>{item.label}</span>
                  </NavLink>
                );
              })}
          </nav>

          {/* Footer */}
          <div className="p-4 border-t border-medical-light">
            <div className="flex items-center gap-3 px-3 py-2 mb-3">
              <div className="w-8 h-8 rounded-full bg-primary-600 flex items-center justify-center text-white font-medium">
                {user?.full_name?.charAt(0).toUpperCase()}
              </div>
              <div className="flex-1 min-w-0">
                <p className="text-white font-medium truncate">{user?.full_name}</p>
                <p className="text-xs text-white/60 capitalize">{user?.role}</p>
              </div>
            </div>
            <button
              onClick={logout}
              className="w-full flex items-center gap-3 px-3 py-2 text-white/80 hover:text-white hover:bg-medical-light/50 rounded-lg transition-colors"
            >
              <LogOut size={20} />
              <span>Cerrar sesión</span>
            </button>
          </div>
        </div>
      </aside>

      {/* Main content */}
      <div className="lg:pl-64">
        {/* Top bar */}
        <header className="sticky top-0 z-30 bg-white border-b border-gray-200 shadow-sm">
          <div className="flex items-center justify-between h-16 px-4 sm:px-6 lg:px-8">
            <button
              className="lg:hidden p-2 text-gray-500 hover:text-gray-700"
              onClick={() => setSidebarOpen(true)}
            >
              <Menu size={24} />
            </button>

            <div className="flex-1 lg:flex-none" />

            <div className="flex items-center gap-4">
              {/* Dictation button */}
              <button
                onClick={() => setIsDictating(!isDictating)}
                className={`flex items-center gap-2 px-4 py-2 rounded-lg text-sm font-medium transition-all ${
                  isDictating
                    ? "dictation-active"
                    : "dictation-inactive"
                }`}
                title={isDictating ? "Detener dictado" : "Iniciar dictado por voz"}
              >
                <Mic size={18} />
                <span>{isDictating ? "Dictando..." : "Dictar"}</span>
              </button>

              {/* Online/Offline status */}
              <div className="flex items-center gap-2">
                {isOnline ? (
                  <span className="flex items-center gap-1 text-green-600 text-sm">
                    <span className="w-2 h-2 rounded-full bg-green-500" />
                    Online
                  </span>
                ) : (
                  <span className="flex items-center gap-1 text-amber-600 text-sm">
                    <WifiOff size={16} />
                    Offline
                  </span>
                )}
                {pendingCount > 0 && (
                  <button
                    onClick={handleSync}
                    className="flex items-center gap-1 px-2 py-1 bg-amber-100 text-amber-800 rounded text-sm hover:bg-amber-200"
                    title={`${pendingCount} cambios pendientes de sincronizar`}
                  >
                    <Brain size={14} />
                    <span>{pendingCount}</span>
                  </button>
                )}
              </div>

              {/* Dark mode toggle */}
              <button
                onClick={toggleTheme}
                className="p-2 text-gray-400 hover:text-gray-600 dark:hover:text-gray-300 rounded-lg hover:bg-gray-100 dark:hover:bg-gray-800 transition-colors"
                title={theme === "light" ? "Modo oscuro" : "Modo claro"}
              >
                {theme === "light" ? <Moon size={20} /> : <Sun size={20} />}
              </button>
            </div>
          </div>
        </header>

        {/* Page content */}
        <main className="p-4 sm:p-6 lg:p-8">
          <Outlet />
        </main>
      </div>
    </div>
  );
}