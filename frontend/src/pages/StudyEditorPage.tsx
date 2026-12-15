import { useEffect, useState, useRef, useMemo } from "react";
import { useParams, useNavigate } from "react-router-dom";
import { useForm, useFieldArray } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import { studyService, patientService, templateService, sttService } from "../services/api";
import { StudyStatus, TemplateResponse, PatientResponse, TemplateSection } from "../types";
import {
  Save,
  Mic,
  MicOff,
  Loader2,
  Plus,
  Trash2,
  ArrowUpDown,
  FileText,
  Download,
  RotateCcw,
  Stethoscope,
  Brain,
  Printer,
  Clock,
  History,
} from "lucide-react";
import { toast } from "sonner";
import { format, parseISO } from "date-fns";
import { es } from "date-fns/locale";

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
    full_name: string;
    username: string;
  } | null;
}

const sectionSchema = z.object({
  id: z.string(),
  label: z.string(),
  required: z.boolean().default(false),
  content: z.string().default(""),
  order: z.number().default(0),
});

const studySchema = z.object({
  accession_number: z.string().min(1, "Número de acceso requerido"),
  patient_id: z.string().uuid("Paciente requerido"),
  referring_physician: z.string().optional(),
  modality: z.enum(["CT", "MR", "CR", "DX", "MG", "US", "XA", "RF", "NM", "PT", "RT", "OT"]),
  study_description: z.string().optional(),
  body_part: z.string().optional(),
  study_date: z.string().optional(),
  study_time: z.string().optional(),
  priority: z.number().min(0).max(2).default(0),
  template_id: z.string().uuid().optional().nullable(),
  report_text: z.string().optional(),
  structured_data: z.record(z.any()).optional(),
  status: z.enum(["borrador", "dictado", "en_revision", "firmado", "entregado"]).optional(),
  sections: z.array(sectionSchema).optional(),
});

type StudyForm = z.infer<typeof studySchema>;

