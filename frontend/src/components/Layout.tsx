import { Outlet, NavLink, useLocation, useNavigate } from "react-router-dom";
import { useAuth } from "../contexts/AuthContext";
import { NotificationBell } from "./NotificationBell";
import { studyService } from "../services/api";
import type { GlobalSearchResponse } from "../types";
import {
  LayoutDashboard,
  FileText,
  Users,
  FileCheck,
  Settings,
  LogOut,
  Menu,
  X,
  WifiOff,
  RefreshCw,
  Activity,
  ShieldCheck,
  ScrollText,
  Search,
  BarChart3,
  User as UserIcon,
  Loader2,
} from "lucide-react";
import { useState, useEffect, useRef } from "react";
import { syncService } from "../services/api";
import { useOfflineStore } from "../hooks/useOfflineStore";
import { format } from "date-fns";
import { es } from "date-fns/locale";

const ROLE_LABELS: Record<string, string> = {
  admin: "Administrador",
  especialista: "Especialista",
  residente: "Residente",
  tecnico: "Técnico",
};

function GlobalSearchBox() {
  const navigate = useNavigate();
  const [query, setQuery] = useState("");
  const [results, setResults] = useState<GlobalSearchResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [open, setOpen] = useState(false);
  const containerRef = useRef<HTMLDivElement | null>(null);

  useEffect(() => {
    const q = query.trim();
    if (q.length < 2) {
      setResults(null);
      setLoading(false);
      return;
    }
    setLoading(true);
    const timer = window.setTimeout(async () => {
      try {
        const data = await studyService.globalSearch(q);
        setResults(data);
        setOpen(true);
      } catch {
        setResults(null);
      } finally {
        setLoading(false);
      }
    }, 280);
    return () => window.clearTimeout(timer);
  }, [query]);

  useEffect(() => {
    const onClickOutside = (event: MouseEvent) => {
      if (containerRef.current && !containerRef.current.contains(event.target as Node)) {
        setOpen(false);
      }
    };
    document.addEventListener("mousedown", onClickOutside);
    return () => document.removeEventListener("mousedown", onClickOutside);
  }, []);

  const goTo = (path: string) => {
    setOpen(false);
    setQuery("");
    setResults(null);
    navigate(path);
  };

  const hasResults = Boolean(results && (results.studies.length > 0 || results.patients.length > 0));

  return (
    <div ref={containerRef} className="relative flex-1 max-w-md">
      <div className="relative">
        <Search className="absolute left-3 top-1/2 -translate-y-1/2 text-slate-400 w-4 h-4 pointer-events-none" />
        <input
          type="text"
          value={query}
          onChange={(e) => {
            setQuery(e.target.value);
            setOpen(true);
          }}
          onFocus={() => query.trim().length >= 2 && setOpen(true)}
          onKeyDown={(e) => {
            if (e.key === "Escape") setOpen(false);
            if (e.key === "Enter" && query.trim().length >= 2) {
              goTo(`/studies?search=${encodeURIComponent(query.trim())}`);
            }
          }}
          placeholder="Buscar estudios, pacientes, acceso, MRN, CI…"
          aria-label="Búsqueda global"
          className="w-full h-9 pl-9 pr-9 rounded-xl border border-slate-200 bg-slate-50 text-sm text-slate-800 placeholder:text-slate-400 focus:bg-white focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
        />
        {loading && <Loader2 size={15} className="absolute right-3 top-1/2 -translate-y-1/2 text-slate-400 animate-spin" />}
      </div>
      {open && query.trim().length >= 2 && (
        <div className="absolute left-0 right-0 mt-2 bg-white rounded-2xl border border-slate-200/80 shadow-xl z-50 max-h-96 overflow-y-auto">
          {loading && !results ? (
            <div className="px-4 py-5 text-sm text-slate-500 flex items-center gap-2">
              <Loader2 size={15} className="animate-spin" /> Buscando…
            </div>
          ) : !hasResults ? (
            <div className="px-4 py-5 text-sm text-slate-500">Sin resultados para “{query.trim()}”</div>
          ) : (
            <div className="p-2 space-y-2">
              {results!.studies.length > 0 && (
                <div>
                  <p className="px-2 py-1 text-[11px] font-semibold uppercase tracking-wider text-slate-400">Estudios</p>
                  {results!.studies.map((study) => (
                    <button
                      key={study.id}
                      type="button"
                      onClick={() => goTo(`/studies/${study.id}`)}
                      className="w-full text-left flex items-center gap-3 rounded-xl px-2.5 py-2 hover:bg-slate-50"
                    >
                      <span className="h-8 w-8 rounded-lg bg-primary-50 text-primary-600 flex items-center justify-center shrink-0">
                        <FileText size={15} />
                      </span>
                      <span className="min-w-0 flex-1">
                        <span className="block text-sm font-medium text-slate-900 truncate">
                          {study.accession_number}
                          {study.patient ? ` · ${study.patient.last_name}, ${study.patient.first_name}` : ""}
                        </span>
                        <span className="block text-xs text-slate-500 truncate">
                          {study.modality} · {study.study_description || "Sin descripción"}
                        </span>
                      </span>
                      <span className="text-[11px] text-slate-400 capitalize shrink-0">{study.status}</span>
                    </button>
                  ))}
                </div>
              )}
              {results!.patients.length > 0 && (
                <div>
                  <p className="px-2 py-1 text-[11px] font-semibold uppercase tracking-wider text-slate-400">Pacientes</p>
                  {results!.patients.map((patient) => (
                    <button
                      key={patient.id}
                      type="button"
                      onClick={() => goTo(`/patients?patient=${patient.id}`)}
                      className="w-full text-left flex items-center gap-3 rounded-xl px-2.5 py-2 hover:bg-slate-50"
                    >
                      <span className="h-8 w-8 rounded-lg bg-slate-100 text-slate-600 flex items-center justify-center shrink-0">
                        <UserIcon size={15} />
                      </span>
                      <span className="min-w-0 flex-1">
                        <span className="block text-sm font-medium text-slate-900 truncate">
                          {patient.last_name}, {patient.first_name}
                        </span>
                        <span className="block text-xs text-slate-500 truncate">
                          MRN: {patient.mrn}{patient.ci ? ` · CI: ${patient.ci}` : ""}
                        </span>
                      </span>
                    </button>
                  ))}
                </div>
              )}
            </div>
          )}
        </div>
      )}
    </div>
  );
}

