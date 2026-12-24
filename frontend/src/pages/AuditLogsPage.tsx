import { useState, useEffect, useMemo } from "react";
import { useQuery } from "@tanstack/react-query";
import { auditService } from "../services/api";
import {
  Search,
  Filter,
  ChevronDown,
  ChevronUp,
  Eye,
  Download,
  ChevronLeft,
  ChevronRight,
  Loader2,
  FileText,
  User,
  Database,
  Clock,
  AlertCircle,
  CheckCircle,
  XCircle,
  ArrowUpDown,
  ScrollText,
  RotateCcw,
  Calendar,
} from "lucide-react";
import { format, parseISO } from "date-fns";
import { es } from "date-fns/locale";
import { toast } from "sonner";
import { PageHeader } from "../components/PageHeader";

interface AuditLog {
  id: string;
  user_id: string | null;
  entity_type: string;
  entity_id: string;
  action: string;
  old_values: Record<string, any> | null;
  new_values: Record<string, any> | null;
  ip_address: string | null;
  user_agent: string | null;
  created_at: string;
  user: {
    id: string;
    username: string;
    full_name: string;
    role: string;
  } | null;
}

interface AuditStats {
  total: number;
  today: number;
  by_action: Record<string, number>;
  by_entity: Record<string, number>;
}

const actionColors: Record<string, string> = {
  create: "bg-green-100 text-green-700",
  update: "bg-blue-100 text-blue-700",
  delete: "bg-red-100 text-red-700",
  sign: "bg-purple-100 text-purple-700",
  view: "bg-slate-100 text-slate-700",
  assign: "bg-indigo-100 text-indigo-700",
  review: "bg-orange-100 text-orange-700",
  approve: "bg-emerald-100 text-emerald-700",
  return: "bg-amber-100 text-amber-700",
};

const actionLabels: Record<string, string> = {
  create: "Crear",
  update: "Actualizar",
  delete: "Eliminar",
  sign: "Aprobar",
  view: "Ver",
  assign: "Asignar",
  review: "Revisar",
  approve: "Aprobar",
  return: "Devolver",
};

const entityIcons: Record<string, React.ReactNode> = {
  Study: <FileText size={14} className="text-blue-600" />,
  Patient: <User size={14} className="text-green-600" />,
  Template: <Database size={14} className="text-purple-600" />,
  User: <User size={14} className="text-orange-600" />,
  License: <CheckCircle size={14} className="text-yellow-600" />,
};

