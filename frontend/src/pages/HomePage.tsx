import { useEffect, useMemo, useState } from "react";
import { useAuth } from "../contexts/AuthContext";
import { studyService } from "../services/api";
import { useNavigate } from "react-router-dom";
import {
  FileText,
  Clock,
  CheckCircle,
  AlertTriangle,
  Plus,
  Search,
  Eye,
  BarChart2,
  Activity,
  ArrowRight,
  RefreshCw,
  ClipboardList,
  UserCheck,
  CalendarDays,
  TrendingUp,
  FolderOpen,
  Stethoscope,
} from "lucide-react";
import { format, parseISO } from "date-fns";
import { es } from "date-fns/locale";
import { StudyResponse, StudyStatus } from "../types";
import { toast } from "sonner";
import { statusConfig, modalityColors } from "../constants/statusConfig";

interface DashboardData {
  total: number;
  by_status: Record<StudyStatus, number>;
  today: number;
  this_week: number;
  approved_today: number;
  urgent_open: number;
  my_studies: number;
  my_assigned: number;
  pending_my_review: number;
  by_modality: { modality: string; count: number }[];
  recent: StudyResponse[];
}

const EMPTY_DASHBOARD: DashboardData = {
  total: 0,
  by_status: { recibido: 0, revisado: 0, aprobado: 0 },
  today: 0,
  this_week: 0,
  approved_today: 0,
  urgent_open: 0,
  my_studies: 0,
  my_assigned: 0,
  pending_my_review: 0,
  by_modality: [],
  recent: [],
};

const MODALITY_BAR_COLORS: Record<string, string> = {
  CT: "bg-rose-500",
  MR: "bg-sky-500",
  CR: "bg-emerald-500",
  DX: "bg-orange-500",
  MG: "bg-pink-500",
  US: "bg-cyan-500",
  XA: "bg-indigo-500",
  RF: "bg-teal-500",
  NM: "bg-violet-500",
  PT: "bg-fuchsia-500",
  OT: "bg-slate-500",
};

