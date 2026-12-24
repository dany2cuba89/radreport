import { useEffect, useState } from "react";
import { useSearchParams } from "react-router-dom";
import { patientService, studyService, systemConfigService } from "../services/api";
import { PatientResponse, PatientCreate, StudyResponse, PatientDuplicateGroup } from "../types";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import {
  Search,
  Plus,
  Edit,
  Trash2,
  User,
  IdCard,
  Calendar,
  Phone,
  MapPin,
  Mail,
  Loader2,
  CheckCircle,
  XCircle,
  Eye,
  FileText,
  Download,
  Upload,
  Database,
  RefreshCw,
  Users,
  X,
  Copy,
  AlertTriangle,
} from "lucide-react";
import { PageHeader } from "../components/PageHeader";
import { format, parseISO } from "date-fns";
import { es } from "date-fns/locale";
import { toast } from "sonner";

const patientSchema = z.object({
  mrn: z.string().min(1, "MRN requerido"),
  ci: z.string().optional(),
  first_name: z.string().min(1, "Nombre requerido"),
  last_name: z.string().min(1, "Apellido requerido"),
  birth_date: z.string().optional(),
  sex: z.enum(["M", "F"]).optional(),
  phone: z.string().optional(),
  address: z.string().optional(),
});

type PatientForm = z.infer<typeof patientSchema>;

