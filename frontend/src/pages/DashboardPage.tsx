import { useEffect, useState } from "react";
import { useAuth } from "../contexts/AuthContext";
import { studyService, patientService, templateService } from "../services/api";
import {
  FileText,
  Users,
  FileCheck,
  Clock,
  CheckCircle,
  AlertTriangle,
  TrendingUp,
  Plus,
  Search,
  Filter,
  Calendar,
  Eye,
  Edit,
  MoreVertical,
} from "lucide-react";
import { format, parseISO, isToday, isYesterday } from "date-fns";
import { es } from "date-fns/locale";
import { StudyResponse, StudyStatus, UserRole } from "../types";
import { toast } from "sonner";
import { statusConfig, modalityColors } from "../constants/statusConfig";

export function DashboardPage() {
  const { user } = useAuth();
  const [stats, setStats] = useState({ total: 0, borrador: 0, dictado: 0, en_revision: 0, firmado: 0, entregado: 0 });
  const [recentStudies, setRecentStudies] = useState<StudyResponse[]>([]);
  const [totalStudies, setTotalStudies] = useState(0);
  const [loading, setLoading] = useState(true);
  const [search, setSearch] = useState("");

  useEffect(() => {
    loadDashboard();
  }, []);

  const loadDashboard = async () => {
    try {
      const [studiesRes, patientsRes, templatesRes, totalRes] = await Promise.all([
        studyService.getStudies({ my_studies: true, limit: 100 }),
        patientService.getPatients({ limit: 1 }),
        templateService.getTemplates({ limit: 1 }),
        studyService.getStudies({ limit: 1 }),  // for total count
      ]);

      const studies = studiesRes.items || [];
      setRecentStudies(studies.slice(0, 10));

      const counts = studies.reduce(
        (acc: { total: number; borrador: number; dictado: number; en_revision: number; firmado: number; entregado: number }, s: any) => {
          acc.total++;
          if (s.status === "borrador") acc.borrador++;
          else if (s.status === "dictado") acc.dictado++;
          else if (s.status === "en_revision") acc.en_revision++;
          else if (s.status === "firmado") acc.firmado++;
          else if (s.status === "entregado") acc.entregado++;
          return acc;
        },
        { total: 0, borrador: 0, dictado: 0, en_revision: 0, firmado: 0, entregado: 0 }
      );
      setStats(counts);
      // Also set global total from separate call
      setTotalStudies(totalRes.total);
    } catch (error) {
      toast.error("Error cargando dashboard");
    } finally {
      setLoading(false);
    }
  };

  const formatDate = (dateStr: string | null) => {
    if (!dateStr) return "—";
    try {
      const date = parseISO(dateStr);
      if (isToday(date)) return `Hoy ${format(date, "HH:mm")}`;
      if (isYesterday(date)) return `Ayer ${format(date, "HH:mm")}`;
      return format(date, "dd MMM HH:mm", { locale: es });
    } catch {
      return dateStr;
    }
  };

  const filteredStudies = recentStudies.filter((s) =>
    s.accession_number.toLowerCase().includes(search.toLowerCase()) ||
    s.patient?.first_name?.toLowerCase().includes(search.toLowerCase()) ||
    s.patient?.last_name?.toLowerCase().includes(search.toLowerCase()) ||
    s.study_description?.toLowerCase().includes(search.toLowerCase())
  );

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="animate-spin rounded-full h-12 w-12 border-4 border-primary-500 border-t-transparent" />
      </div>
    );
  }

  const roleLabel = user?.role === "admin" ? "Administrador" :
    user?.role === "especialista" ? "Especialista" :
    user?.role === "residente" ? "Residente" :
    user?.role === "tecnico" ? "Técnico" : user?.role || "";

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Inicio</h1>
          <p className="text-gray-500 mt-1">
            Bienvenido, {user?.full_name} • {roleLabel}
          </p>
        </div>
        <div className="flex gap-2">
          <button className="btn-primary flex items-center gap-2">
            <Plus size={18} />
            Nuevo Estudio
          </button>
        </div>
      </div>

      {/* Stats Cards */}
      <div className="grid grid-cols-2 lg:grid-cols-6 gap-4">
        <StatCard title="Total" value={stats.total} icon={<FileText size={24} />} color="bg-primary-500" />
        <StatCard title="Borrador" value={stats.borrador} icon={<Clock size={24} />} color="bg-gray-500" />
        <StatCard title="Dictado" value={stats.dictado} icon={<FileText size={24} />} color="bg-yellow-500" />
        <StatCard title="En revisión" value={stats.en_revision} icon={<AlertTriangle size={24} />} color="bg-blue-500" />
        <StatCard title="Firmado" value={stats.firmado} icon={<CheckCircle size={24} />} color="bg-green-500" />
        <StatCard title="Entregado" value={stats.entregado} icon={<CheckCircle size={24} />} color="bg-purple-500" />
      </div>

      {/* Recent Studies */}
      <div className="bg-white rounded-xl border border-gray-100 shadow-sm">
        <div className="p-4 border-b border-gray-100 flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
          <h2 className="text-lg font-semibold text-gray-900">Estudios Recientes</h2>
          <div className="flex gap-2">
            <div className="relative">
              <Search className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400 w-4 h-4" />
              <input
                type="text"
                placeholder="Buscar estudios..."
                value={search}
                onChange={(e) => setSearch(e.target.value)}
                className="pl-10 pr-4 py-2 border border-gray-200 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-primary-500 w-64"
              />
            </div>
          </div>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full">
            <thead>
              <tr className="bg-gray-50 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                <th className="px-4 py-3">Acceso</th>
                <th className="px-4 py-3">Paciente</th>
                <th className="px-4 py-3">Modalidad</th>
                <th className="px-4 py-3">Descripción</th>
                <th className="px-4 py-3">Estado</th>
                <th className="px-4 py-3">Fecha</th>
                <th className="px-4 py-3 text-right">Acciones</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-100">
              {filteredStudies.length === 0 ? (
                <tr>
                  <td colSpan={7} className="px-4 py-12 text-center text-gray-500">
                    No hay estudios recientes
                  </td>
                </tr>
              ) : (
                filteredStudies.map((study) => {
                  const status = statusConfig[study.status];
                  const modalityColor = modalityColors[study.modality] || "bg-gray-100 text-gray-700";
                  return (
                    <tr key={study.id} className="hover:bg-gray-50 transition-colors">
                      <td className="px-4 py-3 font-mono text-sm text-gray-900">{study.accession_number}</td>
                      <td className="px-4 py-3">
                        <div className="font-medium text-gray-900">
                          {study.patient ? `${study.patient.last_name}, ${study.patient.first_name}` : "—"}
                        </div>
                        <div className="text-xs text-gray-500">{study.patient?.mrn}</div>
                      </td>
                      <td className="px-4 py-3">
                        <span className={`px-2 py-0.5 rounded-full text-xs font-medium ${modalityColor}`}>
                          {study.modality}
                        </span>
                      </td>
                      <td className="px-4 py-3 text-gray-600 truncate max-w-xs">{study.study_description || "—"}</td>
                      <td className="px-4 py-3">
                        <span className={`inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-xs font-medium ${status.color}`}>
                          {status.icon}
                          {status.label}
                        </span>
                      </td>
                      <td className="px-4 py-3 text-sm text-gray-500">{formatDate(study.updated_at)}</td>
                      <td className="px-4 py-3 text-right">
                        <div className="flex items-center justify-end gap-1">
                          <button className="p-1.5 text-gray-400 hover:text-primary-600 hover:bg-primary-50 rounded" title="Ver">
                            <Eye size={16} />
                          </button>
                          <button className="p-1.5 text-gray-400 hover:text-primary-600 hover:bg-primary-50 rounded" title="Editar">
                            <Edit size={16} />
                          </button>
                        </div>
                      </td>
                    </tr>
                  );
                })
              )}
            </tbody>
          </table>
        </div>

        <div className="p-4 border-t border-gray-100">
          <button className="w-full sm:w-auto text-primary-600 hover:text-primary-700 font-medium text-sm flex items-center gap-1">
            Ver todos los estudios
            <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M17 8l4 4m0 0l-4 4m4-4H3" />
            </svg>
          </button>
        </div>
      </div>
    </div>
  );
}

function StatCard({ title, value, icon, color }: { title: string; value: number; icon: React.ReactNode; color: string }) {
  return (
    <div className="bg-white rounded-xl border border-gray-100 shadow-sm p-5">
      <div className="flex items-center justify-between">
        <div>
          <p className="text-sm font-medium text-gray-500">{title}</p>
          <p className="text-2xl font-bold text-gray-900 mt-1">{value}</p>
        </div>
        <div className={`p-3 rounded-xl ${color} text-white`}>
          {icon}
        </div>
      </div>
    </div>
  );
}

// Button component
const btnPrimary = "bg-primary-600 text-white font-medium py-2 px-4 rounded-lg hover:bg-primary-700 focus:outline-none focus:ring-2 focus:ring-primary-500 focus:ring-offset-2 transition-colors";