export function HomePage() {
  const { user } = useAuth();
  const navigate = useNavigate();
  const [dashboard, setDashboard] = useState<DashboardData>(EMPTY_DASHBOARD);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [search, setSearch] = useState("");

  const loadDashboard = async (silent = false) => {
    if (silent) setRefreshing(true);
    else setLoading(true);
    try {
      const data = await studyService.getDashboard();
      setDashboard({ ...EMPTY_DASHBOARD, ...data });
    } catch (error) {
      toast.error("No se pudo cargar el resumen de inicio");
    } finally {
      setLoading(false);
      setRefreshing(false);
    }
  };

  useEffect(() => {
    loadDashboard();
  }, []);

  const roleLabel =
    user?.role === "admin"
      ? "Administrador"
      : user?.role === "especialista"
        ? "Especialista"
        : user?.role === "residente"
          ? "Residente"
          : user?.role === "tecnico"
            ? "Técnico"
            : user?.role || "";

  const isReviewerRole = user?.role === "especialista" || user?.role === "admin";
  const pendingLabel = isReviewerRole ? "Por aprobar" : "Esperando aprobación";
  const pendingHint = isReviewerRole
    ? "Estudios revisados que requieren tu firma"
    : "Tus informes pendientes de aprobación";

  const firstName = user?.full_name?.split(" ")[0] || user?.full_name || "";
  const todayLabel = format(new Date(), "EEEE d 'de' MMMM 'de' yyyy", { locale: es });

  const formatDate = (dateStr: string | null) => {
    if (!dateStr) return "—";
    try {
      return format(parseISO(dateStr), "dd MMM yyyy", { locale: es });
    } catch {
      return dateStr;
    }
  };

  const filteredRecent = useMemo(() => {
    const term = search.trim().toLowerCase();
    if (!term) return dashboard.recent;
    return dashboard.recent.filter((s) => {
      const patientName = `${s.patient?.last_name || ""} ${s.patient?.first_name || ""}`.toLowerCase();
      return (
        s.accession_number.toLowerCase().includes(term) ||
        patientName.includes(term) ||
        (s.study_description || "").toLowerCase().includes(term)
      );
    });
  }, [dashboard.recent, search]);

  const totalByStatus = Math.max(
    1,
    dashboard.by_status.recibido + dashboard.by_status.revisado + dashboard.by_status.aprobado
  );

  const statusSegments: {
    key: StudyStatus;
    label: string;
    count: number;
    bar: string;
    dot: string;
    link: string;
  }[] = [
    {
      key: "recibido",
      label: "Recibidos",
      count: dashboard.by_status.recibido,
      bar: "bg-sky-500",
      dot: "bg-sky-500",
      link: "/studies?status=recibido",
    },
    {
      key: "revisado",
      label: "En revisión",
      count: dashboard.by_status.revisado,
      bar: "bg-amber-500",
      dot: "bg-amber-500",
      link: "/studies?status=revisado",
    },
    {
      key: "aprobado",
      label: "Aprobados",
      count: dashboard.by_status.aprobado,
      bar: "bg-emerald-500",
      dot: "bg-emerald-500",
      link: "/studies?status=aprobado",
    },
  ];

  if (loading) {
    return (
      <div className="flex flex-col items-center justify-center h-80 gap-3">
        <div className="animate-spin rounded-full h-12 w-12 border-4 border-primary-500 border-t-transparent" />
        <p className="text-sm text-slate-500">Cargando resumen del servicio…</p>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Hero */}
      <section className="relative overflow-hidden rounded-3xl bg-gradient-to-br from-slate-900 via-medical-dark to-primary-800 p-6 sm:p-8 text-white shadow-lg">
        <div className="pointer-events-none absolute -right-16 -top-20 h-64 w-64 rounded-full bg-primary-400/20 blur-2xl" />
        <div className="pointer-events-none absolute -bottom-24 left-1/3 h-56 w-56 rounded-full bg-cyan-300/10 blur-2xl" />
        <div className="relative flex flex-col lg:flex-row lg:items-center lg:justify-between gap-6">
          <div className="max-w-2xl">
            <div className="flex items-center gap-2 text-primary-200 text-sm">
              <CalendarDays size={16} />
              <span className="capitalize">{todayLabel}</span>
            </div>
            <h1 className="mt-2 text-2xl sm:text-3xl font-bold tracking-tight">
              Hola, {firstName}
            </h1>
            <p className="mt-1.5 text-sm sm:text-base text-slate-200">
              {roleLabel} · Este es el estado actual del servicio de radiología.
            </p>
            <div className="mt-4 flex flex-wrap gap-2">
              <span className="inline-flex items-center gap-1.5 rounded-full bg-white/10 px-3 py-1 text-xs font-medium text-slate-100 ring-1 ring-white/15">
                <Activity size={14} className="text-sky-300" />
                {dashboard.today} estudios hoy
              </span>
              <span className="inline-flex items-center gap-1.5 rounded-full bg-white/10 px-3 py-1 text-xs font-medium text-slate-100 ring-1 ring-white/15">
                <ClipboardList size={14} className="text-amber-300" />
                {dashboard.pending_my_review} {isReviewerRole ? "por aprobar" : "esperando aprobación"}
              </span>
              {dashboard.urgent_open > 0 && (
                <span className="inline-flex items-center gap-1.5 rounded-full bg-red-500/20 px-3 py-1 text-xs font-medium text-red-100 ring-1 ring-red-300/30">
                  <AlertTriangle size={14} />
                  {dashboard.urgent_open} urgentes abiertos
                </span>
              )}
            </div>
          </div>
          <div className="flex flex-wrap items-center gap-2">
            <button
              type="button"
              onClick={() => navigate("/studies/new")}
              className="inline-flex items-center gap-2 rounded-xl bg-white px-4 py-2.5 text-sm font-semibold text-medical-dark shadow-sm hover:bg-primary-50 transition-colors"
            >
              <Plus size={18} />
              Nuevo estudio
            </button>
            <button
              type="button"
              onClick={() => navigate("/studies")}
              className="inline-flex items-center gap-2 rounded-xl bg-white/10 px-4 py-2.5 text-sm font-semibold text-white ring-1 ring-white/20 hover:bg-white/20 transition-colors"
            >
              <FolderOpen size={18} />
              Ver estudios
            </button>
            <button
              type="button"
              onClick={() => loadDashboard(true)}
              disabled={refreshing}
              title="Actualizar resumen"
              className="inline-flex items-center justify-center rounded-xl bg-white/10 p-2.5 text-white ring-1 ring-white/20 hover:bg-white/20 transition-colors disabled:opacity-60"
            >
              <RefreshCw size={18} className={refreshing ? "animate-spin" : ""} />
            </button>
          </div>
        </div>
      </section>

      {/* KPI cards */}
      <section className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-3 gap-4">
        <KpiCard
          title="Total de estudios"
          value={dashboard.total}
          hint="Abrir la lista completa"
          icon={<FileText size={22} />}
          iconClass="bg-slate-100 text-slate-700"
          onClick={() => navigate("/studies")}
        />
        <KpiCard
          title="Recibidos"
          value={dashboard.by_status.recibido}
          hint="Pendientes de informe"
          icon={<Clock size={22} />}
          iconClass="bg-sky-100 text-sky-700"
          onClick={() => navigate("/studies?status=recibido")}
        />
        <KpiCard
          title="En revisión"
          value={dashboard.by_status.revisado}
          hint="Esperando aprobación del especialista"
          icon={<Stethoscope size={22} />}
          iconClass="bg-amber-100 text-amber-700"
          onClick={() => navigate("/studies?status=revisado")}
        />
        <KpiCard
          title="Aprobados"
          value={dashboard.by_status.aprobado}
          hint={
            dashboard.approved_today > 0
              ? `${dashboard.approved_today} aprobados hoy`
              : "Informes finalizados"
          }
          icon={<CheckCircle size={22} />}
          iconClass="bg-emerald-100 text-emerald-700"
          onClick={() => navigate("/studies?status=aprobado")}
        />
        <KpiCard
          title={pendingLabel}
          value={dashboard.pending_my_review}
          hint={pendingHint}
          icon={<UserCheck size={22} />}
          iconClass="bg-orange-100 text-orange-700"
          onClick={() => navigate("/studies?pending_my_review=1")}
        />
        <KpiCard
          title="Mis asignados"
          value={dashboard.my_assigned}
          hint={`${dashboard.my_studies} estudios con tu autoría`}
          icon={<ClipboardList size={22} />}
          iconClass="bg-indigo-100 text-indigo-700"
          onClick={() => navigate("/studies?my_assigned=1")}
        />
      </section>

      {/* Workflow + modality */}
      <section className="grid grid-cols-1 xl:grid-cols-3 gap-6">
        <div className="xl:col-span-2 bg-white rounded-2xl border border-slate-200/80 shadow-sm p-5 sm:p-6">
          <div className="flex items-start justify-between gap-4">
            <div>
              <h2 className="text-lg font-semibold text-slate-900 flex items-center gap-2">
                <TrendingUp size={20} className="text-primary-600" />
                Flujo del servicio
              </h2>
              <p className="text-sm text-slate-500 mt-0.5">
                Distribución de estudios por estado del informe
              </p>
            </div>
            <button
              type="button"
              onClick={() => navigate("/studies")}
              className="hidden sm:inline-flex items-center gap-1 text-sm font-medium text-primary-600 hover:text-primary-700"
            >
              Ver todos <ArrowRight size={15} />
            </button>
          </div>

          <div className="mt-5 h-3 w-full overflow-hidden rounded-full bg-slate-100 flex">
            {statusSegments.map((segment) => {
              const width = (segment.count / totalByStatus) * 100;
              if (width === 0) return null;
              return (
                <button
                  key={segment.key}
                  type="button"
                  title={`${segment.label}: ${segment.count}`}
                  onClick={() => navigate(segment.link)}
                  className={`${segment.bar} h-full transition-all hover:opacity-80`}
                  style={{ width: `${width}%` }}
                />
              );
            })}
          </div>

          <div className="mt-4 grid grid-cols-1 sm:grid-cols-3 gap-3">
            {statusSegments.map((segment) => (
              <button
                key={segment.key}
                type="button"
                onClick={() => navigate(segment.link)}
                className="group rounded-xl border border-slate-200 bg-slate-50/60 p-3 text-left hover:border-primary-300 hover:bg-primary-50/50 transition-colors"
              >
                <div className="flex items-center justify-between">
                  <span className="flex items-center gap-2 text-sm text-slate-600">
                    <span className={`h-2.5 w-2.5 rounded-full ${segment.dot}`} />
                    {segment.label}
                  </span>
                  <ArrowRight
                    size={14}
                    className="text-slate-300 group-hover:text-primary-500 transition-colors"
                  />
                </div>
                <p className="mt-1.5 text-2xl font-bold text-slate-900">{segment.count}</p>
                <p className="text-xs text-slate-500">
                  {Math.round((segment.count / totalByStatus) * 100)}% del total
                </p>
              </button>
            ))}
          </div>

          <div className="mt-5 grid grid-cols-2 sm:grid-cols-4 gap-3 border-t border-slate-100 pt-4">
            <MiniMetric label="Estudios hoy" value={dashboard.today} />
            <MiniMetric label="Últimos 7 días" value={dashboard.this_week} />
            <MiniMetric label="Aprobados hoy" value={dashboard.approved_today} />
            <MiniMetric
              label="Urgentes abiertos"
              value={dashboard.urgent_open}
              alert={dashboard.urgent_open > 0}
            />
          </div>
        </div>

        <div className="bg-white rounded-2xl border border-slate-200/80 shadow-sm p-5 sm:p-6">
          <h2 className="text-lg font-semibold text-slate-900 flex items-center gap-2">
            <BarChart2 size={20} className="text-primary-600" />
            Por modalidad
          </h2>
          <p className="text-sm text-slate-500 mt-0.5">Haz clic para filtrar estudios</p>

          {dashboard.by_modality.length === 0 ? (
            <p className="text-sm text-slate-500 text-center py-10">Sin datos todavía</p>
          ) : (
            <div className="mt-5 space-y-3">
              {dashboard.by_modality.slice(0, 8).map(({ modality, count }) => {
                const max = Math.max(...dashboard.by_modality.map((m) => m.count), 1);
                const percent = Math.round((count / Math.max(dashboard.total, 1)) * 100);
                return (
                  <button
                    key={modality}
                    type="button"
                    onClick={() => navigate(`/studies?modality=${modality}`)}
                    className="group w-full text-left"
                    title={`Ver estudios de modalidad ${modality}`}
                  >
                    <div className="flex items-center justify-between text-sm mb-1">
                      <span className="font-medium text-slate-700 group-hover:text-primary-600">
                        {modality}
                      </span>
                      <span className="text-slate-500 text-xs">
                        {count.toLocaleString("es-ES")} · {percent}%
                      </span>
                    </div>
                    <div className="h-2.5 w-full rounded-full bg-slate-100 overflow-hidden">
                      <div
                        className={`h-full rounded-full transition-all group-hover:opacity-80 ${
                          MODALITY_BAR_COLORS[modality] || "bg-slate-500"
                        }`}
                        style={{ width: `${Math.max((count / max) * 100, 2)}%` }}
                      />
                    </div>
                  </button>
                );
              })}
            </div>
          )}
        </div>
      </section>

      {/* Recent studies */}
      <section className="bg-white rounded-2xl border border-slate-200/80 shadow-sm overflow-hidden">
        <div className="p-5 sm:p-6 border-b border-slate-100 flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
          <div>
            <h2 className="text-lg font-semibold text-slate-900">Últimos estudios</h2>
            <p className="text-sm text-slate-500 mt-0.5">
              Los 8 estudios incorporados más recientemente
            </p>
          </div>
          <div className="flex items-center gap-2">
            <div className="relative">
              <Search className="absolute left-3 top-1/2 -translate-y-1/2 text-slate-400 w-4 h-4" />
              <input
                type="text"
                placeholder="Buscar en recientes…"
                value={search}
                onChange={(e) => setSearch(e.target.value)}
                className="pl-9 pr-3 py-2 border border-slate-200 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-primary-500 w-full sm:w-56"
              />
            </div>
            <button
              type="button"
              onClick={() => navigate("/studies")}
              className="shrink-0 inline-flex items-center gap-1.5 rounded-lg border border-slate-200 px-3 py-2 text-sm font-medium text-slate-700 hover:bg-slate-50"
            >
              Ver todos <ArrowRight size={15} />
            </button>
          </div>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full">
            <thead>
              <tr className="bg-slate-50/80 text-left text-xs font-semibold text-slate-500 uppercase tracking-wider">
                <th className="px-5 py-3">Acceso</th>
                <th className="px-5 py-3">Paciente</th>
                <th className="px-5 py-3">Modalidad</th>
                <th className="px-5 py-3">Descripción</th>
                <th className="px-5 py-3">Estado</th>
                <th className="px-5 py-3">Fecha estudio</th>
                <th className="px-5 py-3 text-right">Abrir</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {filteredRecent.length === 0 ? (
                <tr>
                  <td colSpan={7} className="px-5 py-12 text-center text-slate-500">
                    {search ? "No hay coincidencias en los estudios recientes" : "Todavía no hay estudios"}
                  </td>
                </tr>
              ) : (
                filteredRecent.map((study) => {
                  const status = statusConfig[study.status];
                  const modalityColor =
                    modalityColors[study.modality] || "bg-slate-100 text-slate-700";
                  return (
                    <tr key={study.id} className="hover:bg-slate-50/70 transition-colors">
                      <td className="px-5 py-3 font-mono text-sm text-slate-900">
                        {study.accession_number}
                      </td>
                      <td className="px-5 py-3">
                        <div className="font-medium text-slate-900">
                          {study.patient
                            ? `${study.patient.last_name}, ${study.patient.first_name}`
                            : "—"}
                        </div>
                        <div className="text-xs text-slate-500">{study.patient?.mrn}</div>
                      </td>
                      <td className="px-5 py-3">
                        <span
                          className={`px-2 py-0.5 rounded-full text-xs font-medium ${modalityColor}`}
                        >
                          {study.modality}
                        </span>
                      </td>
                      <td className="px-5 py-3 text-slate-600 truncate max-w-xs">
                        {study.study_description || "—"}
                      </td>
                      <td className="px-5 py-3">
                        <span
                          className={`inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-xs font-medium ${status.color}`}
                        >
                          {status.icon}
                          {status.label}
                        </span>
                      </td>
                      <td className="px-5 py-3 text-sm text-slate-500">
                        {formatDate(study.study_date)}
                      </td>
                      <td className="px-5 py-3 text-right">
                        <button
                          type="button"
                          onClick={() => navigate(`/studies/${study.id}`)}
                          className="inline-flex items-center gap-1.5 rounded-lg px-2.5 py-1.5 text-sm font-medium text-primary-600 hover:bg-primary-50"
                        >
                          <Eye size={16} />
                          Abrir
                        </button>
                      </td>
                    </tr>
                  );
                })
              )}
            </tbody>
          </table>
        </div>
      </section>
    </div>
  );
}