export function PatientsPage() {
  const [patients, setPatients] = useState<PatientResponse[]>([]);
  const [loading, setLoading] = useState(false);
  const [search, setSearch] = useState("");
  const [showModal, setShowModal] = useState(false);
  const [editingPatient, setEditingPatient] = useState<PatientResponse | null>(null);
  const [viewingPatient, setViewingPatient] = useState<PatientResponse | null>(null);
  const [patientStudies, setPatientStudies] = useState<StudyResponse[]>([]);
  const [loadingStudies, setLoadingStudies] = useState(false);
  const [total, setTotal] = useState(0);
  const [page, setPage] = useState(1);
  const pageSize = 20;
  const [pacsSearchLoading, setPacsSearchLoading] = useState(false);
  const [pacsPatients, setPacspatients] = useState<any[]>([]);
  const [showPacspatients, setShowPacspatients] = useState(false);
  const [duplicates, setDuplicates] = useState<PatientDuplicateGroup[]>([]);
  const [duplicateTotal, setDuplicateTotal] = useState(0);
  const [duplicatesLoading, setDuplicatesLoading] = useState(false);
  const [duplicatesLoadingMore, setDuplicatesLoadingMore] = useState(false);
  const [showDuplicates, setShowDuplicates] = useState(false);
  const [searchParams, setSearchParams] = useSearchParams();

  const {
    register,
    handleSubmit,
    reset,
    setValue,
    formState: { errors },
  } = useForm<PatientForm>({
    resolver: zodResolver(patientSchema),
  });

  useEffect(() => {
    loadPatients();
  }, [page, search]);

  // Abrir directamente la ficha si se navega desde la búsqueda global (?patient=<id>)
  useEffect(() => {
    const patientId = searchParams.get("patient");
    if (!patientId) return;
    (async () => {
      try {
        const patient = await patientService.getPatient(patientId);
        openViewModal(patient);
      } catch {
        toast.error("Paciente no encontrado");
      } finally {
        const next = new URLSearchParams(searchParams);
        next.delete("patient");
        setSearchParams(next, { replace: true });
      }
    })();
  }, [searchParams]);

  const loadDuplicates = async () => {
    setDuplicatesLoading(true);
    try {
      const res = await patientService.getDuplicates({ limit: 30, offset: 0 });
      const items: PatientDuplicateGroup[] = res.items || [];
      setDuplicates(items);
      setDuplicateTotal(res.total_groups ?? items.length);
      setShowDuplicates(true);
      if (items.length === 0) {
        toast.success("No se detectaron pacientes duplicados");
      }
    } catch (error: any) {
      toast.error(error.response?.data?.detail || "Error buscando duplicados");
    } finally {
      setDuplicatesLoading(false);
    }
  };

  const loadMoreDuplicates = async () => {
    if (duplicatesLoadingMore || duplicates.length >= duplicateTotal) return;
    setDuplicatesLoadingMore(true);
    try {
      const res = await patientService.getDuplicates({ limit: 30, offset: duplicates.length });
      const items: PatientDuplicateGroup[] = res.items || [];
      setDuplicates((prev) => {
        const seen = new Set(prev.map((g) => g.id));
        return [...prev, ...items.filter((g) => !seen.has(g.id))];
      });
      setDuplicateTotal(res.total_groups ?? duplicateTotal);
    } catch (error: any) {
      toast.error(error.response?.data?.detail || "Error cargando más duplicados");
    } finally {
      setDuplicatesLoadingMore(false);
    }
  };

  const loadPatients = async () => {
    setLoading(true);
    try {
      const res = await patientService.getPatients({
        skip: (page - 1) * pageSize,
        limit: pageSize,
        search: search || undefined,
      });
      setPatients(res.items);
      setTotal(res.total);
    } catch (error) {
      toast.error("Error cargando pacientes");
    } finally {
      setLoading(false);
    }
  };

  const searchPacspatients = async () => {
    setPacsSearchLoading(true);
    setShowPacspatients(true);
    try {
      const searchTerm = search || undefined;
      const [xaviaRes, imedigRes] = await Promise.allSettled([
        systemConfigService.searchXaviaPatients({ patient_name: searchTerm }),
        systemConfigService.searchImedigPatients({ patient_name: searchTerm }),
      ]);

      const allPatients: any[] = [];
      const extractPatients = (value: any): any[] => {
        if (Array.isArray(value)) return value;
        if (Array.isArray(value?.patients)) return value.patients;
        return [];
      };
      if (xaviaRes.status === "fulfilled") {
        allPatients.push(...extractPatients(xaviaRes.value).map((p: any) => ({ ...p, source: "XAVIA" })));
      }
      if (imedigRes.status === "fulfilled") {
        allPatients.push(...extractPatients(imedigRes.value).map((p: any) => ({ ...p, source: "IMEDIG" })));
      }

      // Deduplicate by MRN or CI
      const seen = new Set();
      const uniquePatients = allPatients.filter((p) => {
        const key = p.patient_id || p.mrn || p.ci || p.id;
        if (seen.has(key)) return false;
        seen.add(key);
        return true;
      });

      setPacspatients(uniquePatients);
      toast.success(`${uniquePatients.length} pacientes encontrados en PACS`);
    } catch (error) {
      toast.error("Error buscando en PACS");
    } finally {
      setPacsSearchLoading(false);
    }
  };

  const importPacspatient = async (pacsPatient: any) => {
    try {
      // Check if patient already exists by MRN or CI
      const existing = patients.find(
        (p) => p.mrn === pacsPatient.patient_id || p.ci === pacsPatient.ci
      );
      if (existing) {
        toast.info("El paciente ya existe en la base local");
        return;
      }

      const nameParts = String(pacsPatient.patient_name || "")
        .split("^")
        .map((part: string) => part.trim())
        .filter(Boolean);
      await patientService.createPatient({
        mrn: (pacsPatient.patient_id || `PACS-${Date.now()}`).trim(),
        ci: pacsPatient.ci || "",
        first_name: nameParts.slice(1).join(" ") || nameParts[0] || "Sin nombre",
        last_name: nameParts.length > 1 ? nameParts[0] : "Sin apellido",
        birth_date: pacsPatient.patient_birth_date ? pacsPatient.patient_birth_date.replace(/(\d{4})(\d{2})(\d{2})/, "$1-$2-$3") : undefined,
        sex: ["M", "F", "O"].includes(pacsPatient.patient_sex) ? pacsPatient.patient_sex : undefined,
      });
      toast.success("Paciente importado desde PACS");
      loadPatients();
    } catch (error: any) {
      toast.error(error.response?.data?.detail || "Error importando paciente");
    }
  };

  const syncFromPacs = async () => {
    try {
      setPacsSearchLoading(true);
      const res = await systemConfigService.syncFromPacs();
      toast.success(
        `Sincronización PACS completada: ${res.created || 0} creados, ${res.updated || 0} actualizados` +
          (res.errors ? `, ${res.errors} con errores` : "")
      );
      loadPatients();
    } catch (error: any) {
      toast.error(error.response?.data?.detail || "Error sincronizando desde PACS");
    } finally {
      setPacsSearchLoading(false);
    }
  };

  const onSubmit = async (data: PatientForm) => {
    try {
      if (editingPatient) {
        await patientService.updatePatient(editingPatient.id, data);
        toast.success("Paciente actualizado");
      } else {
        await patientService.createPatient(data);
        toast.success("Paciente creado");
      }
      setShowModal(false);
      setEditingPatient(null);
      reset();
      loadPatients();
    } catch (error: any) {
      toast.error(error.response?.data?.detail || "Error guardando paciente");
    }
  };

  const openCreateModal = () => {
    setEditingPatient(null);
    reset({
      mrn: "",
      ci: "",
      first_name: "",
      last_name: "",
      birth_date: "",
      sex: undefined,
      phone: "",
      address: "",
    });
    setShowModal(true);
  };

  const openEditModal = (patient: PatientResponse) => {
    setEditingPatient(patient);
    reset({
      mrn: patient.mrn,
      ci: patient.ci || "",
      first_name: patient.first_name,
      last_name: patient.last_name,
      birth_date: patient.birth_date ? format(parseISO(patient.birth_date), "yyyy-MM-dd") : "",
      sex: patient.sex || undefined,
      phone: patient.phone || "",
      address: patient.address || "",
    });
    setShowModal(true);
  };

  const openViewModal = async (patient: PatientResponse) => {
    setViewingPatient(patient);
    setLoadingStudies(true);
    try {
      const res = await studyService.getStudies({ patient_id: patient.id, limit: 100 });
      setPatientStudies(res.items);
    } catch (error) {
      toast.error("Error cargando estudios del paciente");
      setPatientStudies([]);
    } finally {
      setLoadingStudies(false);
    }
  };

  const handleDelete = async (id: string) => {
    if (!confirm("¿Eliminar este paciente?")) return;
    try {
      await patientService.deletePatient(id);
      toast.success("Paciente eliminado");
      loadPatients();
    } catch (error) {
      toast.error("Error eliminando paciente");
    }
  };

  const formatDate = (dateStr: string | null) => {
    if (!dateStr) return "—";
    try {
      return format(parseISO(dateStr), "dd/MM/yyyy", { locale: es });
    } catch {
      return dateStr;
    }
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <PageHeader
        icon={<Users size={22} />}
        title="Pacientes"
        subtitle="Registro de pacientes (MPI) y consulta en servidores PACS"
        badge={!loading ? total.toLocaleString("es-ES") : undefined}
        actions={
          <button onClick={openCreateModal} className="btn-primary">
            <Plus size={18} />
            Nuevo paciente
          </button>
        }
      />

      {/* Search */}
      <div className="bg-white rounded-2xl border border-slate-200/80 shadow-sm p-4">
        <div className="flex flex-col lg:flex-row lg:items-end gap-3">
          <div className="relative flex-1 min-w-[240px]">
            <label className="block text-xs font-medium text-slate-500 mb-1">Buscar</label>
            <Search className="absolute left-3 top-[30px] text-slate-400 w-4 h-4" />
            <input
              type="text"
              placeholder="MRN, CI, nombre, apellido…"
              value={search}
              onChange={(e) => {
                setSearch(e.target.value);
                setPage(1);
              }}
              className="w-full h-10 pl-9 pr-9 rounded-xl border border-slate-200 bg-white text-sm text-slate-800 placeholder:text-slate-400 focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
            />
            {search && (
              <button
                type="button"
                onClick={() => { setSearch(""); setPage(1); }}
                className="absolute right-2.5 top-[26px] p-1 text-slate-400 hover:text-slate-700"
                aria-label="Limpiar búsqueda"
              >
                <X size={15} />
              </button>
            )}
          </div>
          <div className="flex flex-wrap gap-2">
            <button
              onClick={searchPacspatients}
              disabled={pacsSearchLoading}
              className="btn-secondary"
            >
              {pacsSearchLoading ? <Loader2 size={16} className="animate-spin" /> : <Database size={16} />}
              Buscar en PACS
            </button>
            <button
              onClick={syncFromPacs}
              disabled={pacsSearchLoading}
              className="btn-secondary"
            >
              <RefreshCw size={16} className={pacsSearchLoading ? "animate-spin" : ""} />
              Sincronizar PACS
            </button>
            <button
              onClick={loadDuplicates}
              disabled={duplicatesLoading}
              className="btn-secondary"
              title="Detectar posibles pacientes duplicados por CI, teléfono o nombre y fecha de nacimiento"
            >
              {duplicatesLoading ? <Loader2 size={16} className="animate-spin" /> : <Copy size={16} />}
              Duplicados
            </button>
          </div>
        </div>
      </div>

      {/* Posibles duplicados */}
      {showDuplicates && (
        <div className="bg-white rounded-2xl border border-slate-200/80 shadow-sm p-4">
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-lg font-semibold text-slate-900 flex items-center gap-2">
              <AlertTriangle size={20} className={duplicates.length > 0 ? "text-amber-500" : "text-emerald-500"} />
              Posibles pacientes duplicados ({duplicateTotal} {duplicateTotal === 1 ? "grupo" : "grupos"})
            </h3>
            <button onClick={() => setShowDuplicates(false)} className="p-2 text-slate-400 hover:text-slate-600" aria-label="Cerrar duplicados">
              <XCircle size={20} />
            </button>
          </div>
          {duplicates.length === 0 ? (
            <p className="text-sm text-slate-500">No se detectaron coincidencias por CI, teléfono ni por nombre + fecha de nacimiento.</p>
          ) : (
            <div className="space-y-4">
              {duplicateTotal > 30 && (
                <p className="text-xs text-amber-800 bg-amber-50 border border-amber-200 rounded-xl px-3 py-2">
                  Mostrando {duplicates.length} de {duplicateTotal} grupos detectados, ordenados por prioridad (coincidencias por CI y teléfono primero y grupos más numerosos).
                </p>
              )}
              {duplicates.map((group) => (
                <div key={group.id} className="rounded-xl border border-amber-200 bg-amber-50/40 overflow-hidden">
                  <div className="px-4 py-2.5 border-b border-amber-200/70 flex flex-wrap items-center gap-2">
                    <span className="text-xs font-semibold uppercase tracking-wider text-amber-800">Coinciden por:</span>
                    {group.labels.map((label, i) => (
                      <span key={i} className="px-2 py-0.5 rounded-full bg-amber-100 text-amber-800 text-xs font-medium">{label}</span>
                    ))}
                  </div>
                  <div className="overflow-x-auto">
                    <table className="w-full">
                      <thead>
                        <tr className="bg-white/60 text-left text-xs font-semibold text-slate-500 uppercase tracking-wider">
                          <th className="px-4 py-2">MRN</th>
                          <th className="px-4 py-2">CI</th>
                          <th className="px-4 py-2">Nombre</th>
                          <th className="px-4 py-2">Fecha Nac.</th>
                          <th className="px-4 py-2">Teléfono</th>
                          <th className="px-4 py-2 text-right">Acción</th>
                        </tr>
                      </thead>
                      <tbody className="divide-y divide-amber-100">
                        {group.patients.map((p) => (
                          <tr key={p.id} className="hover:bg-white/70">
                            <td className="px-4 py-2 font-mono text-xs text-slate-900">{p.mrn}</td>
                            <td className="px-4 py-2 text-sm text-slate-600">{p.ci || "—"}</td>
                            <td className="px-4 py-2 text-sm font-medium text-slate-900">{p.last_name}, {p.first_name}</td>
                            <td className="px-4 py-2 text-sm text-slate-500">{formatDate(p.birth_date)}</td>
                            <td className="px-4 py-2 text-sm text-slate-500">{p.phone || "—"}</td>
                            <td className="px-4 py-2 text-right">
                              <div className="inline-flex items-center gap-1">
                                <button
                                  onClick={() => openViewModal(p)}
                                  className="p-1.5 text-slate-400 hover:text-primary-600 hover:bg-primary-50 rounded"
                                  title="Ver ficha y estudios"
                                >
                                  <Eye size={16} />
                                </button>
                                <button
                                  onClick={() => openEditModal(p)}
                                  className="p-1.5 text-slate-400 hover:text-primary-600 hover:bg-primary-50 rounded"
                                  title="Editar"
                                >
                                  <Edit size={16} />
                                </button>
                              </div>
                            </td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                </div>
              ))}
              {duplicateTotal > duplicates.length && (
                <div className="flex justify-center pt-1">
                  <button
                    type="button"
                    onClick={loadMoreDuplicates}
                    disabled={duplicatesLoadingMore}
                    className="btn-secondary"
                  >
                    {duplicatesLoadingMore ? <Loader2 size={16} className="animate-spin" /> : <Copy size={16} />}
                    Cargar más grupos ({duplicates.length} de {duplicateTotal})
                  </button>
                </div>
              )}
            </div>
          )}
        </div>
      )}

      {/* PACS Search Results */}
      {showPacspatients && pacsPatients.length > 0 && (
        <div className="bg-white rounded-2xl border border-slate-200/80 shadow-sm p-4">
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-lg font-semibold text-slate-900 flex items-center gap-2">
              <Database size={20} className="text-blue-600" />
              Pacientes encontrados en PACS ({pacsPatients.length})
            </h3>
            <button onClick={() => setShowPacspatients(false)} className="p-2 text-slate-400 hover:text-slate-600">
              <XCircle size={20} />
            </button>
          </div>
          <div className="overflow-x-auto">
            <table className="w-full">
              <thead>
                <tr className="bg-slate-50 text-left text-xs font-semibold text-slate-500 uppercase tracking-wider">
                  <th className="px-4 py-3">Nombre</th>
                  <th className="px-4 py-3">MRN / ID</th>
                  <th className="px-4 py-3">CI</th>
                  <th className="px-4 py-3">Fecha Nac.</th>
                  <th className="px-4 py-3">Sexo</th>
                  <th className="px-4 py-3">Origen</th>
                  <th className="px-4 py-3 text-right">Acción</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {pacsPatients.map((p, idx) => (
                  <tr key={idx} className="hover:bg-slate-50">
                    <td className="px-4 py-3 font-medium text-slate-900">
                      {String(p.patient_name || "").split("^").map((x: string) => x.trim()).filter(Boolean).reverse().join(", ") || "—"}
                    </td>
                    <td className="px-4 py-3 font-mono text-sm text-slate-600">{p.patient_id || "—"}</td>
                    <td className="px-4 py-3 text-slate-600">{p.ci || p.patient_id || "—"}</td>
                    <td className="px-4 py-3 text-slate-500">
                      {p.patient_birth_date ? format(parseISO(p.patient_birth_date.replace(/(\d{4})(\d{2})(\d{2})/, "$1-$2-$3")), "dd/MM/yyyy", { locale: es }) : "—"}
                    </td>
                    <td className="px-4 py-3">
                      {p.patient_sex && (
                        <span className="px-2 py-0.5 rounded-full text-xs font-medium bg-slate-100 text-slate-700">
                          {p.patient_sex === "M" ? "Masculino" : p.patient_sex === "F" ? "Femenino" : "Otro"}
                        </span>
                      )}
                    </td>
                    <td className="px-4 py-3">
                      <span className={`px-2 py-0.5 rounded-full text-xs font-medium ${p.source === "XAVIA" ? "bg-blue-100 text-blue-700" : "bg-green-100 text-green-700"}`}>
                        {p.source}
                      </span>
                    </td>
                    <td className="px-4 py-3 text-right">
                      <button
                        onClick={() => importPacspatient(p)}
                        className="btn-primary text-sm px-3 py-1"
                      >
                        <Download size={14} className="mr-1" />
                        Importar
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {/* Table */}
      <div className="bg-white rounded-2xl border border-slate-200/80 shadow-sm overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full">
            <thead>
              <tr className="bg-slate-50 text-left text-xs font-semibold text-slate-500 uppercase tracking-wider">
                <th className="px-4 py-3">MRN</th>
                <th className="px-4 py-3">CI</th>
                <th className="px-4 py-3">Nombre Completo</th>
                <th className="px-4 py-3">Sexo</th>
                <th className="px-4 py-3">Fecha Nac.</th>
                <th className="px-4 py-3">Teléfono</th>
                <th className="px-4 py-3">Dirección</th>
                <th className="px-4 py-3 text-right">Acciones</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {loading ? (
                <tr>
                  <td colSpan={8} className="px-4 py-12 text-center">
                    <div className="flex items-center justify-center gap-2">
                      <div className="animate-spin rounded-full h-6 w-6 border-2 border-primary-500 border-t-transparent" />
                      <span className="text-slate-500">Cargando...</span>
                    </div>
                  </td>
                </tr>
              ) : patients.length === 0 ? (
                <tr>
                  <td colSpan={8} className="px-4 py-12 text-center text-slate-500">
                    No se encontraron pacientes
                  </td>
                </tr>
              ) : (
                patients.map((patient) => (
                  <tr key={patient.id} className="hover:bg-slate-50 transition-colors">
                    <td className="px-4 py-3 font-mono text-sm text-slate-900">{patient.mrn}</td>
                    <td className="px-4 py-3 text-slate-600">{patient.ci || "—"}</td>
                    <td className="px-4 py-3 font-medium text-slate-900">{patient.last_name}, {patient.first_name}</td>
                    <td className="px-4 py-3">
                      {patient.sex && (
                        <span className="px-2 py-0.5 rounded-full text-xs font-medium bg-slate-100 text-slate-700">
                          {patient.sex === "M" ? "Masculino" : "Femenino"}
                        </span>
                      )}
                    </td>
                    <td className="px-4 py-3 text-slate-500">{formatDate(patient.birth_date)}</td>
                    <td className="px-4 py-3 text-slate-500">{patient.phone || "—"}</td>
                    <td className="px-4 py-3 text-slate-500 truncate max-w-xs">{patient.address || "—"}</td>
                    <td className="px-4 py-3 text-right">
                      <div className="flex items-center justify-end gap-1">
                        <button
                          onClick={() => openViewModal(patient)}
                          className="p-1.5 text-slate-400 hover:text-primary-600 hover:bg-primary-50 rounded"
                          title="Ver detalles y estudios"
                        >
                          <Eye size={16} />
                        </button>
                        <button
                          onClick={() => openEditModal(patient)}
                          className="p-1.5 text-slate-400 hover:text-primary-600 hover:bg-primary-50 rounded"
                          title="Editar"
                        >
                          <Edit size={16} />
                        </button>
                        <button
                          onClick={() => handleDelete(patient.id)}
                          className="p-1.5 text-slate-400 hover:text-red-600 hover:bg-red-50 rounded"
                          title="Eliminar"
                        >
                          <Trash2 size={16} />
                        </button>
                      </div>
                    </td>
                  </tr>
                ))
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
                className="p-2 border border-slate-200 rounded hover:bg-slate-50 disabled:opacity-50"
              >
                <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 19l-7-7 7-7" /></svg>
              </button>
              <button
                onClick={() => setPage((p) => p + 1)}
                disabled={patients.length < pageSize}
                className="p-2 border border-slate-200 rounded hover:bg-slate-50 disabled:opacity-50"
              >
                <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5l7 7-7 7" /></svg>
              </button>
            </div>
          </div>
        )}
      </div>

      {/* Modal */}
      {showModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/50">
          <div className="bg-white rounded-2xl shadow-xl max-w-lg w-full max-h-[90vh] overflow-y-auto">
            <div className="p-6 border-b border-slate-100 flex items-center justify-between">
              <h2 className="text-xl font-bold text-slate-900">{editingPatient ? "Editar Paciente" : "Nuevo Paciente"}</h2>
              <button onClick={() => { setShowModal(false); setEditingPatient(null); reset(); }} className="p-2 text-slate-400 hover:text-slate-600">
                <XCircle size={24} />
              </button>
            </div>
            <form onSubmit={handleSubmit(onSubmit)} className="p-6 space-y-4">
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="block text-sm font-medium text-slate-700 mb-1">MRN *</label>
                  <input {...register("mrn")} className="w-full px-3 py-2 border border-slate-200 rounded-xl focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-primary-500" />
                  {errors.mrn && <p className="mt-1 text-sm text-red-600">{errors.mrn.message}</p>}
                </div>
                <div>
                  <label className="block text-sm font-medium text-slate-700 mb-1">CI</label>
                  <input {...register("ci")} className="w-full px-3 py-2 border border-slate-200 rounded-xl focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-primary-500" />
                </div>
                <div>
                  <label className="block text-sm font-medium text-slate-700 mb-1">Nombre *</label>
                  <input {...register("first_name")} className="w-full px-3 py-2 border border-slate-200 rounded-xl focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-primary-500" />
                  {errors.first_name && <p className="mt-1 text-sm text-red-600">{errors.first_name.message}</p>}
                </div>
                <div>
                  <label className="block text-sm font-medium text-slate-700 mb-1">Apellido *</label>
                  <input {...register("last_name")} className="w-full px-3 py-2 border border-slate-200 rounded-xl focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-primary-500" />
                  {errors.last_name && <p className="mt-1 text-sm text-red-600">{errors.last_name.message}</p>}
                </div>
                <div>
                  <label className="block text-sm font-medium text-slate-700 mb-1">Fecha Nacimiento</label>
                  <input {...register("birth_date")} type="date" className="w-full px-3 py-2 border border-slate-200 rounded-xl focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-primary-500" />
                </div>
                <div>
                  <label className="block text-sm font-medium text-slate-700 mb-1">Sexo</label>
                  <select {...register("sex")} className="w-full px-3 py-2 border border-slate-200 rounded-xl focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-primary-500">
                    <option value="">Seleccionar</option>
                    <option value="M">Masculino</option>
                    <option value="F">Femenino</option>
                  </select>
                </div>
              </div>
              <div>
                <label className="block text-sm font-medium text-slate-700 mb-1">Teléfono</label>
                <input {...register("phone")} className="w-full px-3 py-2 border border-slate-200 rounded-xl focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-primary-500" />
              </div>
              <div>
                <label className="block text-sm font-medium text-slate-700 mb-1">Dirección</label>
                <textarea {...register("address")} rows={2} className="w-full px-3 py-2 border border-slate-200 rounded-xl focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-primary-500" />
              </div>
              <div className="flex justify-end gap-3 pt-4 border-t border-slate-100">
                <button type="button" onClick={() => { setShowModal(false); setEditingPatient(null); reset(); }} className="px-4 py-2 border border-slate-200 rounded-lg text-slate-700 hover:bg-slate-50">
                  Cancelar
                </button>
                <button type="submit" className="btn-primary">
                  {editingPatient ? "Actualizar" : "Crear"}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* View Patient Modal */}
      {viewingPatient && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/50">
          <div className="bg-white rounded-2xl shadow-xl max-w-3xl w-full max-h-[90vh] overflow-y-auto">
            <div className="p-6 border-b border-slate-100 flex items-center justify-between">
              <h2 className="text-xl font-bold text-slate-900">Detalles del Paciente</h2>
              <button onClick={() => { setViewingPatient(null); setPatientStudies([]); }} className="p-2 text-slate-400 hover:text-slate-600">
                <XCircle size={24} />
              </button>
            </div>
            <div className="p-6 space-y-6">
              {/* Patient Info */}
              <div className="bg-slate-50 rounded-xl p-5">
                <div className="flex items-center gap-4 mb-4">
                  <div className="w-16 h-16 rounded-full bg-primary-100 flex items-center justify-center">
                    <User size={32} className="text-primary-600" />
                  </div>
                  <div>
                    <h3 className="text-2xl font-bold text-slate-900">
                      {viewingPatient.last_name}, {viewingPatient.first_name}
                    </h3>
                    <p className="text-slate-500">MRN: {viewingPatient.mrn} {viewingPatient.ci ? ` | CI: ${viewingPatient.ci}` : ""}</p>
                  </div>
                </div>
                <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 text-sm">
                  <div>
                    <p className="text-slate-500">Sexo</p>
                    <p className="font-medium">{viewingPatient.sex === "M" ? "Masculino" : viewingPatient.sex === "F" ? "Femenino" : "—"}</p>
                  </div>
                  <div>
                    <p className="text-slate-500">Fecha Nacimiento</p>
                    <p className="font-medium">{formatDate(viewingPatient.birth_date)}</p>
                  </div>
                  <div>
                    <p className="text-slate-500">Teléfono</p>
                    <p className="font-medium">{viewingPatient.phone || "—"}</p>
                  </div>
                  <div>
                    <p className="text-slate-500">Dirección</p>
                    <p className="font-medium truncate">{viewingPatient.address || "—"}</p>
                  </div>
                </div>
              </div>

              {/* Studies */}
              <div>
                <h3 className="text-lg font-semibold text-slate-900 mb-4 flex items-center gap-2">
                  <FileText size={20} />
                  Estudios Relacionados ({patientStudies.length})
                </h3>
                {loadingStudies ? (
                  <div className="flex items-center justify-center py-8">
                    <div className="animate-spin rounded-full h-8 w-8 border-2 border-primary-500 border-t-transparent" />
                    <span className="ml-2 text-slate-500">Cargando estudios...</span>
                  </div>
                ) : patientStudies.length === 0 ? (
                  <div className="bg-slate-50 rounded-xl p-8 text-center">
                    <FileText size={48} className="mx-auto text-slate-300 mb-3" />
                    <p className="text-slate-500">Este paciente no tiene estudios registrados</p>
                  </div>
                ) : (
                  <div className="bg-white rounded-xl border border-slate-100 overflow-hidden">
                    <table className="w-full">
                      <thead>
                        <tr className="bg-slate-50 text-left text-xs font-semibold text-slate-500 uppercase tracking-wider">
                          <th className="px-4 py-3">Acc. Number</th>
                          <th className="px-4 py-3">Modalidad</th>
                          <th className="px-4 py-3">Descripción</th>
                          <th className="px-4 py-3">Fecha</th>
                          <th className="px-4 py-3">Estado</th>
                        </tr>
                      </thead>
                      <tbody className="divide-y divide-slate-100">
                        {patientStudies.map((study) => (
                          <tr key={study.id} className="hover:bg-slate-50">
                            <td className="px-4 py-3 font-mono text-sm text-slate-900">{study.accession_number || "—"}</td>
                            <td className="px-4 py-3">
                              <span className="px-2 py-0.5 rounded-full text-xs font-medium bg-primary-100 text-primary-700">
                                {study.modality}
                              </span>
                            </td>
                            <td className="px-4 py-3 text-slate-700 truncate max-w-xs">{study.study_description || "—"}</td>
                            <td className="px-4 py-3 text-slate-500">{formatDate(study.study_date)}</td>
                            <td className="px-4 py-3">
                              <span className={`px-2 py-0.5 rounded-full text-xs font-medium ${
                                study.status === "aprobado" ? "bg-green-100 text-green-700" :
                                study.status === "revisado" ? "bg-amber-100 text-amber-700" :
                                "bg-blue-100 text-blue-700"
                              }`}>
                                {study.status === "aprobado" ? "Aprobado" : study.status === "revisado" ? "Revisado" : "Recibido"}
                              </span>
                            </td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                )}
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}