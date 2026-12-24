import { useEffect, useMemo, useState } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { studyService, patientService, templateService, userService } from "../services/api";
import { StudyResponse, StudyStatus, Modality } from "../types";
import { useAuth } from "../contexts/AuthContext";
import { PageHeader } from "../components/PageHeader";
import {
  Search,
  Filter,
  Plus,
  ChevronDown,
  ChevronUp,
  Eye,
  Edit,
  MoreVertical,
  Clock,
  CheckCircle,
  AlertTriangle,
  FileText,
  Download,
  Upload,
  Calendar,
  Printer,
  ChevronLeft,
  ChevronRight,
  Trash2,
  Loader2,
  CheckSquare,
  Square,
  MinusSquare,
  UserPlus,
  FileSpreadsheet,
  AlertCircle,
  X,
  ArrowUpDown,
  Files,
  UserCheck,
  ListChecks,
} from "lucide-react";
import { format, parseISO, isToday, isYesterday } from "date-fns";
import { es } from "date-fns/locale";
import { toast } from "sonner";
import { useNavigate, useSearchParams } from "react-router-dom";
import { statusConfig, modalityColors, priorityLabels, priorityColors } from "../constants/statusConfig";

export function StudiesPage() {
  const { user } = useAuth();
  const isAdmin = user?.role === "admin";
  const canAssign = user?.role === "admin" || user?.role === "especialista";
  const navigate = useNavigate();
  const queryClient = useQueryClient();
  const [searchParams] = useSearchParams();
  const searchKey = searchParams.toString();
  const isTruthyParam = (value: string | null) => value === "1" || value === "true";
  const [filters, setFilters] = useState(() => ({
    search: searchParams.get("search") || "",
    status: (searchParams.get("status") || "") as StudyStatus | "",
    modality: (searchParams.get("modality") || "") as Modality | "",
    my_studies: isTruthyParam(searchParams.get("my_studies")),
    my_assigned: isTruthyParam(searchParams.get("my_assigned")),
    pending_my_review: isTruthyParam(searchParams.get("pending_my_review")),
    date_from: searchParams.get("date_from") || "",
    date_to: searchParams.get("date_to") || "",
  }));

  // Apply filters received from other screens (e.g. Inicio KPIs)
  useEffect(() => {
    const sp = new URLSearchParams(searchKey);
    setFilters({
      search: sp.get("search") || "",
      status: (sp.get("status") || "") as StudyStatus | "",
      modality: (sp.get("modality") || "") as Modality | "",
      my_studies: isTruthyParam(sp.get("my_studies")),
      my_assigned: isTruthyParam(sp.get("my_assigned")),
      pending_my_review: isTruthyParam(sp.get("pending_my_review")),
      date_from: sp.get("date_from") || "",
      date_to: sp.get("date_to") || "",
    });
    setPage(1);
  }, [searchKey]);
  const [page, setPage] = useState(1);
  const [pageSize, setPageSize] = useState(50); // Aumentado a 50 por defecto
  const [showFilters, setShowFilters] = useState(false);
  const [patients, setPatients] = useState<any[]>([]);
  const [templates, setTemplates] = useState<any[]>([]);
  const [specialists, setSpecialists] = useState<any[]>([]);

  // Bulk actions state
  const [selectedStudies, setSelectedStudies] = useState<string[]>([]);
  const [bulkActionLoading, setBulkActionLoading] = useState(false);
  const [sortMode, setSortMode] = useState<"priority" | "recent">("priority");

  // Reasignación con motivo
  const [reassignIds, setReassignIds] = useState<string[] | null>(null);
  const [reassignUserId, setReassignUserId] = useState("");
  const [reassignReason, setReassignReason] = useState("");

  // Load reference data (patients, templates) once
  const { data: refData } = useQuery({
    queryKey: ["ref-data"],
    queryFn: async () => {
      const [patientsRes, templatesRes, specialistsRes] = await Promise.all([
        patientService.getPatients({ limit: 100 }),
        templateService.getAllTemplates(),
        userService.getSpecialists(),
      ]);
      return {
        patients: patientsRes.items || patientsRes,
        templates: templatesRes.items || templatesRes,
        specialists: specialistsRes || [],
      };
    },
    staleTime: 1000 * 60 * 30, // 30 minutes
  });

  useEffect(() => {
    if (refData) {
      setPatients(refData.patients);
      setTemplates(refData.templates);
      setSpecialists(refData.specialists || []);
    }
  }, [refData]);

  // Load studies with filters
  const { data: studiesData, isLoading, error } = useQuery({
    queryKey: ["studies", page, pageSize, filters],
    queryFn: async () => {
      const res = await studyService.getStudies({
        skip: (page - 1) * pageSize,
        limit: pageSize,
        ...(filters.search && { search: filters.search }),
        ...(filters.status && { status: filters.status }),
        ...(filters.modality && { modality: filters.modality }),
        ...(filters.my_studies && { my_studies: true }),
        ...(filters.my_assigned && { my_assigned: true }),
        ...(filters.pending_my_review && { pending_my_review: true }),
        ...(filters.date_from && { date_from: filters.date_from }),
        ...(filters.date_to && { date_to: filters.date_to }),
      });
      return res;
    },
    placeholderData: (previousData) => previousData, // Keep previous data while fetching
  });

  const rawStudies = studiesData?.items || [];
  const studies = useMemo(() => {
    const list = [...rawStudies];
    if (sortMode === "priority") {
      // Primero los de mayor prioridad y, dentro de cada prioridad, los más antiguos
      list.sort((a: StudyResponse, b: StudyResponse) => {
        if (b.priority !== a.priority) return b.priority - a.priority;
        const da = new Date(a.study_date || a.created_at).getTime();
        const db = new Date(b.study_date || b.created_at).getTime();
        return da - db;
      });
    }
    return list;
  }, [rawStudies, sortMode]);
  const total = studiesData?.total || 0;

  // Mutation for deleting study
  const deleteMutation = useMutation({
    mutationFn: (id: string) => studyService.deleteStudy(id),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["studies"] });
      toast.success("Estudio eliminado");
    },
    onError: () => toast.error("Error eliminando estudio"),
  });

  const formatDate = (dateStr: string | null) => {
    if (!dateStr) return "—";
    try {
      const date = parseISO(dateStr);
      if (isToday(date)) return `Hoy ${format(date, "HH:mm")}`;
      if (isYesterday(date)) return `Ayer ${format(date, "HH:mm")}`;
      return format(date, "dd MMM yyyy HH:mm", { locale: es });
    } catch {
      return dateStr;
    }
  };

  const handleFilterChange = (key: string, value: any) => {
    setFilters((prev) => ({ ...prev, [key]: value }));
    setPage(1);
  };

  const clearFilters = () => {
    setFilters({ search: "", status: "", modality: "", my_studies: false, my_assigned: false, pending_my_review: false, date_from: "", date_to: "" });
    setPage(1);
  };

  const hasActiveFilters = filters.search || filters.status || filters.modality || filters.my_studies || filters.my_assigned || filters.pending_my_review || filters.date_from || filters.date_to;

  // Selection handlers
  const handleSelectAll = (checked: boolean) => {
    if (checked) {
      setSelectedStudies(studies.map((s: StudyResponse) => s.id));
    } else {
      setSelectedStudies([]);
    }
  };

  const handleSelectStudy = (id: string, checked: boolean) => {
    setSelectedStudies((prev) =>
      checked ? [...prev, id] : prev.filter((s: string) => s !== id)
    );
  };

  const isSelected = (id: string) => selectedStudies.includes(id);
  const allSelected = studies.length > 0 && studies.every((s: StudyResponse) => selectedStudies.includes(s.id));
  const someSelected = studies.some((s: StudyResponse) => selectedStudies.includes(s.id)) && !allSelected;

  // Bulk action functions
  const handleBulkStatusChange = async (newStatus: StudyStatus) => {
    if (selectedStudies.length === 0) return;
    setBulkActionLoading(true);
    try {
      for (const id of selectedStudies) {
        await studyService.updateStudy(id, { status: newStatus });
      }
      toast.success(`${selectedStudies.length} estudios actualizados a ${newStatus}`);
      queryClient.invalidateQueries({ queryKey: ["studies"] });
      setSelectedStudies([]);
    } catch (error) {
      toast.error("Error actualizando estudios");
    } finally {
      setBulkActionLoading(false);
    }
  };

  const openReassign = (ids: string[]) => {
    if (ids.length === 0) return;
    setReassignIds(ids);
    setReassignUserId("");
    setReassignReason("");
  };

  const handleReassignSubmit = async () => {
    if (!reassignIds || reassignIds.length === 0) return;
    if (!reassignUserId) {
      toast.error("Seleccione un especialista");
      return;
    }
    if (!reassignReason.trim()) {
      toast.error("Indique el motivo de la reasignación");
      return;
    }
    setBulkActionLoading(true);
    try {
      for (const id of reassignIds) {
        await studyService.assignStudy(id, reassignUserId, reassignReason.trim());
      }
      toast.success(`${reassignIds.length} ${reassignIds.length === 1 ? "estudio asignado" : "estudios asignados"}`);
      queryClient.invalidateQueries({ queryKey: ["studies"] });
      setSelectedStudies([]);
      setReassignIds(null);
    } catch (error: any) {
      toast.error(error.response?.data?.detail || "Error asignando estudios");
    } finally {
      setBulkActionLoading(false);
    }
  };

  const handleBulkPdf = async () => {
    if (selectedStudies.length === 0) return;
    setBulkActionLoading(true);
    try {
      const response = await studyService.bulkDownloadPdfs(selectedStudies);
      const blob = response.data;
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = `informes-${format(new Date(), "yyyyMMdd-HHmm")}.zip`;
      a.click();
      window.URL.revokeObjectURL(url);
      toast.success("PDF masivo generado");
    } catch (error: any) {
      let detail = "Error generando PDF masivo";
      try {
        const data = error.response?.data;
        if (data instanceof Blob) detail = JSON.parse(await data.text()).detail || detail;
        else if (data?.detail) detail = data.detail;
      } catch {}
      toast.error(detail);
    } finally {
      setBulkActionLoading(false);
    }
  };

  const handleBulkDelete = async () => {
    if (selectedStudies.length === 0) return;
    if (!confirm(`¿Eliminar ${selectedStudies.length} estudios? Esta acción no se puede deshacer.`)) return;
    setBulkActionLoading(true);
    try {
      for (const id of selectedStudies) {
        await studyService.deleteStudy(id);
      }
      toast.success(`${selectedStudies.length} estudios eliminados`);
      queryClient.invalidateQueries({ queryKey: ["studies"] });
      setSelectedStudies([]);
    } catch (error) {
      toast.error("Error eliminando estudios");
    } finally {
      setBulkActionLoading(false);
    }
  };

  const handleExportCSV = () => {
    const selected = selectedStudies.length > 0
      ? studies.filter((s: StudyResponse) => selectedStudies.includes(s.id))
      : studies;
    if (selected.length === 0) {
      toast.error("No hay estudios para exportar");
      return;
    }
    const headers = ["Acceso", "Paciente", "Modalidad", "Descripción", "Médico Ref.", "Estado", "Prioridad", "Fecha estudio"];
    const rows = selected.map((s: StudyResponse) => [
      s.accession_number,
      s.patient ? `${s.patient.last_name}, ${s.patient.first_name}` : "—",
      s.modality,
      s.study_description || "—",
      s.referring_physician || "—",
      statusConfig[s.status]?.label || s.status,
      priorityLabels[s.priority as keyof typeof priorityLabels] || "Normal",
      formatDate(s.study_date),
    ]);
    const escapeCell = (value: string) => `"${String(value ?? "").replace(/"/g, '""')}"`;
    const csv = [headers.map(escapeCell).join(","), ...rows.map((r: string[]) => r.map(escapeCell).join(","))].join("\n");
    const blob = new Blob(["\uFEFF" + csv], { type: "text/csv;charset=utf-8;" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `estudios-${format(new Date(), "yyyyMMdd")}.csv`;
    a.click();
    URL.revokeObjectURL(url);
    toast.success(`${selected.length} estudios exportados a CSV`);
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <PageHeader
        icon={<FileText size={22} />}
        title="Estudios"
        subtitle="Gestión de estudios radiológicos · cola de trabajo, revisión y aprobación"
        badge={!isLoading ? total.toLocaleString("es-ES") : undefined}
        actions={
          <>
            <button type="button" onClick={handleExportCSV} className="btn-secondary" title="Exportar los estudios mostrados en esta página (o solo los seleccionados) a CSV">
              <FileSpreadsheet size={17} />
              Exportar CSV
            </button>
            <button type="button" onClick={() => navigate("/studies/new")} className="btn-primary">
              <Plus size={18} />
              Nuevo estudio
            </button>
          </>
        }
      />

      {/* Filters */}
      <div className="bg-white rounded-2xl border border-slate-200/80 shadow-sm">
        <div className="p-4 space-y-4">
          {/* Row 1: search + selects + dates */}
          <div className="flex flex-wrap items-end gap-3">
            <div className="relative flex-1 min-w-[240px]">
              <label className="block text-xs font-medium text-slate-500 mb-1">Buscar</label>
              <Search className="absolute left-3 top-[30px] text-slate-400 w-4 h-4" />
              <input
                type="text"
                placeholder="Acceso, paciente, descripción…"
                value={filters.search}
                onChange={(e) => handleFilterChange("search", e.target.value)}
                className="w-full h-10 pl-9 pr-9 rounded-xl border border-slate-200 bg-white text-sm text-slate-800 placeholder:text-slate-400 focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
              />
              {filters.search && (
                <button
                  type="button"
                  onClick={() => handleFilterChange("search", "")}
                  className="absolute right-2.5 top-[26px] p-1 text-slate-400 hover:text-slate-700"
                  aria-label="Limpiar búsqueda"
                >
                  <X size={15} />
                </button>
              )}
            </div>

            <div className="w-full sm:w-44">
              <label className="block text-xs font-medium text-slate-500 mb-1">Estado</label>
              <select
                value={filters.status}
                onChange={(e) => handleFilterChange("status", e.target.value)}
                className="w-full h-10 px-3 rounded-xl border border-slate-200 bg-white text-sm text-slate-800 focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
              >
                <option value="">Todos los estados</option>
                <option value="recibido">Recibido</option>
                <option value="revisado">Revisado</option>
                <option value="aprobado">Aprobado</option>
              </select>
            </div>

            <div className="w-full sm:w-44">
              <label className="block text-xs font-medium text-slate-500 mb-1">Modalidad</label>
              <select
                value={filters.modality}
                onChange={(e) => handleFilterChange("modality", e.target.value)}
                className="w-full h-10 px-3 rounded-xl border border-slate-200 bg-white text-sm text-slate-800 focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
              >
                <option value="">Todas las modalidades</option>
                <option value="CT">CT · Tomografía</option>
                <option value="MR">MR · Resonancia</option>
                <option value="CR">CR · Radiografía computada</option>
                <option value="DX">DX · Radiografía digital</option>
                <option value="MG">MG · Mamografía</option>
                <option value="US">US · Ultrasonido</option>
                <option value="XA">XA · Angiografía</option>
                <option value="RF">RF · Fluoroscopia</option>
                <option value="NM">NM · Medicina nuclear</option>
                <option value="PT">PT · Tomografía por emisión</option>
              </select>
            </div>

            <div>
              <label className="block text-xs font-medium text-slate-500 mb-1">Desde</label>
              <div className="relative">
                <Calendar className="absolute left-3 top-1/2 -translate-y-1/2 text-slate-400 w-4 h-4 pointer-events-none" />
                <input
                  type="date"
                  value={filters.date_from}
                  onChange={(e) => handleFilterChange("date_from", e.target.value)}
                  autoComplete="off"
                  className="h-10 pl-9 pr-3 rounded-xl border border-slate-200 bg-white text-sm text-slate-800 focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
                />
              </div>
            </div>

            <div>
              <label className="block text-xs font-medium text-slate-500 mb-1">Hasta</label>
              <div className="relative">
                <Calendar className="absolute left-3 top-1/2 -translate-y-1/2 text-slate-400 w-4 h-4 pointer-events-none" />
                <input
                  type="date"
                  value={filters.date_to}
                  onChange={(e) => handleFilterChange("date_to", e.target.value)}
                  autoComplete="off"
                  className="h-10 pl-9 pr-3 rounded-xl border border-slate-200 bg-white text-sm text-slate-800 focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
                />
              </div>
            </div>
          </div>

          {/* Row 2: quick toggles + page size + clear */}
          <div className="flex flex-wrap items-center gap-2">
            <button
              type="button"
              onClick={() => {
                setFilters((prev) => ({
                  ...prev,
                  my_assigned: true,
                  my_studies: false,
                  pending_my_review: false,
                }));
                setPage(1);
              }}
              className={`inline-flex items-center gap-1.5 h-9 rounded-full px-3.5 text-xs font-semibold border transition-colors ${
                filters.my_assigned && !filters.my_studies && !filters.pending_my_review
                  ? "bg-primary-600 border-primary-600 text-white shadow-sm"
                  : "bg-primary-50 border-primary-200 text-primary-700 hover:bg-primary-100"
              }`}
              title="Mi cola personal: estudios asignados a mí"
            >
              <ListChecks size={14} />
              Mi cola
            </button>
            {[
              { key: "my_studies" as const, label: "Solo mis estudios" },
              { key: "my_assigned" as const, label: "Asignados a mí" },
              { key: "pending_my_review" as const, label: "Pendientes de aprobación" },
            ].map((toggle) => {
              const active = Boolean(filters[toggle.key]);
              return (
                <button
                  key={toggle.key}
                  type="button"
                  onClick={() => handleFilterChange(toggle.key, !active)}
                  aria-pressed={active}
                  className={`inline-flex items-center gap-1.5 h-9 rounded-full px-3.5 text-xs font-medium border transition-colors ${
                    active
                      ? "bg-primary-50 border-primary-300 text-primary-700"
                      : "bg-white border-slate-200 text-slate-600 hover:bg-slate-50 hover:text-slate-900"
                  }`}
                >
                  {active ? <CheckSquare size={14} /> : <Square size={14} />}
                  {toggle.label}
                </button>
              );
            })}

            <div className="flex-1" />

            {hasActiveFilters && (
              <button
                type="button"
                onClick={clearFilters}
                className="inline-flex items-center gap-1.5 h-9 rounded-full px-3.5 text-xs font-medium text-slate-600 border border-slate-200 hover:bg-slate-50 hover:text-slate-900"
              >
                <X size={14} />
                Limpiar filtros
              </button>
            )}

            <div className="flex items-center gap-2">
              <ArrowUpDown size={14} className="text-slate-400" />
              <select
                value={sortMode}
                onChange={(e) => setSortMode(e.target.value as "priority" | "recent")}
                aria-label="Ordenar estudios"
                className="h-9 px-2.5 rounded-xl border border-slate-200 bg-white text-sm text-slate-700 focus:outline-none focus:ring-2 focus:ring-primary-500"
              >
                <option value="priority">Prioridad y antigüedad</option>
                <option value="recent">Más recientes primero</option>
              </select>
            </div>

            <div className="flex items-center gap-2">
              <span className="text-xs text-slate-500 whitespace-nowrap">Por página</span>
              <select
                value={pageSize}
                onChange={(e) => {
                  setPageSize(Number(e.target.value));
                  setPage(1);
                }}
                className="h-9 px-2.5 rounded-xl border border-slate-200 bg-white text-sm text-slate-700 focus:outline-none focus:ring-2 focus:ring-primary-500"
              >
                <option value="20">20</option>
                <option value="50">50</option>
                <option value="100">100</option>
              </select>
            </div>
          </div>

          {/* Active filters summary */}
          {hasActiveFilters && (
            <div className="flex items-center gap-2 flex-wrap pt-1 border-t border-slate-100">
              <span className="text-xs text-slate-500 pt-2">Filtros activos:</span>
              {filters.search && (
                <span className="mt-2 px-2.5 py-1 bg-slate-100 text-slate-700 rounded-full text-xs">
                  Búsqueda: “{filters.search}”
                </span>
              )}
              {filters.status && (
                <span className="mt-2 px-2.5 py-1 bg-sky-50 text-sky-700 rounded-full text-xs capitalize">
                  Estado: {filters.status}
                </span>
              )}
              {filters.modality && (
                <span className="mt-2 px-2.5 py-1 bg-indigo-50 text-indigo-700 rounded-full text-xs">
                  Modalidad: {filters.modality}
                </span>
              )}
              {filters.my_studies && (
                <span className="mt-2 px-2.5 py-1 bg-emerald-50 text-emerald-700 rounded-full text-xs">
                  Solo mis estudios
                </span>
              )}
              {filters.my_assigned && (
                <span className="mt-2 px-2.5 py-1 bg-emerald-50 text-emerald-700 rounded-full text-xs">
                  Asignados a mí
                </span>
              )}
              {filters.pending_my_review && (
                <span className="mt-2 px-2.5 py-1 bg-amber-50 text-amber-700 rounded-full text-xs">
                  Pendientes de aprobación
                </span>
              )}
              {filters.date_from && (
                <span className="mt-2 px-2.5 py-1 bg-blue-50 text-blue-700 rounded-full text-xs">
                  Desde: {format(parseISO(filters.date_from), "dd/MM/yyyy", { locale: es })}
                </span>
              )}
              {filters.date_to && (
                <span className="mt-2 px-2.5 py-1 bg-green-50 text-green-700 rounded-full text-xs">
                  Hasta: {format(parseISO(filters.date_to), "dd/MM/yyyy", { locale: es })}
                </span>
              )}
            </div>
          )}
        </div>
      </div>

      {/* Table */}
      <div className="bg-white rounded-2xl border border-slate-200/80 shadow-sm overflow-hidden">
      {/* Bulk Actions Toolbar */}
      {selectedStudies.length > 0 && (
        <div className="px-4 py-3 bg-amber-50 border-b border-amber-200 flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3">
          <div className="flex flex-wrap items-center gap-2 text-sm">
            <span className="font-medium text-amber-800 mr-1">
              {selectedStudies.length} {selectedStudies.length === 1 ? "estudio seleccionado" : "estudios seleccionados"}
            </span>
            {isAdmin && (
              <select
                value=""
                onChange={(e) => handleBulkStatusChange(e.target.value as StudyStatus)}
                disabled={bulkActionLoading}
                className="px-3 py-1.5 border border-amber-300 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-amber-500"
              >
                <option value="">Cambiar estado a...</option>
                <option value="recibido">Recibido</option>
                <option value="revisado">Revisado</option>
                <option value="aprobado">Aprobado</option>
              </select>
            )}
            {canAssign && (
              <button
                type="button"
                onClick={() => openReassign(selectedStudies)}
                disabled={bulkActionLoading}
                className="inline-flex items-center gap-1.5 px-3 py-1.5 border border-amber-300 rounded-lg text-sm bg-white hover:bg-amber-50 text-slate-700"
              >
                <UserCheck size={15} />
                Asignar / reasignar
              </button>
            )}
            <button
              type="button"
              onClick={handleBulkPdf}
              disabled={bulkActionLoading}
              className="inline-flex items-center gap-1.5 px-3 py-1.5 border border-amber-300 rounded-lg text-sm bg-white hover:bg-amber-50 text-slate-700"
              title="Generar un ZIP con los PDFs de los estudios aprobados seleccionados"
            >
              <Files size={15} />
              PDF masivo
            </button>
            <button
              type="button"
              onClick={handleExportCSV}
              disabled={bulkActionLoading}
              className="inline-flex items-center gap-1.5 px-3 py-1.5 border border-amber-300 rounded-lg text-sm bg-white hover:bg-amber-50 text-slate-700"
            >
              <FileSpreadsheet size={15} />
              Exportar CSV
            </button>
          </div>
          {isAdmin && (
            <button
              onClick={handleBulkDelete}
              disabled={bulkActionLoading}
              className="btn-secondary text-red-600 hover:bg-red-50 flex items-center gap-1 text-sm"
            >
              <Trash2 size={14} />
              Eliminar
            </button>
          )}
        </div>
      )}

      <div className="overflow-x-auto">
        <table className="w-full">
          <thead>
            <tr className="bg-slate-50 text-left text-xs font-semibold text-slate-500 uppercase tracking-wider">
              <th className="px-4 py-3 w-12">
                {studies.length > 0 && (
                  <input
                    type="checkbox"
                    checked={allSelected}
                    onChange={(e) => handleSelectAll(e.target.checked)}
                    className="w-4 h-4 text-primary-600 border-slate-300 rounded focus:ring-primary-500"
                    aria-label="Seleccionar todo"
                  />
                )}
              </th>
              <th className="px-4 py-3">Acceso</th>
              <th className="px-4 py-3">Paciente</th>
              <th className="px-4 py-3">Modalidad</th>
              <th className="px-4 py-3">Descripción</th>
              <th className="px-4 py-3">Médico Ref.</th>
              <th className="px-4 py-3">Estado</th>
              <th className="px-4 py-3">Asignado</th>
              <th className="px-4 py-3">Prioridad</th>
              <th className="px-4 py-3">Fecha estudio</th>
              <th className="px-4 py-3 text-right">Acciones</th>
            </tr>
          </thead>
            <tbody className="divide-y divide-slate-100">
              {isLoading ? (
                <tr>
                  <td colSpan={11} className="px-4 py-12 text-center">
                    <div className="flex items-center justify-center gap-2">
                      <div className="animate-spin rounded-full h-6 w-6 border-2 border-primary-500 border-t-transparent" />
                      <span className="text-slate-500">Cargando...</span>
                    </div>
                  </td>
                </tr>
              ) : studies.length === 0 ? (
                <tr>
                  <td colSpan={11} className="px-4 py-12 text-center text-slate-500">
                    No se encontraron estudios
                  </td>
                </tr>
              ) : (
                studies.map((study: StudyResponse) => {
                  const status = statusConfig[study.status];
                  const modalityColor = modalityColors[study.modality] || "bg-slate-100 text-slate-700";
                  return (
                    <tr key={study.id} className="hover:bg-slate-50 transition-colors">
                      <td className="px-4 py-3 w-12">
                        <input
                          type="checkbox"
                          checked={isSelected(study.id)}
                          onChange={(e) => handleSelectStudy(study.id, e.target.checked)}
                          className="w-4 h-4 text-primary-600 border-slate-300 rounded focus:ring-primary-500"
                        />
                      </td>
                      <td className="px-4 py-3 font-mono text-sm text-slate-900">{study.accession_number}</td>
                      <td className="px-4 py-3">
                        <div className="font-medium text-slate-900">
                          {study.patient ? `${study.patient.last_name}, ${study.patient.first_name}` : "—"}
                        </div>
                        <div className="text-xs text-slate-500">{study.patient?.mrn || study.patient?.ci || "—"}</div>
                      </td>
                      <td className="px-4 py-3">
                        <span className={`px-2 py-0.5 rounded-full text-xs font-medium ${modalityColor}`}>
                          {study.modality}
                        </span>
                      </td>
                      <td className="px-4 py-3 text-slate-600 truncate max-w-xs">{study.study_description || "—"}</td>
                      <td className="px-4 py-3 text-slate-600 truncate max-w-xs">{study.referring_physician || "—"}</td>
                      <td className="px-4 py-3">
                        <span className={`inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-xs font-medium ${status.color}`}>
                          {status.icon}
                          {status.label}
                        </span>
                      </td>
                      <td className="px-4 py-3 text-sm text-slate-600">
                        {study.assignee?.full_name || "—"}
                      </td>
                      <td className="px-4 py-3">
                        <span className={`px-2 py-0.5 rounded-full text-xs font-medium ${priorityColors[study.priority as keyof typeof priorityColors] || "bg-slate-100 text-slate-700"}`}>
                          {priorityLabels[study.priority as keyof typeof priorityLabels] || "Normal"}
                        </span>
                      </td>
                      <td className="px-4 py-3 text-sm text-slate-500">{formatDate(study.study_date)}</td>
                      <td className="px-4 py-3 text-right">
                        <div className="flex items-center justify-end gap-1">
                          <button
                            onClick={() => navigate(`/studies/${study.id}`)}
                            className="p-1.5 text-slate-400 hover:text-primary-600 hover:bg-primary-50 rounded"
                            title="Ver / Editar"
                          >
                            <Eye size={16} />
                          </button>
                          <button
                            onClick={async (e) => {
                              e.stopPropagation();
                              try {
                                const blob = await studyService.downloadPdf(study.id, false);
                                const url = window.URL.createObjectURL(blob);
                                window.open(url, '_blank');
                              } catch (error: any) {
                                toast.error(error.response?.data?.detail || "Error abriendo PDF para imprimir");
                              }
                            }}
                            disabled={study.status !== "aprobado"}
                            className={`p-1.5 rounded ${
                              study.status === "aprobado"
                                ? "text-slate-400 hover:text-blue-600 hover:bg-blue-50"
                                : "text-slate-300 cursor-not-allowed"
                            }`}
                            title={study.status === "aprobado" ? "Imprimir / Ver PDF" : "Disponible solo para estudios aprobados"}
                          >
                            <Printer size={16} />
                          </button>
                          <button
                            onClick={async (e) => {
                              e.stopPropagation();
                              try {
                                const blob = await studyService.downloadPdf(study.id, true);
                                const url = window.URL.createObjectURL(blob);
                                const a = document.createElement('a');
                                a.href = url;
                                a.download = `informe-${study.accession_number}.pdf`;
                                a.click();
                                window.URL.revokeObjectURL(url);
                              } catch (error: any) {
                                if (error.response?.status === 403) {
                                  toast.error(error.response?.data?.detail || "Solo los estudios aprobados pueden descargarse.");
                                } else {
                                  toast.error("Error descargando PDF");
                                }
                              }
                            }}
                            disabled={study.status !== "aprobado"}
                            className={`p-1.5 rounded ${
                              study.status === "aprobado"
                                ? "text-slate-400 hover:text-green-600 hover:bg-green-50"
                                : "text-slate-300 cursor-not-allowed"
                            }`}
                            title={study.status === "aprobado" ? "Descargar PDF" : "Disponible solo para estudios aprobados"}
                          >
                            <Download size={16} />
                          </button>
                          {canAssign && (
                            <button
                              onClick={(e) => {
                                e.stopPropagation();
                                openReassign([study.id]);
                              }}
                              className="p-1.5 text-slate-400 hover:text-indigo-600 hover:bg-indigo-50 rounded"
                              title="Asignar / reasignar"
                            >
                              <UserCheck size={16} />
                            </button>
                          )}
                          {isAdmin && (
                            <button
                              onClick={() => {
                                if (confirm(`¿Eliminar el estudio ${study.accession_number}? Esta acción no se puede deshacer.`)) {
                                  deleteMutation.mutate(study.id);
                                }
                              }}
                              disabled={deleteMutation.isPending}
                              className="p-1.5 text-slate-400 hover:text-red-600 hover:bg-red-50 rounded"
                              title="Eliminar"
                            >
                              {deleteMutation.isPending ? <Loader2 size={16} className="animate-spin" /> : <Trash2 size={16} />}
                            </button>
                          )}
                        </div>
                      </td>
                    </tr>
                  );
                })
              )}
            </tbody>
          </table>
        </div>

        {/* Pagination */}
        {total > pageSize && (
          <div className="px-4 py-3 border-t border-slate-100 flex items-center justify-between">
            <p className="text-sm text-slate-500">
              Mostrando {Math.min((page - 1) * pageSize + 1, total)} - {Math.min(page * pageSize, total)} de {total}
            </p>
            <div className="flex gap-2">
              <button
                onClick={() => setPage((p) => Math.max(1, p - 1))}
                disabled={page === 1}
                className="p-2 border border-slate-200 rounded-lg hover:bg-slate-50 disabled:opacity-50 disabled:cursor-not-allowed"
              >
                <ChevronLeft size={18} />
              </button>
              <button
                onClick={() => setPage((p) => Math.min(Math.ceil(total / pageSize), p + 1))}
                disabled={page === Math.ceil(total / pageSize)}
                className="p-2 border border-slate-200 rounded-lg hover:bg-slate-50 disabled:opacity-50 disabled:cursor-not-allowed"
              >
                <ChevronRight size={18} />
              </button>
            </div>
          </div>
        )}
      </div>

      {/* Modal reasignación con motivo */}
      {reassignIds && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-900/50 backdrop-blur-sm">
          <div className="bg-white rounded-2xl shadow-xl border border-slate-200/80 max-w-md w-full">
            <div className="p-5 border-b border-slate-100 flex items-center justify-between">
              <div>
                <h3 className="text-lg font-semibold text-slate-900">Asignar / reasignar estudio</h3>
                <p className="text-xs text-slate-500 mt-0.5">
                  {reassignIds.length} {reassignIds.length === 1 ? "estudio" : "estudios"} · se registrará en auditoría
                </p>
              </div>
              <button
                type="button"
                onClick={() => setReassignIds(null)}
                className="p-2 text-slate-400 hover:text-slate-600 rounded-lg"
                aria-label="Cerrar"
              >
                <X size={18} />
              </button>
            </div>
            <div className="p-5 space-y-4">
              <div>
                <label className="block text-sm font-medium text-slate-700 mb-1">Asignar a *</label>
                <select
                  value={reassignUserId}
                  onChange={(e) => setReassignUserId(e.target.value)}
                  className="w-full h-10 px-3 rounded-xl border border-slate-200 bg-white text-sm text-slate-800 focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
                >
                  <option value="">Seleccionar especialista...</option>
                  {specialists.map((sp: any) => (
                    <option key={sp.id} value={sp.id}>{sp.full_name} ({sp.username})</option>
                  ))}
                </select>
              </div>
              <div>
                <label className="block text-sm font-medium text-slate-700 mb-1">Motivo de la reasignación *</label>
                <textarea
                  value={reassignReason}
                  onChange={(e) => setReassignReason(e.target.value)}
                  rows={3}
                  placeholder="Ej.: sobrecarga de guardia, subespecialidad, corrección de asignación…"
                  className="w-full px-3 py-2 rounded-xl border border-slate-200 bg-white text-sm text-slate-800 placeholder:text-slate-400 focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-primary-500 resize-y"
                />
              </div>
            </div>
            <div className="p-5 pt-0 flex justify-end gap-2">
              <button type="button" onClick={() => setReassignIds(null)} className="btn-secondary">Cancelar</button>
              <button
                type="button"
                onClick={handleReassignSubmit}
                disabled={bulkActionLoading}
                className="btn-primary"
              >
                {bulkActionLoading ? <Loader2 size={16} className="animate-spin" /> : <UserCheck size={16} />}
                Asignar
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}