function KpiCard({
  title,
  value,
  hint,
  icon,
  iconClass,
  onClick,
}: {
  title: string;
  value: number;
  hint: string;
  icon: React.ReactNode;
  iconClass: string;
  onClick: () => void;
}) {
  return (
    <button
      type="button"
      onClick={onClick}
      className="group text-left bg-white rounded-2xl border border-slate-200/80 p-5 shadow-sm hover:shadow-md hover:border-primary-300 hover:-translate-y-0.5 transition-all focus:outline-none focus:ring-2 focus:ring-primary-500"
    >
      <div className="flex items-start justify-between gap-3">
        <div className={`rounded-xl p-2.5 ${iconClass}`}>{icon}</div>
        <ArrowRight
          size={18}
          className="text-slate-300 group-hover:text-primary-600 group-hover:translate-x-0.5 transition-all"
        />
      </div>
      <p className="mt-4 text-2xl font-bold text-slate-900 tabular-nums">
        {value.toLocaleString("es-ES")}
      </p>
      <p className="mt-0.5 text-sm font-semibold text-slate-700">{title}</p>
      <p className="mt-1 text-xs text-slate-500">{hint}</p>
    </button>
  );
}

function MiniMetric({
  label,
  value,
  alert = false,
}: {
  label: string;
  value: number;
  alert?: boolean;
}) {
  return (
    <div>
      <p className={`text-xl font-bold tabular-nums ${alert ? "text-red-600" : "text-slate-900"}`}>
        {value.toLocaleString("es-ES")}
      </p>
      <p className="text-xs text-slate-500">{label}</p>
    </div>
  );
}