export function Layout() {
  const { user, logout } = useAuth();
  const location = useLocation();
  const navigate = useNavigate();
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const [syncing, setSyncing] = useState(false);
  const { isOnline, pendingActions } = useOfflineStore();
  const pendingCount = pendingActions.length;

  const clinicalNav = [
    { path: "/inicio", label: "Inicio", icon: LayoutDashboard },
    { path: "/studies", label: "Estudios", icon: FileText },
    { path: "/patients", label: "Pacientes", icon: Users },
    { path: "/templates", label: "Plantillas", icon: FileCheck },
    { path: "/stats", label: "Estadísticas", icon: BarChart3 },
  ];

  const appNav = [{ path: "/settings", label: "Configuración", icon: Settings }];

  const adminNavItems = [
    { path: "/audit-logs", label: "Auditoría", icon: ScrollText },
  ];

  const handleSync = async () => {
    setSyncing(true);
    try {
      await syncService.sync([]);
    } catch (error) {
      console.error("Sync failed:", error);
    } finally {
      setSyncing(false);
    }
  };

  const getPageMeta = () => {
    const p = location.pathname;
    if (p === "/inicio") return { title: "Inicio", section: "Resumen" };
    if (p === "/studies/new") return { title: "Nuevo estudio", section: "Estudios" };
    if (p.startsWith("/studies/")) return { title: "Detalle del estudio", section: "Estudios" };
    if (p.startsWith("/studies")) return { title: "Estudios", section: "Clínico" };
    if (p.startsWith("/patients")) return { title: "Pacientes", section: "Clínico" };
    if (p.startsWith("/templates")) return { title: "Plantillas", section: "Clínico" };
    if (p.startsWith("/stats")) return { title: "Estadísticas", section: "Clínico" };
    if (p.startsWith("/settings")) return { title: "Configuración", section: "Aplicación" };
    if (p.startsWith("/audit-logs")) return { title: "Auditoría", section: "Administración" };
    if (p.startsWith("/users")) return { title: "Usuarios", section: "Administración" };
    return { title: "RadReport", section: "" };
  };
  const pageMeta = getPageMeta();

  const renderNavItem = (item: { path: string; label: string; icon: typeof Activity }) => {
    const isActive =
      location.pathname === item.path ||
      (item.path !== "/inicio" && location.pathname.startsWith(`${item.path}/`)) ||
      (item.path === "/studies" && location.pathname.startsWith("/studies"));
    return (
      <NavLink
        key={item.path}
        to={item.path}
        onClick={() => setSidebarOpen(false)}
        className={`group relative flex items-center gap-3 rounded-xl px-3 py-2.5 text-sm font-medium transition-all ${
          isActive
            ? "bg-white/10 text-white shadow-sm ring-1 ring-white/10"
            : "text-slate-300/80 hover:bg-white/5 hover:text-white"
        }`}
      >
        {isActive && (
          <span className="absolute left-0 top-1/2 h-6 w-1 -translate-y-1/2 rounded-r-full bg-primary-400" />
        )}
        <item.icon
          size={19}
          className={isActive ? "text-primary-300" : "text-slate-400 group-hover:text-slate-200"}
        />
        <span className="flex-1">{item.label}</span>
      </NavLink>
    );
  };

  return (
    <div className="min-h-screen bg-slate-50">
      {/* Mobile sidebar overlay */}
      {sidebarOpen && (
        <div
          className="fixed inset-0 z-40 bg-slate-900/50 backdrop-blur-sm lg:hidden"
          onClick={() => setSidebarOpen(false)}
        />
      )}

      {/* Sidebar */}
      <aside
        className={`fixed inset-y-0 left-0 z-50 w-64 bg-gradient-to-b from-medical-dark via-medical-dark to-[#132b47] transform transition-transform duration-300 lg:translate-x-0 ${
          sidebarOpen ? "translate-x-0" : "-translate-x-full"
        }`}
      >
        <div className="flex flex-col h-full">
          {/* Brand */}
          <div className="flex items-center justify-between h-16 px-5 border-b border-white/10">
            <div className="flex items-center gap-2.5 min-w-0">
              <div className="h-9 w-9 rounded-xl bg-primary-500/20 ring-1 ring-primary-400/30 flex items-center justify-center text-primary-300 shrink-0">
                <Activity size={20} />
              </div>
              <div className="min-w-0">
                <h1 className="text-lg font-bold text-white leading-tight tracking-tight">RadReport</h1>
                <p className="text-[11px] text-slate-400 leading-tight truncate">Informes radiológicos</p>
              </div>
            </div>
            <button
              className="lg:hidden text-slate-300 hover:text-white p-1"
              onClick={() => setSidebarOpen(false)}
              aria-label="Cerrar menú"
            >
              <X size={22} />
            </button>
          </div>

          {/* Navigation */}
          <nav className="flex-1 px-3 py-5 space-y-6 overflow-y-auto">
            <div>
              <p className="px-3 mb-2 text-[11px] font-semibold uppercase tracking-wider text-slate-400/80">
                Clínico
              </p>
              <div className="space-y-1">
                {clinicalNav.map(renderNavItem)}
              </div>
            </div>

            <div>
              <p className="px-3 mb-2 text-[11px] font-semibold uppercase tracking-wider text-slate-400/80">
                Aplicación
              </p>
              <div className="space-y-1">
                {appNav.map(renderNavItem)}
              </div>
            </div>

            {user?.role === "admin" && (
              <div>
                <p className="px-3 mb-2 flex items-center gap-1.5 text-[11px] font-semibold uppercase tracking-wider text-slate-400/80">
                  <ShieldCheck size={12} /> Administración
                </p>
                <div className="space-y-1">{adminNavItems.map(renderNavItem)}</div>
              </div>
            )}
          </nav>

          {/* Footer */}
          <div className="p-3 border-t border-white/10">
            <div className="flex items-center gap-3 rounded-xl bg-white/5 px-3 py-2.5 mb-2">
              <div className="w-9 h-9 rounded-full bg-gradient-to-br from-primary-400 to-primary-600 flex items-center justify-center text-white font-semibold text-sm shrink-0 shadow-sm">
                {user?.full_name?.charAt(0).toUpperCase() || "?"}
              </div>
              <div className="flex-1 min-w-0">
                <p className="text-sm font-medium text-white truncate">{user?.full_name}</p>
                <p className="text-[11px] text-slate-400 truncate">
                  {ROLE_LABELS[user?.role || ""] || user?.role}
                  {user?.username ? ` · @${user.username}` : ""}
                </p>
              </div>
            </div>
            <button
              onClick={logout}
              className="w-full flex items-center gap-3 px-3 py-2 text-sm text-slate-300 hover:text-red-200 hover:bg-red-500/10 rounded-xl transition-colors"
            >
              <LogOut size={18} />
              <span>Cerrar sesión</span>
            </button>
          </div>
        </div>
      </aside>

      {/* Main content */}
      <div className="lg:pl-64">
        {/* Top bar */}
        <header className="sticky top-0 z-30 bg-white/90 backdrop-blur border-b border-slate-200">
          <div className="flex items-center justify-between h-16 px-4 sm:px-6 lg:px-8 gap-4">
            <div className="flex items-center gap-3 min-w-0">
              <button
                className="lg:hidden p-2 -ml-2 text-slate-500 hover:text-slate-800 hover:bg-slate-100 rounded-lg"
                onClick={() => setSidebarOpen(true)}
                aria-label="Abrir menú"
              >
                <Menu size={22} />
              </button>
              <div className="min-w-0">
                {pageMeta.section && (
                  <p className="text-[11px] font-medium uppercase tracking-wider text-slate-400 leading-tight">
                    {pageMeta.section}
                  </p>
                )}
                <h2 className="text-base font-semibold text-slate-900 leading-tight truncate">
                  {pageMeta.title}
                </h2>
              </div>
            </div>

            <div className="hidden md:flex flex-1 justify-center px-2">
              <GlobalSearchBox />
            </div>

            <div className="flex items-center gap-2 sm:gap-3">
              <span className="hidden xl:inline text-xs text-slate-400 capitalize whitespace-nowrap">
                {format(new Date(), "EEE d MMM yyyy", { locale: es })}
              </span>

              <span className="hidden sm:block h-6 w-px bg-slate-200" />

              {/* Online/Offline status */}
              {isOnline ? (
                <span className="inline-flex items-center gap-1.5 rounded-full bg-emerald-50 px-2.5 py-1 text-xs font-medium text-emerald-700 ring-1 ring-emerald-200">
                  <span className="w-1.5 h-1.5 rounded-full bg-emerald-500" />
                  En línea
                </span>
              ) : (
                <span className="inline-flex items-center gap-1.5 rounded-full bg-amber-50 px-2.5 py-1 text-xs font-medium text-amber-700 ring-1 ring-amber-200">
                  <WifiOff size={14} />
                  Sin conexión
                </span>
              )}

              {pendingCount > 0 && (
                <button
                  onClick={handleSync}
                  disabled={syncing}
                  className="inline-flex items-center gap-1.5 rounded-full bg-amber-100 px-2.5 py-1 text-xs font-medium text-amber-800 hover:bg-amber-200 disabled:opacity-60"
                  title={`${pendingCount} cambios pendientes de sincronizar`}
                >
                  <RefreshCw size={13} className={syncing ? "animate-spin" : ""} />
                  {pendingCount}
                </button>
              )}

              <NotificationBell />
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