export function StudyEditorPage() {
  const { id } = useParams();
  const navigate = useNavigate();
  const isEditing = Boolean(id);
  const [patients, setPatients] = useState<PatientResponse[]>([]);
  const [templates, setTemplates] = useState<TemplateResponse[]>([]);
  const [selectedTemplate, setSelectedTemplate] = useState<TemplateResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [saving, setSaving] = useState(false);
  const [dictating, setDictating] = useState(false);
  const [dictatingSection, setDictatingSection] = useState<string | null>(null);
  const [audioLevel, setAudioLevel] = useState(0);
  const [activeTab, setActiveTab] = useState<"form" | "history">("form");
  const [auditLogs, setAuditLogs] = useState<AuditLog[]>([]);
  const [auditLoading, setAuditLoading] = useState(false);

  const mediaRecorderRef = useRef<MediaRecorder | null>(null);
  const audioChunksRef = useRef<Blob[]>([]);
  const animationFrameRef = useRef<number>();

  const {
    register,
    control,
    handleSubmit,
    watch,
    setValue,
    reset,
    formState: { errors },
  } = useForm<StudyForm>({
    resolver: zodResolver(studySchema),
    defaultValues: {
      modality: "CT",
      priority: 0,
      template_id: null,
      report_text: "",
      structured_data: {},
    },
  });

  const { fields: sections, append, remove, move } = useFieldArray({ control, name: "sections" });

  // Filter templates by selected modality AND body_part
  const currentModality = watch("modality");
  const currentBodyPart = watch("body_part");
  const filteredTemplates = useMemo(
    () => templates.filter((t) => t.modality === currentModality && 
      (!currentBodyPart || t.body_part?.toLowerCase().includes(currentBodyPart.toLowerCase()))),
    [templates, currentModality, currentBodyPart]
  );

  // Reset template when modality changes
  useEffect(() => {
    if (selectedTemplate && selectedTemplate.modality !== currentModality) {
      setSelectedTemplate(null);
      setValue("template_id", null);
      while (sections.length > 0) remove(0);
    }
  }, [currentModality, selectedTemplate, setValue, sections, remove]);

  // Load patients and templates
  useEffect(() => {
    const loadRefData = async () => {
      try {
        const [patientsRes, templatesRes] = await Promise.all([
          patientService.getPatients({ limit: 100 }),
          templateService.getTemplates({ limit: 100, is_active: true }),
        ]);
        // Handle paginated response: backend returns {items: [...], total: ...}
        setPatients(patientsRes.items || patientsRes);
        setTemplates(templatesRes.items || templatesRes);
      } catch (error) {
        toast.error("Error cargando datos de referencia");
      }
    };
    loadRefData();
  }, []);

  // Load study if editing
  const studyLoadedRef = useRef<string | null>(null);
  
  useEffect(() => {
    if (isEditing && id && studyLoadedRef.current !== id) {
      studyLoadedRef.current = id;
      const loadStudy = async () => {
        setLoading(true);
        try {
          const study = await studyService.getStudy(id);
          reset({
            accession_number: study.accession_number,
            patient_id: study.patient_id,
            referring_physician: study.referring_physician || "",
            modality: study.modality,
            study_description: study.study_description || "",
            body_part: study.body_part || "",
            study_date: study.study_date ? format(parseISO(study.study_date), "yyyy-MM-dd") : "",
            study_time: study.study_time || "",
            priority: study.priority,
            template_id: study.template_id || null,
            report_text: study.report_text || "",
            structured_data: study.structured_data || {},
            status: study.status,
          });

          if (study.template) {
            setSelectedTemplate(study.template);
            const sectionsData = study.template.sections.map((s: TemplateSection, idx: number) => ({
              id: s.id,
              label: s.label,
              required: s.required,
              content: (study.structured_data?.[s.id] as string) || s.default_text || "",
              order: idx,
            }));
            // Clear existing and append
            while (sections.length > 0) remove(0);
            for (const s of sectionsData) append(s);
          } else {
            // No template - clear sections
            setSelectedTemplate(null);
            while (sections.length > 0) remove(0);
          }
        } catch (error) {
          toast.error("Error cargando estudio");
          navigate("/studies");
        } finally {
          setLoading(false);
        }
      };
      loadStudy();

      // Load audit logs for this study
      if (isEditing && id) {
        const loadAuditLogs = async () => {
          setAuditLoading(true);
          try {
            const logs = await studyService.getAuditLogs("Study", id);
            setAuditLogs(logs);
          } catch (error) {
            console.error("Error loading audit logs:", error);
          } finally {
            setAuditLoading(false);
          }
        };
        loadAuditLogs();
      }
    }
    // Reset flag when id changes
    if (!isEditing || !id) {
      studyLoadedRef.current = null;
    }
  }, [id, isEditing, reset, navigate]);

  // Handle template change
  const handleTemplateChange = async (templateId: string | null) => {
    if (!templateId) {
      setSelectedTemplate(null);
      while (sections.length > 0) remove(0);
      return;
    }
    const template = templates.find((t) => t.id === templateId);
    if (template) {
      setSelectedTemplate(template);
      while (sections.length > 0) remove(0);
      for (const [idx, s] of template.sections.entries()) {
        append({
          id: s.id,
          label: s.label,
          required: s.required,
          content: s.default_text || "",
          order: idx,
        });
      }
    }
  };

  // Build report text from sections
  const buildReportText = () => {
    const sectionValues = watch("sections") || [];
    return sectionValues
      .sort((a, b) => a.order - b.order)
      .map((s) => `${s.label.toUpperCase()}:\n${s.content}\n`)
      .join("\n");
  };

  // Dictation
  const startDictation = async (sectionId?: string) => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      mediaRecorderRef.current = new MediaRecorder(stream, { mimeType: "audio/webm" });
      audioChunksRef.current = [];

      mediaRecorderRef.current.ondataavailable = (e) => {
        if (e.data.size > 0) audioChunksRef.current.push(e.data);
      };

      mediaRecorderRef.current.onstop = async () => {
        const audioBlob = new Blob(audioChunksRef.current, { type: "audio/webm" });
        const reader = new FileReader();
        reader.onloadend = async () => {
          const base64 = (reader.result as string).split(",")[1];
          try {
            const result = await sttService.transcribe(base64, "es");
            if (sectionId && dictatingSection === sectionId) {
              const currentContent = watch(`sections.${sections.findIndex((s) => s.id === sectionId)}.content`) || "";
              setValue(`sections.${sections.findIndex((s) => s.id === sectionId)}.content`, currentContent + " " + result.text);
            } else {
              const currentReport = watch("report_text") || "";
              setValue("report_text", currentReport + " " + result.text);
            }
            toast.success("Dictado transcrito");
          } catch (error) {
            toast.error("Error en transcripción");
          }
        };
        reader.readAsDataURL(audioBlob);
        stream.getTracks().forEach((t) => t.stop());
      };

      // Audio level visualization
      const audioContext = new AudioContext();
      const source = audioContext.createMediaStreamSource(stream);
      const analyser = audioContext.createAnalyser();
      analyser.fftSize = 256;
      source.connect(analyser);
      const dataArray = new Uint8Array(analyser.frequencyBinCount);

      const updateLevel = () => {
        if (mediaRecorderRef.current?.state === "recording") {
          analyser.getByteFrequencyData(dataArray);
          const avg = dataArray.reduce((a, b) => a + b, 0) / dataArray.length;
          setAudioLevel(Math.min(100, (avg / 128) * 100));
          animationFrameRef.current = requestAnimationFrame(updateLevel);
        }
      };
      updateLevel();

      mediaRecorderRef.current.start(100);
      setDictating(true);
      setDictatingSection(sectionId || null);
      toast.info(sectionId ? "Dictando para esta sección..." : "Dictando para reporte general...");
    } catch (error) {
      toast.error("No se pudo acceder al micrófono");
    }
  };

  const stopDictation = () => {
    if (mediaRecorderRef.current?.state === "recording") {
      mediaRecorderRef.current.stop();
    }
    if (animationFrameRef.current) {
      cancelAnimationFrame(animationFrameRef.current);
    }
    setDictating(false);
    setDictatingSection(null);
    setAudioLevel(0);
  };

  const toggleDictation = (sectionId?: string) => {
    if (dictating) stopDictation();
    else startDictation(sectionId);
  };

  const onSubmit = async (data: StudyForm) => {
    setSaving(true);
    try {
      const reportText = buildReportText() || data.report_text;
      const structuredData = (watch("sections") || []).reduce((acc, s) => {
        acc[s.id] = s.content;
        return acc;
      }, {} as Record<string, any>);

      const payload = {
        ...data,
        report_text: reportText,
        structured_data: structuredData,
        template_id: data.template_id || null,
      };

      if (isEditing && id) {
        await studyService.updateStudy(id, payload);
        toast.success("Estudio actualizado");
      } else {
        const newStudy = await studyService.createStudy(payload);
        toast.success("Estudio creado");
        navigate(`/studies/${newStudy.id}`);
      }
    } catch (error: any) {
      toast.error(error.response?.data?.detail || "Error guardando estudio");
    } finally {
      setSaving(false);
    }
  };

  const handleStatusChange = async (newStatus: StudyStatus) => {
    if (!isEditing || !id) return;
    try {
      await studyService.updateStudy(id, { status: newStatus });
      toast.success(`Estado cambiado a ${newStatus}`);
    } catch (error) {
      toast.error("Error cambiando estado");
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="animate-spin rounded-full h-12 w-12 border-4 border-primary-500 border-t-transparent" />
      </div>
    );
  }

  return (
    <div className="max-w-6xl mx-auto space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div className="flex items-center gap-4">
          <button onClick={() => navigate("/studies")} className="p-2 text-gray-400 hover:text-gray-600">
            <RotateCcw size={20} />
          </button>
          <div>
            <h1 className="text-2xl font-bold text-gray-900">
              {isEditing ? "Editar Estudio" : "Nuevo Estudio"}
            </h1>
            <p className="text-gray-500">
              {isEditing ? `Acceso: ${watch("accession_number")}` : "Complete los datos del estudio"}
            </p>
          </div>
        </div>
        <div className="flex gap-2">
          {isEditing && (
            <div className="flex items-center gap-2">
              <select
                value={watch("status") || "borrador"}
                onChange={(e) => handleStatusChange(e.target.value as StudyStatus)}
                className="px-3 py-2 border border-gray-200 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-primary-500"
              >
                <option value="borrador">Borrador</option>
                <option value="dictado">Dictado</option>
                <option value="en_revision">En revisión</option>
                <option value="firmado">Firmado</option>
                <option value="entregado">Entregado</option>
              </select>
            </div>
          )}
          {isEditing && id && (
            <div className="flex items-center gap-1">
              <button
                type="button"
                onClick={() => window.open(`/api/v1/studies/${id}/pdf`, '_blank')}
                className="p-2 text-gray-400 hover:text-blue-600 hover:bg-blue-50 rounded"
                title="Ver PDF / Imprimir"
              >
                <Printer size={18} />
              </button>
              <button
                type="button"
                onClick={async () => {
                  try {
                    const response = await studyService.downloadPdf(id);
                    const blob = response.data;
                    const url = window.URL.createObjectURL(blob);
                    const a = document.createElement('a');
                    a.href = url;
                    a.download = `informe-${watch("accession_number")}.pdf`;
                    a.click();
                    window.URL.revokeObjectURL(url);
                  } catch (error) {
                    toast.error("Error descargando PDF");
                  }
                }}
                className="p-2 text-gray-400 hover:text-green-600 hover:bg-green-50 rounded"
                title="Descargar PDF"
              >
                <Download size={18} />
              </button>
            </div>
          )}
          <button
            type="submit"
            form="study-form"
            disabled={saving}
            className="btn-primary flex items-center gap-2"
          >
            {saving ? <Loader2 size={18} className="animate-spin" /> : <Save size={18} />}
            {saving ? "Guardando..." : "Guardar"}
          </button>
        </div>
      </div>

      {/* Tabs */}
      {isEditing && (
        <div className="bg-white rounded-xl border border-gray-100 shadow-sm">
          <div className="border-b border-gray-100">
            <nav className="flex gap-0" aria-label="Tabs">
              <button
                type="button"
                onClick={() => setActiveTab("form")}
                className={`flex items-center gap-2 px-4 py-3 text-sm font-medium border-b-2 transition-colors ${
                  activeTab === "form"
                    ? "border-primary-500 text-primary-600"
                    : "border-transparent text-gray-500 hover:text-gray-700 hover:bg-gray-50"
                }`}
              >
                <Stethoscope size={16} />
                <span>Formulario</span>
              </button>
              <button
                type="button"
                onClick={() => setActiveTab("history")}
                className={`flex items-center gap-2 px-4 py-3 text-sm font-medium border-b-2 transition-colors ${
                  activeTab === "history"
                    ? "border-primary-500 text-primary-600"
                    : "border-transparent text-gray-500 hover:text-gray-700 hover:bg-gray-50"
                }`}
              >
                <History size={16} />
                <span>Historial</span>
              </button>
            </nav>
          </div>
          <div className="p-4">
            {activeTab === "history" && (
              <div className="space-y-4">
                {auditLoading ? (
                  <div className="flex items-center justify-center py-12">
                    <div className="animate-spin rounded-full h-8 w-8 border-4 border-primary-500 border-t-transparent" />
                    <span className="ml-3 text-gray-500">Cargando historial...</span>
                  </div>
                ) : auditLogs.length === 0 ? (
                  <div className="text-center py-12">
                    <History size={48} className="mx-auto text-gray-300 mb-3" />
                    <p className="text-gray-500">No hay registros de auditoría para este estudio.</p>
                  </div>
                ) : (
                  <div className="overflow-x-auto">
                    <table className="w-full">
                      <thead>
                        <tr className="border-b border-gray-200">
                          <th className="px-4 py-3 text-left text-xs font-semibold text-gray-500 uppercase tracking-wider">Fecha / Hora</th>
                          <th className="px-4 py-3 text-left text-xs font-semibold text-gray-500 uppercase tracking-wider">Usuario</th>
                          <th className="px-4 py-3 text-left text-xs font-semibold text-gray-500 uppercase tracking-wider">Acción</th>
                          <th className="px-4 py-3 text-left text-xs font-semibold text-gray-500 uppercase tracking-wider">Cambios</th>
                          <th className="px-4 py-3 text-left text-xs font-semibold text-gray-500 uppercase tracking-wider">IP</th>
                        </tr>
                      </thead>
                      <tbody className="divide-y divide-gray-100">
                        {auditLogs.map((log) => (
                          <tr key={log.id} className="hover:bg-gray-50">
                            <td className="px-4 py-3 text-sm text-gray-900">
                              {format(parseISO(log.created_at), "dd MMM yyyy HH:mm", { locale: es })}
                            </td>
                            <td className="px-4 py-3 text-sm text-gray-900">
                              {log.user ? (
                                <div>
                                  <div className="font-medium">{log.user.full_name}</div>
                                  <div className="text-xs text-gray-500">@{log.user.username}</div>
                                </div>
                              ) : (
                                <span className="text-gray-400">Sistema</span>
                              )}
                            </td>
                            <td className="px-4 py-3">
                              <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-blue-100 text-blue-700">
                                {log.action}
                              </span>
                            </td>
                            <td className="px-4 py-3 text-sm text-gray-600 max-w-md">
                              {log.old_values || log.new_values ? (
                                <details className="cursor-pointer">
                                  <summary className="text-blue-600 hover:underline">Ver cambios</summary>
                                  <div className="mt-2 p-3 bg-gray-50 rounded-lg text-xs overflow-auto max-h-48">
                                    {log.old_values && (
                                      <div className="mb-2">
                                        <span className="font-medium text-red-600">Antes:</span>
                                        <pre className="mt-1 whitespace-pre-wrap font-mono">{JSON.stringify(log.old_values, null, 2)}</pre>
                                      </div>
                                    )}
                                    {log.new_values && (
                                      <div>
                                        <span className="font-medium text-green-600">Después:</span>
                                        <pre className="mt-1 whitespace-pre-wrap font-mono">{JSON.stringify(log.new_values, null, 2)}</pre>
                                      </div>
                                    )}
                                  </div>
                                </details>
                              ) : (
                                <span className="text-gray-400">—</span>
                              )}
                            </td>
                            <td className="px-4 py-3 text-sm text-gray-500 font-mono">
                              {log.ip_address || "—"}
                            </td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                )}
              </div>
            )}
          </div>
        </div>
      )}

      <form id="study-form" onSubmit={handleSubmit(onSubmit)} className="space-y-6">
        {/* Patient & Study Info */}
        <div className="bg-white rounded-xl border border-gray-100 shadow-sm p-6">
          <h2 className="text-lg font-semibold text-gray-900 mb-4 flex items-center gap-2">
            <Stethoscope size={20} className="text-primary-600" />
            Información del Estudio
          </h2>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
            <div className="lg:col-span-2">
              <label className="block text-sm font-medium text-gray-700 mb-1">Paciente *</label>
              <select
                {...register("patient_id")}
                className="w-full px-3 py-2 border border-gray-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
              >
                <option value="">Seleccionar paciente...</option>
                {patients.map((p) => (
                  <option key={p.id} value={p.id}>
                    {p.last_name}, {p.first_name} — MRN: {p.mrn} {p.ci ? `| CI: ${p.ci}` : ""}
                  </option>
                ))}
              </select>
              {errors.patient_id && <p className="mt-1 text-sm text-red-600">{errors.patient_id.message}</p>}
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Modalidad *</label>
              <select
                {...register("modality")}
                className="w-full px-3 py-2 border border-gray-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
              >
                <option value="CT">CT - Tomografía</option>
                <option value="MR">MR - Resonancia</option>
                <option value="CR">CR - Radiografía Computarizada</option>
                <option value="DX">DX - Radiografía Digital</option>
                <option value="MG">MG - Mamografía</option>
                <option value="US">US - Ultrasonido</option>
                <option value="XA">XA - Angiografía</option>
                <option value="RF">RF - Fluoroscopia</option>
              </select>
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Número de Acceso *</label>
              <input
                {...register("accession_number")}
                className="w-full px-3 py-2 border border-gray-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500 font-mono"
                placeholder="ACC-2026-001234"
              />
              {errors.accession_number && <p className="mt-1 text-sm text-red-600">{errors.accession_number.message}</p>}
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Médico Referente</label>
              <input
                {...register("referring_physician")}
                className="w-full px-3 py-2 border border-gray-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
                placeholder="Dr. Juan Pérez"
              />
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Descripción del Estudio</label>
              <input
                {...register("study_description")}
                className="w-full px-3 py-2 border border-gray-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
                placeholder="TAC de Tórax con contraste"
              />
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Parte Corporal</label>
              <input
                {...register("body_part")}
                className="w-full px-3 py-2 border border-gray-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
                placeholder="Tórax, Abdomen, Cráneo..."
              />
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Fecha</label>
              <input
                {...register("study_date")}
                type="date"
                className="w-full px-3 py-2 border border-gray-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
              />
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Hora</label>
              <input
                {...register("study_time")}
                type="time"
                className="w-full px-3 py-2 border border-gray-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
              />
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Prioridad</label>
              <select
                {...register("priority", { valueAsNumber: true })}
                className="w-full px-3 py-2 border border-gray-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
              >
                <option value={0}>Normal</option>
                <option value={1}>Urgente</option>
                <option value={2}>STAT</option>
              </select>
            </div>

            <div className="lg:col-span-2">
              <label className="block text-sm font-medium text-gray-700 mb-1">Plantilla</label>
              <select
                {...register("template_id")}
                onChange={(e) => handleTemplateChange(e.target.value || null)}
                className="w-full px-3 py-2 border border-gray-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
              >
                <option value="">Sin plantilla (reporte libre)</option>
                {filteredTemplates.map((t) => (
                  <option key={t.id} value={t.id}>
                    {t.name} ({t.modality}{t.body_part ? ` - ${t.body_part}` : ""})
                  </option>
                ))}
              </select>
            </div>
          </div>
        </div>

        {/* Report Sections */}
        <div className="bg-white rounded-xl border border-gray-100 shadow-sm p-6">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-lg font-semibold text-gray-900 flex items-center gap-2">
              <FileText size={20} className="text-primary-600" />
              Reporte Estructurado
            </h2>
            <div className="flex gap-2">
              <button
                type="button"
                onClick={() => append({ id: crypto.randomUUID(), label: "Nueva Sección", required: false, content: "", order: sections.length })}
                className="btn-secondary flex items-center gap-1 text-sm"
              >
                <Plus size={16} />
                Agregar Sección
              </button>
              {sections.length > 0 && (
                <button
                  type="button"
                  onClick={() => {
                    setValue("report_text", buildReportText());
                    toast.success("Secciones compiladas en reporte");
                  }}
                  className="btn-secondary flex items-center gap-1 text-sm"
                >
                  <Brain size={16} />
                  Compilar
                </button>
              )}
            </div>
          </div>

          {sections.length === 0 ? (
            <div className="text-center py-12 border-2 border-dashed border-gray-200 rounded-lg">
              <FileText size={48} className="mx-auto text-gray-300 mb-3" />
              <p className="text-gray-500">No hay secciones. Seleccione una plantilla o agregue secciones manualmente.</p>
            </div>
          ) : (
            <div className="space-y-4">
              {sections.map((section, index) => (
                <div key={section.id} className="border border-gray-200 rounded-xl overflow-hidden bg-gray-50/50">
                  <div className="flex items-start gap-3 p-4">
                    <div className="flex flex-col items-center gap-1 text-gray-400">
                      <button
                        type="button"
                        onClick={() => index > 0 && move(index, index - 1)}
                        disabled={index === 0}
                        className="p-1 hover:text-primary-600 disabled:opacity-30"
                      >
                        <ArrowUpDown size={16} />
                      </button>
                      <button
                        type="button"
                        onClick={() => index < sections.length - 1 && move(index, index + 1)}
                        disabled={index === sections.length - 1}
                        className="p-1 hover:text-primary-600 disabled:opacity-30"
                      >
                        <ArrowUpDown size={16} className="rotate-180" />
                      </button>
                    </div>

                    <div className="flex-1 min-w-0">
                      <div className="flex items-center gap-2 mb-2">
                        <input
                          {...register(`sections.${index}.label`)}
                          className="flex-1 px-3 py-2 border border-gray-200 rounded-lg text-sm font-medium focus:outline-none focus:ring-2 focus:ring-primary-500"
                          placeholder="Título de la sección"
                        />
                        <label className="flex items-center gap-1 text-sm text-gray-600">
                          <input
                            {...register(`sections.${index}.required`)}
                            type="checkbox"
                            className="rounded border-gray-300 text-primary-600 focus:ring-primary-500"
                          />
                          Requerida
                        </label>
                        <button
                          type="button"
                          onClick={() => remove(index)}
                          className="p-2 text-gray-400 hover:text-red-600 hover:bg-red-50 rounded-lg"
                        >
                          <Trash2 size={18} />
                        </button>
                      </div>

                      <textarea
                        {...register(`sections.${index}.content`)}
                        rows={4}
                        className="w-full px-3 py-2 border border-gray-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500 resize-y font-medium"
                        placeholder="Contenido de la sección..."
                      />
                      {errors.sections?.[index]?.content && (
                        <p className="mt-1 text-sm text-red-600">{errors.sections[index].content.message}</p>
                      )}

                      {/* Dictation button per section */}
                      <div className="mt-2 flex items-center gap-2">
                        <button
                          type="button"
                          onClick={() => toggleDictation(section.id)}
                          disabled={dictating && dictatingSection !== section.id}
                          className={`flex items-center gap-2 px-3 py-1.5 rounded-lg text-sm font-medium transition-all ${
                            dictating && dictatingSection === section.id
                              ? "dictation-active"
                              : "bg-gray-100 text-gray-700 hover:bg-gray-200"
                          }`}
                        >
                          {dictating && dictatingSection === section.id ? <MicOff size={16} /> : <Mic size={16} />}
                          <span>{dictating && dictatingSection === section.id ? "Detener" : "Dictar"}</span>
                        </button>
                        {dictating && dictatingSection === section.id && (
                          <div className="flex items-center gap-2 flex-1 max-w-xs">
                            <div className="flex-1 h-2 bg-gray-200 rounded-full overflow-hidden">
                              <div
                                className="h-full bg-red-500 transition-all duration-100"
                                style={{ width: `${audioLevel}%` }}
                              />
                            </div>
                            <span className="text-xs text-gray-500 font-mono">{Math.round(audioLevel)}%</span>
                          </div>
                        )}
                      </div>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          )}

          {/* Free text report fallback */}
          <div className="mt-6 pt-6 border-t border-gray-100">
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Reporte Libre (se usa si no hay secciones estructuradas)
            </label>
            <textarea
              {...register("report_text")}
              rows={8}
              className="w-full px-3 py-2 border border-gray-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500 resize-y"
              placeholder="Redacte el informe completo aquí si no usa plantilla estructurada..."
            />
          </div>
        </div>
      </form>
    </div>
  );
}