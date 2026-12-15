import { useEffect, useState } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { studyService, patientService, templateService } from "../services/api";
import { StudyResponse, StudyStatus, Modality } from "../types";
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
} from "lucide-react";
import { format, parseISO, isToday, isYesterday } from "date-fns";
import { es } from "date-fns/locale";
import { toast } from "sonner";
import { useNavigate } from "react-router-dom";
import { statusConfig, modalityColors, priorityLabels, priorityColors } from "../constants/statusConfig";

export function StudiesPage() {
  const navigate = useNavigate();
  const queryClient = useQueryClient();
  const [filters, setFilters] = useState({
    search: "",
    status: "" as StudyStatus | "",
    modality: "" as Modality | "",
    my_studies: false,
    date_from: "",
    date_to: "",
  });
  const [page, setPage] = useState(1);
  const pageSize = 20;
  const [showFilters, setShowFilters] = useState(false);
  const [patients, setPatients] = useState<any[]>([]);
  const [templates, setTemplates] = useState<any[]>([]);

  // Load reference data (patients, templates) once
  const { data: refData } = useQuery({
    queryKey: ["ref-data"],
    queryFn: async () => {
      const [patientsRes, templatesRes] = await Promise.all([
        patientService.getPatients({ limit: 100 }),
        templateService.getTemplates({ limit: 100 }),
      ]);
      return {
        patients: patientsRes.items || patientsRes,
        templates: templatesRes.items || templatesRes,
      };
    },
    staleTime: 1000 * 60 * 30, // 30 minutes
  });

  useEffect(() => {
    if (refData) {
      setPatients(refData.patients);
      setTemplates(refData.templates);
    }
  }, [refData]);

  // Load studies with filters
  const { data: studiesData, isLoading, error } = useQuery({
    queryKey: ["studies", page, filters],
    queryFn: async () => {
      const res = await studyService.getStudies({
        skip: (page - 1) * pageSize,
        limit: pageSize,
        ...(filters.search && { search: filters.search }),
        ...(filters.status && { status: filters.status }),
        ...(filters.modality && { modality: filters.modality }),
        ...(filters.my_studies && { my_studies: true }),
        ...(filters.date_from && { date_from: filters.date_from }),
        ...(filters.date_to && { date_to: filters.date_to }),
      });
      return res;
    },
    placeholderData: (previousData) => previousData, // Keep previous data while fetching
  });

  const studies = studiesData?.items || [];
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
    setFilters({ search: "", status: "", modality: "", my_studies: false, date_from: "", date_to: "" });
    setPage(1);
  };

  const hasActiveFilters = filters.search || filters.status || filters.modality || filters.my_studies || filters.date_from || filters.date_to;

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Estudios</h1>
          <p className="text-gray-500 mt-1">Gestión de estudios radiológicos</p>
        </div>
        <div className="flex gap-2">
          <button
            onClick={() => navigate("/studies/new")}
            className="btn-primary flex items-center gap-2"
          >
            <Plus size={18} />
            Nuevo Estudio
          </button>
        </div>
      </div>

      {/* Filters */}
      <div className="bg-white rounded-xl border border-gray-100 shadow-sm p-4">
        <div className="flex flex-col sm:flex-row gap-4">
          <div className="relative flex-1">
            <Search className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400 w-4 h-4" />
            <input
              type="text"
              placeholder="Buscar por acceso, paciente, descripción..."
              value={filters.search}
              onChange={(e) => handleFilterChange("search", e.target.value)}
              className="w-full pl-10 pr-4 py-2 border border-gray-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
            />
          </div>

          <select
            value={filters.status}
            onChange={(e) => handleFilterChange("status", e.target.value)}
            className="px-4 py-2 border border-gray-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500 w-full sm:w-40"
          >
            <option value="">Todos los estados</option>
            <option value="borrador">Borrador</option>
            <option value="dictado">Dictado</option>
            <option value="en_revision">En revisión</option>
            <option value="firmado">Firmado</option>
            <option value="entregado">Entregado</option>
          </select>

          <select
            value={filters.modality}
            onChange={(e) => handleFilterChange("modality", e.target.value)}
            className="px-4 py-2 border border-gray-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500 w-full sm:w-40"
          >
            <option value="">Todas las modalidades</option>
            <option value="CT">CT</option>
            <option value="MR">MR</option>
            <option value="CR">CR</option>
            <option value="DX">DX</option>
            <option value="MG">MG</option>
            <option value="US">US</option>
            <option value="XA">XA</option>
            <option value="RF">RF</option>
            <option value="NM">NM</option>
            <option value="PT">PT</option>
          </select>

          <label className="flex items-center gap-2 px-4 py-2 border border-gray-200 rounded-lg cursor-pointer">
            <input
              type="checkbox"
              checked={filters.my_studies}
              onChange={(e) => handleFilterChange("my_studies", e.target.checked)}
              className="rounded border-gray-300 text-primary-600 focus:ring-primary-500"
            />
            <span className="text-sm text-gray-700">Solo mis estudios</span>
          </label>

          <div className="flex items-center gap-2">
            <label className="flex items-center gap-1 text-sm text-gray-700">
              <Calendar size={16} className="text-gray-400" />
              <span>Desde</span>
            </label>
            <input
              type="date"
              value={filters.date_from}
              onChange={(e) => handleFilterChange("date_from", e.target.value)}
              autoComplete="off"
              className="px-3 py-2 border border-gray-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500 text-sm"
            />
          </div>

          <div className="flex items-center gap-2">
            <label className="flex items-center gap-1 text-sm text-gray-700">
              <Calendar size={16} className="text-gray-400" />
              <span>Hasta</span>
            </label>
            <input
              type="date"
              value={filters.date_to}
              onChange={(e) => handleFilterChange("date_to", e.target.value)}
              autoComplete="off"
              className="px-3 py-2 border border-gray-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500 text-sm"
            />
          </div>

          {hasActiveFilters && (
            <button
              onClick={clearFilters}
              className="px-4 py-2 text-gray-600 hover:text-gray-900 text-sm font-medium"
            >
              Limpiar filtros
            </button>
          )}
        </div>
      </div>

      {/* Table */}
      <div className="bg-white rounded-xl border border-gray-100 shadow-sm overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full">
            <thead>
              <tr className="bg-gray-50 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                <th className="px-4 py-3">Acceso</th>
                <th className="px-4 py-3">Paciente</th>
                <th className="px-4 py-3">Modalidad</th>
                <th className="px-4 py-3">Descripción</th>
                <th className="px-4 py-3">Médico Ref.</th>
                <th className="px-4 py-3">Estado</th>
                <th className="px-4 py-3">Prioridad</th>
                <th className="px-4 py-3">Fecha estudio</th>
                <th className="px-4 py-3 text-right">Acciones</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-100">
              {isLoading ? (
                <tr>
                  <td colSpan={9} className="px-4 py-12 text-center">
                    <div className="flex items-center justify-center gap-2">
                      <div className="animate-spin rounded-full h-6 w-6 border-2 border-primary-500 border-t-transparent" />
                      <span className="text-gray-500">Cargando...</span>
                    </div>
                  </td>
                </tr>
              ) : studies.length === 0 ? (
                <tr>
                  <td colSpan={9} className="px-4 py-12 text-center text-gray-500">
                    No se encontraron estudios
                  </td>
                </tr>
              ) : (
                studies.map((study: StudyResponse) => {
                  const status = statusConfig[study.status];
                  const modalityColor = modalityColors[study.modality] || "bg-gray-100 text-gray-700";
                  return (
                    <tr key={study.id} className="hover:bg-gray-50 transition-colors">
                      <td className="px-4 py-3 font-mono text-sm text-gray-900">{study.accession_number}</td>
                      <td className="px-4 py-3">
                        <div className="font-medium text-gray-900">
                          {study.patient ? `${study.patient.last_name}, ${study.patient.first_name}` : "—"}
                        </div>
                        <div className="text-xs text-gray-500">{study.patient?.mrn || study.patient?.ci || "—"}</div>
                      </td>
                      <td className="px-4 py-3">
                        <span className={`px-2 py-0.5 rounded-full text-xs font-medium ${modalityColor}`}>
                          {study.modality}
                        </span>
                      </td>
                      <td className="px-4 py-3 text-gray-600 truncate max-w-xs">{study.study_description || "—"}</td>
                      <td className="px-4 py-3 text-gray-600 truncate max-w-xs">{study.referring_physician || "—"}</td>
                      <td className="px-4 py-3">
                        <span className={`inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-xs font-medium ${status.color}`}>
                          {status.icon}
                          {status.label}
                        </span>
                      </td>
                      <td className="px-4 py-3">
                        <span className={`px-2 py-0.5 rounded-full text-xs font-medium ${priorityColors[study.priority as keyof typeof priorityColors] || "bg-gray-100 text-gray-700"}`}>
                          {priorityLabels[study.priority as keyof typeof priorityLabels] || "Normal"}
                        </span>
                      </td>
                      <td className="px-4 py-3 text-sm text-gray-500">{formatDate(study.study_date)}</td>
                      <td className="px-4 py-3 text-right">
                        <div className="flex items-center justify-end gap-1">
                          <button
                            onClick={() => navigate(`/studies/${study.id}`)}
                            className="p-1.5 text-gray-400 hover:text-primary-600 hover:bg-primary-50 rounded"
                            title="Ver / Editar"
                          >
                            <Eye size={16} />
                          </button>
                          <button
                            onClick={(e) => {
                              e.stopPropagation();
                              window.open(`/api/v1/studies/${study.id}/pdf`, '_blank');
                            }}
                            className="p-1.5 text-gray-400 hover:text-blue-600 hover:bg-blue-50 rounded"
                            title="Ver PDF / Imprimir"
                          >
                            <Printer size={16} />
                          </button>
                          <button
                            onClick={async (e) => {
                              e.stopPropagation();
                              try {
                                const response = await studyService.downloadPdf(study.id);
                                const blob = response.data;
                                const url = window.URL.createObjectURL(blob);
                                const a = document.createElement('a');
                                a.href = url;
                                a.download = `informe-${study.accession_number}.pdf`;
                                a.click();
                                window.URL.revokeObjectURL(url);
                              } catch (error) {
                                toast.error("Error descargando PDF");
                              }
                            }}
                            className="p-1.5 text-gray-400 hover:text-green-600 hover:bg-green-50 rounded"
                            title="Descargar PDF"
                          >
                            <Download size={16} />
                          </button>
                          <button
                            onClick={() => deleteMutation.mutate(study.id)}
                            disabled={deleteMutation.isPending}
                            className="p-1.5 text-gray-400 hover:text-red-600 hover:bg-red-50 rounded"
                            title="Eliminar"
                          >
                            {deleteMutation.isPending ? <Loader2 size={16} className="animate-spin" /> : <Trash2 size={16} />}
                          </button>
                          <div className="relative">
                            <button className="p-1.5 text-gray-400 hover:text-gray-600 hover:bg-gray-100 rounded">
                              <MoreVertical size={16} />
                            </button>
                          </div>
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
          <div className="px-4 py-3 border-t border-gray-100 flex items-center justify-between">
            <p className="text-sm text-gray-500">
              Mostrando {Math.min((page - 1) * pageSize + 1, total)} - {Math.min(page * pageSize, total)} de {total}
            </p>
            <div className="flex gap-2">
              <button
                onClick={() => setPage((p) => Math.max(1, p - 1))}
                disabled={page === 1}
                className="p-2 border border-gray-200 rounded hover:bg-gray-50 disabled:opacity-50 disabled:cursor-not-allowed"
              >
                <ChevronLeft size={18} />
              </button>
              <button
                onClick={() => setPage((p) => Math.min(Math.ceil(total / pageSize), p + 1))}
                disabled={page === Math.ceil(total / pageSize)}
                className="p-2 border border-gray-200 rounded hover:bg-gray-50 disabled:opacity-50 disabled:cursor-not-allowed"
              >
                <ChevronRight size={18} />
              </button>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}