export function AuditLogsPage() {
  const [filters, setFilters] = useState({
    search: "",
    entity_type: "",
    action: "",
    user_id: "",
    date_from: "",
    date_to: "",
  });
  const [page, setPage] = useState(1);
  const [pageSize, setPageSize] = useState(50);
  const [showFilters, setShowFilters] = useState(true);
  const [selectedLog, setSelectedLog] = useState<AuditLog | null>(null);
  const [showDiffModal, setShowDiffModal] = useState(false);

  // Fetch stats
  const { data: stats, refetch: refetchStats } = useQuery({
    queryKey: ["audit-stats"],
    queryFn: () => auditService.getStats(),
  });

  // Fetch logs with filters
  const { data: logsData, isLoading, error, refetch } = useQuery({
    queryKey: ["audit-logs", page, pageSize, filters],
    queryFn: async () => {
      const res = await auditService.getLogs({
        skip: (page - 1) * pageSize,
        limit: pageSize,
        ...(filters.entity_type && { entity_type: filters.entity_type }),
        ...(filters.action && { action: filters.action }),
        ...(filters.user_id && { user_id: filters.user_id }),
        ...(filters.date_from && { date_from: filters.date_from }),
        ...(filters.date_to && { date_to: filters.date_to }),
      });
      return res as AuditLog[];
    },
    placeholderData: (previousData) => previousData,
  });

  const logs = logsData || [];
  const totalLogs = logs.length; // Note: backend doesn't return total count, would need separate endpoint

  // Unique values for filter dropdowns
  const entityTypes = useMemo(() => [...new Set(logs.map((l) => l.entity_type))].sort(), [logs]);
  const actions = useMemo(() => [...new Set(logs.map((l) => l.action))].sort(), [logs]);
  const users = useMemo(
    () => [...new Map(logs.filter((l) => l.user).map((l) => [l.user!.id, l.user!])).values()],
    [logs]
  );

  const handleFilterChange = (key: string, value: any) => {
    setFilters((prev) => ({ ...prev, [key]: value }));
    setPage(1);
  };

  const clearFilters = () => {
    setFilters({ search: "", entity_type: "", action: "", user_id: "", date_from: "", date_to: "" });
    setPage(1);
  };

  const hasActiveFilters = filters.entity_type || filters.action || filters.user_id || filters.date_from || filters.date_to;

  const formatDate = (dateStr: string) => {
    try {
      const date = parseISO(dateStr);
      return format(date, "dd/MM/yyyy HH:mm:ss", { locale: es });
    } catch {
      return dateStr;
    }
  };

  const handleExportCSV = () => {
    if (logs.length === 0) return;
    const headers = ["Fecha", "Usuario", "Entidad", "Acción", "ID Entidad", "IP", "Detalles"];
    const rows = logs.map((log) => [
      formatDate(log.created_at),
      log.user?.full_name || log.user?.username || "Sistema",
      log.entity_type,
      actionLabels[log.action] || log.action,
      log.entity_id,
      log.ip_address || "—",
      log.new_values ? JSON.stringify(log.new_values).substring(0, 100) : "—",
    ]);
    const csv = [headers.join(","), ...rows.map((r) => r.map((c) => `"${c}"`).join(","))].join("\n");
    const blob = new Blob([csv], { type: "text/csv;charset=utf-8;" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `audit-logs-${format(new Date(), "yyyyMMdd")}.csv`;
    a.click();
    URL.revokeObjectURL(url);
    toast.success(`${logs.length} registros exportados a CSV`);
  };

  const openDiffModal = (log: AuditLog) => {
    setSelectedLog(log);
    setShowDiffModal(true);
  };

  const getDiff = (oldVal: any, newVal: any, path: string = ""): Array<{ path: string; old: any; new: any; type: "added" | "removed" | "changed" }> => {
    const diffs: Array<{ path: string; old: any; new: any; type: "added" | "removed" | "changed" }> = [];

    if (oldVal === newVal) return diffs;

    if (oldVal === null || oldVal === undefined) {
      diffs.push({ path, old: null, new: newVal, type: "added" });
      return diffs;
    }

    if (newVal === null || newVal === undefined) {
      diffs.push({ path, old: oldVal, new: null, type: "removed" });
      return diffs;
    }

    if (typeof oldVal === "object" && typeof newVal === "object" && !Array.isArray(oldVal) && !Array.isArray(newVal)) {
      const allKeys = new Set([...Object.keys(oldVal), ...Object.keys(newVal)]);
      for (const key of allKeys) {
        const newPath = path ? `${path}.${key}` : key;
        diffs.push(...getDiff(oldVal[key], newVal[key], newPath));
      }
    } else if (Array.isArray(oldVal) && Array.isArray(newVal)) {
      // Simple array comparison - just show as changed
      diffs.push({ path, old: `[Array: ${oldVal.length}]`, new: `[Array: ${newVal.length}]`, type: "changed" });
    } else {
      diffs.push({ path, old: oldVal, new: newVal, type: "changed" });
    }

    return diffs;
  };

  const diffData = useMemo(() => {
    if (!selectedLog) return [];
    return getDiff(selectedLog.old_values, selectedLog.new_values);
  }, [selectedLog]);

  return (
    <div className="space-y-6">
      {/* Header */}
      <PageHeader
        icon={<ScrollText size={22} />}
        title="Auditoría"
        subtitle="Registro de todas las acciones realizadas en el sistema"
        badge={stats ? stats.total.toLocaleString("es-ES") : undefined}
        actions={
          <>
            <button onClick={handleExportCSV} disabled={logs.length === 0} className="btn-secondary">
              <Download size={16} />
              Exportar CSV
            </button>
            <button onClick={() => refetch()} className="btn-primary">
              <RotateCcw size={16} />
              Actualizar
            </button>
          </>
        }
      />

      {/* Stats Cards */}
      {stats && (
        <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
          <StatCard title="Total registros" value={stats.total} icon={<Database size={20} />} color="bg-primary-50 text-primary-600" />
          <StatCard title="Hoy" value={stats.today} icon={<Clock size={20} />} color="bg-emerald-50 text-emerald-600" />
          <StatCard title="Entidades" value={Object.keys(stats.by_entity).length} icon={<FileText size={20} />} color="bg-violet-50 text-violet-600" />
          <StatCard title="Acciones" value={Object.keys(stats.by_action).length} icon={<ArrowUpDown size={20} />} color="bg-amber-50 text-amber-600" />
        </div>
      )}

      {/* Filters */}
      <div className="bg-white rounded-2xl border border-slate-200/80 shadow-sm">
        <button
          onClick={() => setShowFilters(!showFilters)}
          className="w-full lg:w-auto px-4 py-3 flex items-center justify-between gap-2 hover:bg-slate-50 rounded-t-xl"
        >
          <span className="font-medium text-slate-900 flex items-center gap-2">
            <Filter size={20} />
            Filtros {showFilters ? <ChevronUp size={18} /> : <ChevronDown size={18} />}
          </span>
          {hasActiveFilters && (
            <span className="px-2 py-1 bg-primary-100 text-primary-700 rounded-full text-xs font-medium">
              {Object.values(filters).filter(Boolean).length} activos
            </span>
          )}
        </button>

        {showFilters && (
          <div className="p-4 border-t border-slate-100 space-y-4">
            <div className="flex flex-wrap items-end gap-3">
              <div className="relative flex-1 min-w-[240px]">
                <label className="block text-xs font-medium text-slate-500 mb-1">Buscar</label>
                <Search className="absolute left-3 top-[30px] text-slate-400 w-4 h-4" />
                <input
                  type="text"
                  placeholder="Entidad, usuario, IP…"
                  value={filters.search}
                  onChange={(e) => handleFilterChange("search", e.target.value)}
                  className="w-full h-10 pl-9 pr-3 rounded-xl border border-slate-200 bg-white text-sm text-slate-800 placeholder:text-slate-400 focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
                />
              </div>

              <div className="w-full sm:w-44">
                <label className="block text-xs font-medium text-slate-500 mb-1">Entidad</label>
                <select
                  value={filters.entity_type}
                  onChange={(e) => handleFilterChange("entity_type", e.target.value)}
                  className="w-full h-10 px-3 rounded-xl border border-slate-200 bg-white text-sm text-slate-800 focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
                >
                  <option value="">Todas</option>
                  {entityTypes.map((type) => (
                    <option key={type} value={type}>
                      {type}
                    </option>
                  ))}
                </select>
              </div>

              <div className="w-full sm:w-44">
                <label className="block text-xs font-medium text-slate-500 mb-1">Acción</label>
                <select
                  value={filters.action}
                  onChange={(e) => handleFilterChange("action", e.target.value)}
                  className="w-full h-10 px-3 rounded-xl border border-slate-200 bg-white text-sm text-slate-800 focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
                >
                  <option value="">Todas</option>
                  {actions.map((action) => (
                    <option key={action} value={action}>
                      {actionLabels[action] || action}
                    </option>
                  ))}
                </select>
              </div>

              <div className="w-full sm:w-56">
                <label className="block text-xs font-medium text-slate-500 mb-1">Usuario</label>
                <select
                  value={filters.user_id}
                  onChange={(e) => handleFilterChange("user_id", e.target.value)}
                  className="w-full h-10 px-3 rounded-xl border border-slate-200 bg-white text-sm text-slate-800 focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
                >
                  <option value="">Todos</option>
                  {users.map((user) => (
                    <option key={user.id} value={user.id}>
                      {user.full_name} ({user.username})
                    </option>
                  ))}
                </select>
              </div>

              <div className="w-[calc(50%-0.375rem)] sm:w-40">
                <label className="block text-xs font-medium text-slate-500 mb-1">Desde</label>
                <div className="relative">
                  <Calendar className="absolute left-3 top-1/2 -translate-y-1/2 text-slate-400 w-4 h-4 pointer-events-none" />
                  <input
                    type="date"
                    value={filters.date_from}
                    onChange={(e) => handleFilterChange("date_from", e.target.value)}
                    className="w-full h-10 pl-9 pr-2 rounded-xl border border-slate-200 bg-white text-sm text-slate-800 focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
                  />
                </div>
              </div>

              <div className="w-[calc(50%-0.375rem)] sm:w-40">
                <label className="block text-xs font-medium text-slate-500 mb-1">Hasta</label>
                <div className="relative">
                  <Calendar className="absolute left-3 top-1/2 -translate-y-1/2 text-slate-400 w-4 h-4 pointer-events-none" />
                  <input
                    type="date"
                    value={filters.date_to}
                    onChange={(e) => handleFilterChange("date_to", e.target.value)}
                    className="w-full h-10 pl-9 pr-2 rounded-xl border border-slate-200 bg-white text-sm text-slate-800 focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
                  />
                </div>
              </div>
            </div>

            {hasActiveFilters && (
              <div className="flex flex-wrap items-center justify-between gap-2 pt-4 border-t border-slate-100">
                <span className="text-sm text-slate-500 break-words min-w-0">
                  Filtros aplicados:{" "}
                  {Object.entries(filters)
                    .filter(([, v]) => v)
                    .map(([k, v]) => `${k}: ${v}`)
                    .join(", ")}
                </span>
                <button onClick={clearFilters} className="text-sm text-primary-600 hover:underline">
                  Limpiar todo
                </button>
              </div>
            )}
          </div>
        )}
      </div>

      {/* Table */}
      <div className="bg-white rounded-2xl border border-slate-200/80 shadow-sm overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full">
            <thead>
              <tr className="bg-slate-50 text-left text-xs font-semibold text-slate-500 uppercase tracking-wider">
                <th className="px-4 py-3">Fecha</th>
                <th className="px-4 py-3">Usuario</th>
                <th className="px-4 py-3">Entidad</th>
                <th className="px-4 py-3">Acción</th>
                <th className="px-4 py-3">ID Entidad</th>
                <th className="px-4 py-3">IP</th>
                <th className="px-4 py-3 text-right">Acciones</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {isLoading && logs.length === 0 ? (
                <tr>
                  <td colSpan={7} className="px-4 py-12 text-center">
                    <div className="flex items-center justify-center gap-2">
                      <Loader2 size={24} className="animate-spin text-primary-600" />
                      <span className="text-slate-500">Cargando...</span>
                    </div>
                  </td>
                </tr>
              ) : logs.length === 0 ? (
                <tr>
                  <td colSpan={7} className="px-4 py-12 text-center text-slate-500">
                    No se encontraron registros de auditoría
                  </td>
                </tr>
              ) : (
                logs.map((log) => (
                  <tr key={log.id} className="hover:bg-slate-50 transition-colors">
                    <td className="px-4 py-3 text-sm text-slate-500 font-mono">{formatDate(log.created_at)}</td>
                    <td className="px-4 py-3">
                      <div className="flex items-center gap-2">
                        {log.user ? (
                          <>
                            <div className="w-6 h-6 rounded-full bg-primary-100 flex items-center justify-center text-xs font-medium text-primary-700">
                              {log.user.full_name?.charAt(0).toUpperCase() || log.user.username?.charAt(0).toUpperCase()}
                            </div>
                            <div>
                              <p className="font-medium text-slate-900 text-sm">{log.user.full_name}</p>
                              <p className="text-xs text-slate-500">@{log.user.username} • {log.user.role}</p>
                            </div>
                          </>
                        ) : (
                          <span className="text-slate-500 text-sm">Sistema</span>
                        )}
                      </div>
                    </td>
                    <td className="px-4 py-3">
                      <div className="flex items-center gap-2">
                        {entityIcons[log.entity_type] || <AlertCircle size={14} className="text-slate-400" />}
                        <span className="font-medium text-slate-900">{log.entity_type}</span>
                      </div>
                    </td>
                    <td className="px-4 py-3">
                      <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${actionColors[log.action] || "bg-slate-100 text-slate-700"}`}>
                        {actionLabels[log.action] || log.action}
                      </span>
                    </td>
                    <td className="px-4 py-3 font-mono text-sm text-slate-600 truncate max-w-xs">{log.entity_id}</td>
                    <td className="px-4 py-3 text-sm text-slate-500 font-mono">{log.ip_address || "—"}</td>
                    <td className="px-4 py-3 text-right">
                      <button
                        onClick={() => openDiffModal(log)}
                        className="p-2 text-slate-400 hover:text-primary-600 hover:bg-primary-50 rounded transition-colors"
                        title="Ver cambios (diff)"
                      >
                        <Eye size={18} />
                      </button>
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>

        {/* Pagination */}
        <div className="px-4 py-3 border-t border-slate-100 flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
          <div className="text-sm text-slate-500">
            Mostrando {((page - 1) * pageSize) + 1} a {Math.min(page * pageSize, totalLogs)} de {totalLogs} registros
          </div>
          <div className="flex items-center gap-2">
            <select
              value={pageSize}
              onChange={(e) => { setPageSize(Number(e.target.value)); setPage(1); }}
              className="px-3 py-1.5 border border-slate-200 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-primary-500"
            >
              <option value="20">20 por pág</option>
              <option value="50">50 por pág</option>
              <option value="100">100 por pág</option>
            </select>
            <button
              onClick={() => setPage(page - 1)}
              disabled={page === 1 || isLoading}
              className="p-2 border border-slate-200 rounded-lg hover:bg-slate-50 disabled:opacity-50 disabled:cursor-not-allowed"
            >
              <ChevronLeft size={18} />
            </button>
            <button
              onClick={() => setPage(page + 1)}
              disabled={logs.length < pageSize || isLoading}
              className="p-2 border border-slate-200 rounded-lg hover:bg-slate-50 disabled:opacity-50 disabled:cursor-not-allowed"
            >
              <ChevronRight size={18} />
            </button>
          </div>
        </div>
      </div>

      {/* Diff Modal */}
      {showDiffModal && selectedLog && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/50">
          <div className="bg-white rounded-2xl shadow-xl max-w-4xl w-full max-h-[80vh] flex flex-col">
            <div className="p-6 border-b border-slate-100 flex items-center justify-between">
              <div>
                <h2 className="text-xl font-bold text-slate-900">Diff de Cambios</h2>
                <p className="text-sm text-slate-500 mt-1">
                  {formatDate(selectedLog.created_at)} • {selectedLog.user?.full_name || "Sistema"} •{" "}
                  <span className={`px-2 py-0.5 rounded-full text-xs font-medium ${actionColors[selectedLog.action] || "bg-slate-100 text-slate-700"}`}>
                    {actionLabels[selectedLog.action] || selectedLog.action}
                  </span>{" "}
                  en {selectedLog.entity_type} {selectedLog.entity_id}
                </p>
              </div>
              <button onClick={() => { setShowDiffModal(false); setSelectedLog(null); }} className="p-2 text-slate-400 hover:text-slate-600">
                <XCircle size={24} />
              </button>
            </div>
            <div className="flex-1 overflow-y-auto p-6">
              {diffData.length === 0 ? (
                <div className="text-center py-12 text-slate-500">
                  <CheckCircle size={48} className="mx-auto mb-3 text-green-500" />
                  <p>No hay cambios detectados (valores idénticos)</p>
                </div>
              ) : (
                <div className="space-y-3">
                  {diffData.map((diff, idx) => (
                    <div key={idx} className="border border-slate-200 rounded-lg overflow-hidden">
                      <div className="px-4 py-2 bg-slate-50 border-b border-slate-200 font-mono text-sm text-slate-700">
                        {diff.path}
                      </div>
                      <div className="grid grid-cols-2 gap-0">
                        <div className="p-4 bg-red-50 border-r border-slate-200 min-h-[80px]">
                          <p className="text-xs font-medium text-red-700 mb-2">Anterior (eliminado)</p>
                          <pre className="text-sm font-mono text-red-900 whitespace-pre-wrap max-h-60 overflow-auto">
                            {diff.old === null ? "(nuevo campo)" : JSON.stringify(diff.old, null, 2)}
                          </pre>
                        </div>
                        <div className="p-4 bg-green-50 min-h-[80px]">
                          <p className="text-xs font-medium text-green-700 mb-2">Nuevo (agregado/modificado)</p>
                          <pre className="text-sm font-mono text-green-900 whitespace-pre-wrap max-h-60 overflow-auto">
                            {diff.new === null ? "(campo eliminado)" : JSON.stringify(diff.new, null, 2)}
                          </pre>
                        </div>
                      </div>
                      <div className="px-4 py-1 bg-slate-50 border-t border-slate-200 text-xs text-slate-500">
                        Tipo: {diff.type === "added" ? "➕ Agregado" : diff.type === "removed" ? "🗑️ Eliminado" : "🔄 Modificado"}
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </div>
            <div className="p-4 border-t border-slate-100 flex justify-end">
              <button
                onClick={() => { setShowDiffModal(false); setSelectedLog(null); }}
                className="btn-secondary flex items-center gap-2"
              >
                <XCircle size={18} />
                Cerrar
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

function StatCard({ title, value, icon, color }: { title: string; value: number; icon: React.ReactNode; color: string }) {
  return (
    <div className="bg-white rounded-2xl border border-slate-200/80 shadow-sm p-4">
      <div className="flex items-center justify-between gap-3">
        <div>
          <p className="text-xs font-medium uppercase tracking-wider text-slate-500">{title}</p>
          <p className="text-2xl font-bold text-slate-900 mt-1 tabular-nums">{value.toLocaleString("es-ES")}</p>
        </div>
        <div className={`p-2.5 rounded-xl ${color}`}>{icon}</div>
      </div>
    </div>
  );
}