import { useEffect, useState, useRef, useMemo } from "react";
import { useParams, useNavigate } from "react-router-dom";
import { useForm, useFieldArray } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import { studyService, patientService, templateService, apiService, userService } from "../services/api";
import {
  StudyStatus, TemplateResponse, PatientResponse, TemplateSection, UserRole, UserResponse,
  StudyCommentResponse, StudyResponse,
} from "../types";
import { statusConfig } from "../constants/statusConfig";
import {
  Save,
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
  Copy,
  UserPlus,
  Send,
  CheckCircle,
  XCircle,
  AlertCircle,
  ArrowLeft,
  Search,
  X,
  Eye,
  MessageSquare,
  UserCheck,
  ClipboardList,
  Archive,
} from "lucide-react";
import { PageHeader } from "../components/PageHeader";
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
  placeholder: z.string().optional(),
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
  reviewer_id: z.string().uuid().optional().nullable(),
  report_text: z.string().optional(),
  structured_data: z.record(z.any()).optional(),
  status: z.enum(["recibido", "revisado", "aprobado"]).optional(),
  sections: z.array(sectionSchema).optional(),
});

type StudyForm = z.infer<typeof studySchema>;

export function StudyEditorPage() {
  const { id } = useParams();
  const navigate = useNavigate();
  const isEditing = Boolean(id);
  const [patients, setPatients] = useState<PatientResponse[]>([]);
  const [templates, setTemplates] = useState<TemplateResponse[]>([]);
  const [specialists, setSpecialists] = useState<UserResponse[]>([]);
  const [selectedTemplate, setSelectedTemplate] = useState<TemplateResponse | null>(null);
  const [loadedPatient, setLoadedPatient] = useState<PatientResponse | null>(null); // Patient from study response
  const [loading, setLoading] = useState(false);
  const [saving, setSaving] = useState(false);
  const [activeTab, setActiveTab] = useState<"form" | "history" | "comments">("form");
  const [auditLogs, setAuditLogs] = useState<AuditLog[]>([]);
  const [auditLoading, setAuditLoading] = useState(false);
  const [currentUserRole, setCurrentUserRole] = useState<UserRole | null>(null);
  const [studyReviewerId, setStudyReviewerId] = useState<string | null>(null);
  const [studyReviewerName, setStudyReviewerName] = useState<string>("");
  const [studyAuthorId, setStudyAuthorId] = useState<string | null>(null);
  const [studyAuthorIsSystem, setStudyAuthorIsSystem] = useState(false);
  const [reviewNotes, setReviewNotes] = useState<string | null>(null);
  const [templateSearch, setTemplateSearch] = useState<string>("");
  const [studyAssigneeId, setStudyAssigneeId] = useState<string | null>(null);
  const [studyAssigneeName, setStudyAssigneeName] = useState<string>("");

  // Comentarios internos
  const [comments, setComments] = useState<StudyCommentResponse[]>([]);
  const [commentsLoading, setCommentsLoading] = useState(false);
  const [commentText, setCommentText] = useState("");
  const [commentSubmitting, setCommentSubmitting] = useState(false);

  // Estudios previos del paciente
  const [previousStudies, setPreviousStudies] = useState<StudyResponse[]>([]);
  const [previousLoading, setPreviousLoading] = useState(false);
  const [showPrevious, setShowPrevious] = useState(true);

  // Reasignación con motivo
  const [showReassignModal, setShowReassignModal] = useState(false);
  const [reassignUserId, setReassignUserId] = useState("");
  const [reassignReason, setReassignReason] = useState("");
  const [reassigning, setReassigning] = useState(false);

  // Autoguardado / borrador local
  const [draftSavedAt, setDraftSavedAt] = useState<string | null>(null);
  const [draftRestoredAt, setDraftRestoredAt] = useState<string | null>(null);
  const hydratedDraftRef = useRef(false);
  const draftTimerRef = useRef<number | null>(null);
  const draftKey = id ? `radreport_draft_study_${id}` : "radreport_draft_study_new";

  // Ref for current user ID
  const currentUserIdRef = useRef<string | null>(null);
  // Última modalidad vista para limpiar la plantilla al cambiarla
  const lastModalityRef = useRef<string | null>(null);

  // Load current user role and ID
  useEffect(() => {
    const loadUserRole = async () => {
      try {
        const me = await apiService.getMe();
        setCurrentUserRole(me.role);
        currentUserIdRef.current = me.id;
      } catch (error) {
        console.error("Error loading user role:", error);
      }
    };
    loadUserRole();
  }, []);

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

  // Estado y permisos según el flujo RECIBIDO -> REVISADO -> APROBADO
  const currentStatus = watch("status");
  const isAdmin = currentUserRole === "admin";
  const isSpecialist = currentUserRole === "especialista";
  const isResidentOrTecnico = currentUserRole === "residente" || currentUserRole === "tecnico";
  const isSpecialistOrAdmin = isSpecialist || isAdmin;
  const isAuthor = Boolean(studyAuthorId && currentUserIdRef.current && studyAuthorId === currentUserIdRef.current);
  const canEditContent = !isEditing || (
    currentStatus === "recibido"
      ? (isAdmin || isAuthor || (studyAuthorIsSystem && (isResidentOrTecnico || isSpecialist)))
      : currentStatus === "revisado"
        ? isSpecialistOrAdmin
        : false
  );
  const canReviewThis = isSpecialistOrAdmin && (isAdmin || !studyReviewerId || studyReviewerId === currentUserIdRef.current);
  const canUnapprove = isAdmin || (isSpecialist && Boolean(studyReviewerId) && studyReviewerId === currentUserIdRef.current);
  const isApproved = currentStatus === "aprobado";

  // Filter templates by selected modality
  const currentModality = watch("modality");
  const currentBodyPart = watch("body_part");
  const templateId = watch("template_id");
  const filteredTemplates = useMemo(
    () => templates.filter((t) => t.modality === currentModality),
    [templates, currentModality]
  );

  // Get selected patient info for display (when editing)
  // Priority: 1) patient from loaded study (loadedPatient), 2) from patients list
  const selectedPatient = useMemo(() => {
    // When editing, use the patient loaded with the study (has full data)
    if (isEditing && loadedPatient) {
      return loadedPatient;
    }
    // Fallback: find in patients list (for new studies or if not loaded)
    const patientId = watch("patient_id");
    if (!patientId) return null;
    return patients.find((p) => p.id === patientId) || null;
  }, [patients, isEditing, loadedPatient, watch("patient_id")]); // watch() estable en deps

  // Reset template whenever the selected modality actually changes
  useEffect(() => {
    if (!currentModality) return;
    if (lastModalityRef.current === null) {
      lastModalityRef.current = currentModality;
      return;
    }
    if (lastModalityRef.current === currentModality) return;
    lastModalityRef.current = currentModality;
    setSelectedTemplate(null);
    setValue("template_id", null);
    setValue("sections", []);
    setTemplateSearch("");
  }, [currentModality, setValue]);

  // Watch reviewer_id changes from form and update state for UI
  useEffect(() => {
    const subscription = watch((value, { name }) => {
      if (name === "reviewer_id") {
        setStudyReviewerId(value.reviewer_id || null);
      }
    });
    return () => subscription.unsubscribe();
  }, [watch]);

  // Load patients and templates
  useEffect(() => {
    const loadRefData = async () => {
      try {
        const [patientsRes, templatesRes] = await Promise.all([
          patientService.getPatients({ limit: 100 }),
          templateService.getAllTemplates({ is_active: true }),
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

  // Aplicar la respuesta del estudio al formulario y al estado de UI
  const applyStudyData = (study: any, catalogTemplates: TemplateResponse[] = templates) => {
    setStudyReviewerId(study.reviewer_id || null);
    setStudyReviewerName(study.reviewer?.full_name || study.referring_physician || "");
    setStudyAuthorId(study.author_id || null);
    setStudyAuthorIsSystem(Boolean(study.is_author_system));
    setReviewNotes(study.review_notes || null);
    setStudyAssigneeId(study.assignee_id || null);
    setStudyAssigneeName(study.assignee?.full_name || "");

    if (study.patient) {
      setLoadedPatient(study.patient);
    }
    lastModalityRef.current = study.modality;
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
      reviewer_id: study.reviewer_id || null,
      report_text: study.report_text || "",
      structured_data: study.structured_data || {},
      status: study.status,
    });

    const resolvedTemplate =
      catalogTemplates.find((template) => template.id === study.template_id) ||
      study.template ||
      null;

    if (resolvedTemplate) {
      setSelectedTemplate(resolvedTemplate);
      const structuredData = study.structured_data || {};
      const hasSavedSectionContent = Object.values(structuredData).some(
        (value) => String(value ?? "").trim().length > 0
      );
      const sectionsData = resolvedTemplate.sections.map((s: TemplateSection, idx: number) => ({
        id: s.id,
        label: s.label,
        required: s.required,
        // Si el estudio aún no contiene dictado, convertir la guía de la plantilla
        // en contenido editable. Si ya hay dictado, respetar incluso las secciones vacías.
        content: hasSavedSectionContent && Object.prototype.hasOwnProperty.call(structuredData, s.id)
          ? String(structuredData[s.id] ?? "")
          : (s.default_text?.trim() ? s.default_text : (s.placeholder || "")),
        placeholder: s.placeholder || "",
        order: idx,
      }));
      setValue("sections", sectionsData);
    } else {
      setSelectedTemplate(null);
      setValue("sections", []);
    }
  };

  const reloadStudy = async () => {
    if (!id) return;
    const study = await studyService.getStudy(id);
    // Evitar que el reset programático del formulario genere un borrador local nuevo
    hydratedDraftRef.current = false;
    applyStudyData(study);
    window.setTimeout(() => { hydratedDraftRef.current = true; }, 0);
  };

  const loadComments = async () => {
    if (!id) return;
    setCommentsLoading(true);
    try {
      const data = await studyService.getComments(id);
      setComments(Array.isArray(data) ? data : []);
    } catch {
      // silencioso: los comentarios son complementarios
    } finally {
      setCommentsLoading(false);
    }
  };

  const loadPreviousStudies = async (patientId: string, modality?: string) => {
    setPreviousLoading(true);
    setPreviousStudies([]);
    try {
      const res = await studyService.getStudies({
        patient_id: patientId,
        limit: 8,
        ...(modality ? { modality } : {}),
      });
      const items: StudyResponse[] = res.items || [];
      setPreviousStudies(items.filter((s) => s.id !== id));
    } catch {
      setPreviousStudies([]);
    } finally {
      setPreviousLoading(false);
    }
  };

  // Autoguardado local del editor (debounce)
  useEffect(() => {
    if (!isEditing || !id) return;
    const subscription = watch((values) => {
      if (!hydratedDraftRef.current) return;
      if (draftTimerRef.current) window.clearTimeout(draftTimerRef.current);
      draftTimerRef.current = window.setTimeout(() => {
        try {
          const savedAt = new Date().toISOString();
          localStorage.setItem(draftKey, JSON.stringify({ savedAt, values }));
          setDraftSavedAt(savedAt);
        } catch (e) {
          console.warn("No se pudo guardar el borrador local:", e);
        }
      }, 900);
    });
    return () => {
      subscription.unsubscribe();
      if (draftTimerRef.current) window.clearTimeout(draftTimerRef.current);
    };
  }, [watch, isEditing, id, draftKey]);

  const clearDraft = () => {
    if (draftTimerRef.current) {
      window.clearTimeout(draftTimerRef.current);
      draftTimerRef.current = null;
    }
    try {
      localStorage.removeItem(draftKey);
    } catch {}
    setDraftSavedAt(null);
    setDraftRestoredAt(null);
  };

  const handleDiscardDraft = async () => {
    clearDraft();
    hydratedDraftRef.current = false;
    setDraftRestoredAt(null);
    await reloadStudy();
    window.setTimeout(() => { hydratedDraftRef.current = true; }, 0);
    toast.success("Borrador descartado; se restauró la versión guardada en el servidor");
  };

  // Cargar estudios previos cuando cambia el paciente
  const watchedPatientId = watch("patient_id");
  useEffect(() => {
    if (isEditing && watchedPatientId && currentModality) {
      loadPreviousStudies(watchedPatientId, currentModality);
    }
  }, [watchedPatientId, isEditing, currentModality]);

  // Load study if editing
  const studyLoadedRef = useRef<string | null>(null);
  
  useEffect(() => {
    if (isEditing && id && studyLoadedRef.current !== id) {
      studyLoadedRef.current = id;
      const loadStudy = async () => {
        setLoading(true);
        try {
          const [study, specs, templateResult] = await Promise.all([
            studyService.getStudy(id),
            userService.getSpecialists(),
            templateService.getAllTemplates({ is_active: true }),
          ]);
          setSpecialists(specs);
          let availableTemplates = templateResult.items || [];
          if (study.template_id && !availableTemplates.some((template) => template.id === study.template_id)) {
            try {
              // También resolver plantillas oficiales retiradas y plantillas personalizadas archivadas
              // que siguen referenciadas por informes históricos.
              const historicalTemplate = await templateService.getTemplate(study.template_id);
              availableTemplates = [...availableTemplates, historicalTemplate];
            } catch {
              // El informe conserva sus datos estructurados aunque la plantilla ya no exista.
            }
          }
          setTemplates(availableTemplates);
          applyStudyData(study, availableTemplates);

          // Recuperar borrador local si es más reciente que el estudio guardado
          hydratedDraftRef.current = false;
          try {
            const rawDraft = localStorage.getItem(`radreport_draft_study_${id}`);
            if (rawDraft) {
              const draft = JSON.parse(rawDraft);
              const draftTime = draft?.savedAt ? new Date(draft.savedAt).getTime() : 0;
              // El backend devuelve fechas UTC sin zona horaria; interpretarlas como UTC
              const serverUpdatedAt = String(study.updated_at || "");
              const hasTimezone = /(?:Z|[+-]\d{2}:?\d{2})$/i.test(serverUpdatedAt);
              const serverTime = serverUpdatedAt
                ? new Date(hasTimezone ? serverUpdatedAt : `${serverUpdatedAt}Z`).getTime()
                : 0;
              if (draft?.values && draftTime > serverTime) {
                const draftModality = draft.values.modality || study.modality;
                lastModalityRef.current = draftModality;
                reset({ ...draft.values });
                const draftTemplate = draft.values.template_id
                  ? availableTemplates.find((template) => template.id === draft.values.template_id) || null
                  : null;
                setSelectedTemplate(draftTemplate);
                if (Array.isArray(draft.values.sections)) {
                  setValue("sections", draft.values.sections);
                }
                setDraftSavedAt(draft.savedAt);
                setDraftRestoredAt(draft.savedAt);
                toast.info("Se recuperó un borrador local más reciente");
              }
            }
          } catch (e) {
            console.warn("No se pudo leer el borrador local:", e);
          }
          window.setTimeout(() => { hydratedDraftRef.current = true; }, 0);

          // Cargar comentarios internos (los estudios previos los gestiona el efecto de paciente/modalidad)
          loadComments();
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
      setLoadedPatient(null);
    }
  }, [id, isEditing, reset, navigate]);

  // Handle template change
  const handleTemplateChange = async (templateId: string | null) => {
    if (!templateId) {
      setSelectedTemplate(null);
      setValue("sections", []);
      setTemplateSearch("");
      return;
    }
    const template = templates.find((t) => t.id === templateId);
    if (template) {
      setSelectedTemplate(template);
      setTemplateSearch("");
      const newSections = template.sections.map((s, idx) => ({
        id: s.id,
        label: s.label,
        required: s.required,
        // La guía de la plantilla es el punto de partida editable del informe.
        content: s.default_text?.trim() ? s.default_text : (s.placeholder || ""),
        placeholder: s.placeholder || "",
        order: idx,
      }));
      setValue("sections", newSections);
    }
  };

  // Build report text from sections
  const buildReportText = () => {
    const sectionValues = [...(watch("sections") || [])];
    return sectionValues
      .sort((a, b) => a.order - b.order)
      .map((s) => `${s.label.toUpperCase()}:\n${s.content}\n`)
      .join("\n");
  };

  const buildStudyPayload = (data: StudyForm) => {
    const reportText = buildReportText() || data.report_text;
    const sectionValues = watch("sections") || [];
    const structuredData = sectionValues.length > 0
      ? sectionValues.reduce((acc, s) => {
          acc[s.id] = s.content;
          return acc;
        }, {} as Record<string, any>)
      : (data.structured_data || {});

    // NO enviar status al guardar contenido - solo cambia explícitamente con las acciones de estado
    const { status: _status, ...payloadData } = data;
    return {
      ...payloadData,
      report_text: reportText,
      structured_data: structuredData,
      template_id: data.template_id || null,
    };
  };

  const validateReportBeforeTransition = (): boolean => {
    const values = watch();
    const sectionValues = (values.sections || []) as NonNullable<StudyForm["sections"]>;
    const hasSectionContent = sectionValues.some((s) => (s.content || "").trim().length > 0);
    const hasFreeText = (values.report_text || "").trim().length > 0;
    if (!hasSectionContent && !hasFreeText) {
      toast.error("El estudio debe tener un informe antes de revisarse o aprobarse");
      return false;
    }
    const missing = sectionValues.filter((s) => s.required && !(s.content || "").trim());
    if (missing.length > 0) {
      toast.error(`Complete las secciones requeridas: ${missing.map((s) => s.label).join(", ")}`);
      return false;
    }
    return true;
  };

  const onSubmit = async (data: StudyForm) => {
    if (isEditing && !canEditContent) return;
    setSaving(true);
    try {
      const payload = buildStudyPayload(data);
      if (isEditing && id) {
        await studyService.updateStudy(id, payload);
        clearDraft();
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

  const transitionStudy = async (newStatus: StudyStatus, extra: Record<string, any>, successMessage: string) => {
    if (!isEditing || !id) return;
    if ((newStatus === "revisado" || newStatus === "aprobado") && !validateReportBeforeTransition()) return;
    try {
      const payload = { ...buildStudyPayload(watch() as StudyForm), ...extra, status: newStatus };
      await studyService.updateStudy(id, payload);
      clearDraft();
      await reloadStudy();
      toast.success(successMessage);
    } catch (error: any) {
      toast.error(error.response?.data?.detail || "Error cambiando estado del estudio");
    }
  };

  const handleMarkRevisado = () =>
    transitionStudy("revisado", {}, "Estudio marcado como revisado. Pendiente de aprobación del especialista");

  const handleApprove = () =>
    transitionStudy("aprobado", {}, "Estudio aprobado");

  const handleReturn = async () => {
    if (!isEditing || !id) return;
    const notes = window.prompt("Observaciones para devolver el estudio al autor:", reviewNotes || "");
    if (notes === null) return;
    try {
      await studyService.updateStudy(id, { status: "recibido", review_notes: notes.trim() || "Devuelto para correcciones" });
      await reloadStudy();
      toast.success("Estudio devuelto al autor");
    } catch (error: any) {
      toast.error(error.response?.data?.detail || "Error devolviendo el estudio");
    }
  };

  const handleUnapprove = async () => {
    if (!isEditing || !id) return;
    try {
      await studyService.updateStudy(id, { status: "revisado" });
      await reloadStudy();
      toast.success("Aprobación deshecha, el estudio vuelve a 'Revisado'");
    } catch (error: any) {
      toast.error(error.response?.data?.detail || "Error deshaciendo la aprobación");
    }
  };

  // Handler functions for new buttons
  const handlePrint = async () => {
    if (!id) return;
    try {
      const blob = await studyService.downloadPdf(id, false); // download=false for preview
      const url = window.URL.createObjectURL(blob);
      window.open(url, '_blank');
    } catch (error: any) {
      toast.error(error.response?.data?.detail || "Error abriendo PDF para imprimir");
    }
  };

  const handleDownloadPdf = async () => {
    if (!id) return;
    try {
      const blob = await studyService.downloadPdf(id, true);
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `informe-${watch("accession_number")}.pdf`;
      a.click();
      window.URL.revokeObjectURL(url);
    } catch (error: any) {
      if (error.response?.status === 403) {
        toast.error("El estudio debe estar aprobado para descargar el PDF.");
      } else {
        toast.error("Error descargando PDF");
      }
    }
  };

  const handleDuplicate = async () => {
    if (!id) return;
    try {
      const newStudy = await studyService.duplicateStudy(id);
      toast.success("Estudio duplicado");
      navigate(`/studies/${newStudy.id}`);
    } catch (error: any) {
      toast.error(error.response?.data?.detail || "Error duplicando estudio");
    }
  };

  const handleAssignMe = async () => {
    if (!id) return;
    try {
      const me = await apiService.getMe();
      await studyService.assignStudy(id, me.id, "Autoasignación");
      toast.success("Estudio asignado a usted");
      await reloadStudy();
    } catch (error: any) {
      toast.error(error.response?.data?.detail || "Error asignando estudio");
    }
  };

  const openReassignModal = () => {
    setReassignUserId(studyAssigneeId || "");
    setReassignReason("");
    setShowReassignModal(true);
  };

  const handleReassignSubmit = async () => {
    if (!id) return;
    if (!reassignUserId) {
      toast.error("Seleccione un especialista");
      return;
    }
    if (!reassignReason.trim()) {
      toast.error("Indique el motivo de la reasignación");
      return;
    }
    setReassigning(true);
    try {
      await studyService.assignStudy(id, reassignUserId, reassignReason.trim());
      await reloadStudy();
      setShowReassignModal(false);
      toast.success("Estudio reasignado");
    } catch (error: any) {
      toast.error(error.response?.data?.detail || "Error reasignando estudio");
    } finally {
      setReassigning(false);
    }
  };

  const handleAddComment = async () => {
    if (!id) return;
    const content = commentText.trim();
    if (!content) {
      toast.error("Escriba un comentario");
      return;
    }
    setCommentSubmitting(true);
    try {
      const created = await studyService.addComment(id, content);
      setComments((prev) => [...prev, created]);
      setCommentText("");
      toast.success("Comentario añadido");
    } catch (error: any) {
      toast.error(error.response?.data?.detail || "Error añadiendo comentario");
    } finally {
      setCommentSubmitting(false);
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
      <div className="flex items-start gap-2">
        <button
          onClick={() => navigate("/studies")}
          className="mt-1 h-10 w-10 shrink-0 inline-flex items-center justify-center rounded-xl border border-slate-200 bg-white text-slate-500 hover:text-slate-900 hover:bg-slate-50 shadow-sm transition-colors"
          title="Volver a estudios"
          aria-label="Volver a estudios"
        >
          <ArrowLeft size={18} />
        </button>
        <div className="flex-1 min-w-0">
          <PageHeader
            icon={<Stethoscope size={22} />}
            title={isEditing ? "Detalle del estudio" : "Nuevo estudio"}
            subtitle={
              isEditing
                ? `Acceso ${watch("accession_number")}${selectedPatient ? ` · ${selectedPatient.last_name}, ${selectedPatient.first_name}` : ""}`
                : "Complete los datos del estudio y redacte el informe"
            }
            actions={
              <>
                {isEditing && currentStatus && statusConfig[currentStatus] && (
                  <span className={`inline-flex items-center gap-1.5 px-3 py-2 rounded-xl text-sm font-medium ${statusConfig[currentStatus].color}`}>
                    {statusConfig[currentStatus].icon}
                    {statusConfig[currentStatus].label}
                  </span>
                )}
                {isEditing && id && (
                  <div className="flex items-center gap-1 rounded-xl border border-slate-200 bg-white p-1 shadow-sm">
                    {/* Imprimir y descargar PDF: desbloqueados solo en estado APROBADO */}
                    <button
                      type="button"
                      onClick={handlePrint}
                      disabled={!isApproved}
                      className={`p-2 rounded-lg transition-colors ${
                        isApproved
                          ? "text-slate-500 hover:text-blue-600 hover:bg-blue-50"
                          : "text-slate-300 cursor-not-allowed"
                      }`}
                      title={isApproved ? "Imprimir / Ver PDF" : "Disponible solo para estudios aprobados"}
                    >
                      <Printer size={18} />
                    </button>
                    <button
                      type="button"
                      onClick={handleDownloadPdf}
                      disabled={!isApproved}
                      className={`p-2 rounded-lg transition-colors ${
                        isApproved
                          ? "text-slate-500 hover:text-emerald-600 hover:bg-emerald-50"
                          : "text-slate-300 cursor-not-allowed"
                      }`}
                      title={isApproved ? "Descargar PDF" : "Disponible solo para estudios aprobados"}
                    >
                      <Download size={18} />
                    </button>
                    <span className="h-6 w-px bg-slate-200 mx-0.5" />
                    <button
                      type="button"
                      onClick={handleDuplicate}
                      className="p-2 text-slate-500 hover:text-violet-600 hover:bg-violet-50 rounded-lg transition-colors"
                      title="Duplicar estudio (crea nuevo con mismos datos)"
                    >
                      <Copy size={18} />
                    </button>
                    <button
                      type="button"
                      onClick={handleAssignMe}
                      className="p-2 text-slate-500 hover:text-indigo-600 hover:bg-indigo-50 rounded-lg transition-colors"
                      title={studyAssigneeId === currentUserIdRef.current ? "Este estudio ya está asignado a usted" : "Asignarme este estudio"}
                    >
                      <UserPlus size={18} />
                    </button>
                    {canReviewThis && (
                      <button
                        type="button"
                        onClick={openReassignModal}
                        className="p-2 text-slate-500 hover:text-indigo-600 hover:bg-indigo-50 rounded-lg transition-colors"
                        title="Asignar / reasignar con motivo"
                      >
                        <UserCheck size={18} />
                      </button>
                    )}

                    {/* Acciones según estado y rol (RECIBIDO -> REVISADO -> APROBADO) */}
                    {currentStatus === "recibido" && canEditContent && (isResidentOrTecnico || isSpecialistOrAdmin) && (
                      <>
                        <span className="h-6 w-px bg-slate-200 mx-0.5" />
                        <button
                          type="button"
                          onClick={handleMarkRevisado}
                          className="inline-flex items-center gap-1.5 px-2.5 py-2 text-xs font-semibold text-amber-700 hover:bg-amber-50 rounded-lg transition-colors"
                          title="Marcar como revisado (listo para aprobación del especialista)"
                        >
                          <Send size={16} />
                          Marcar revisado
                        </button>
                      </>
                    )}
                    {(currentStatus === "recibido" || currentStatus === "revisado") && canReviewThis && (
                      <>
                        <span className="h-6 w-px bg-slate-200 mx-0.5" />
                        <button
                          type="button"
                          onClick={handleApprove}
                          className="inline-flex items-center gap-1.5 px-2.5 py-2 text-xs font-semibold text-emerald-700 hover:bg-emerald-50 rounded-lg transition-colors"
                          title="Aprobar estudio (pasa a 'Aprobado')"
                        >
                          <CheckCircle size={16} />
                          Aprobar
                        </button>
                      </>
                    )}
                    {currentStatus === "revisado" && canReviewThis && (
                      <button
                        type="button"
                        onClick={handleReturn}
                        className="inline-flex items-center gap-1.5 px-2.5 py-2 text-xs font-semibold text-red-700 hover:bg-red-50 rounded-lg transition-colors"
                        title="Devolver al autor con observaciones"
                      >
                        <XCircle size={16} />
                        Devolver
                      </button>
                    )}
                    {currentStatus === "aprobado" && canUnapprove && (
                      <>
                        <span className="h-6 w-px bg-slate-200 mx-0.5" />
                        <button
                          type="button"
                          onClick={handleUnapprove}
                          className="inline-flex items-center gap-1.5 px-2.5 py-2 text-xs font-semibold text-amber-700 hover:bg-amber-50 rounded-lg transition-colors"
                          title="Deshacer aprobación (vuelve a 'Revisado')"
                        >
                          <RotateCcw size={16} />
                          Deshacer
                        </button>
                      </>
                    )}
                    {currentStatus === "revisado" && isResidentOrTecnico && (
                      <span className="flex items-center px-2.5 py-1.5 text-xs text-amber-700 bg-amber-50 rounded-lg gap-1.5">
                        <Clock size={12} />
                        Pendiente de aprobación
                      </span>
                    )}
                  </div>
                )}
                {canEditContent && (
                  <button
                    type="submit"
                    form="study-form"
                    disabled={saving}
                    className="btn-primary whitespace-nowrap"
                  >
                    {saving ? <Loader2 size={18} className="animate-spin" /> : <Save size={18} />}
                    {saving ? "Guardando..." : "Guardar"}
                  </button>
                )}
              </>
            }
          />
        </div>
      </div>

      {/* Autoguardado / borrador */}
      {isEditing && (draftSavedAt || draftRestoredAt) && (
        <div className={`rounded-xl border px-4 py-3 flex flex-col sm:flex-row sm:items-center sm:justify-between gap-2 text-sm ${
          draftRestoredAt
            ? "bg-amber-50 border-amber-200 text-amber-900"
            : "bg-slate-50 border-slate-200 text-slate-600"
        }`}>
          <div className="flex items-center gap-2">
            {draftRestoredAt ? <AlertCircle size={16} className="text-amber-600 shrink-0" /> : <Save size={15} className="text-slate-400 shrink-0" />}
            <span>
              {draftRestoredAt
                ? `Borrador local recuperado (${format(parseISO(draftRestoredAt), "dd/MM HH:mm", { locale: es })}). Revise el contenido antes de guardar.`
                : `Borrador guardado localmente a las ${format(parseISO(draftSavedAt!), "HH:mm:ss", { locale: es })}`}
            </span>
          </div>
          {draftRestoredAt && (
            <button type="button" onClick={handleDiscardDraft} className="btn-secondary text-xs self-start sm:self-auto">
              <RotateCcw size={14} />
              Descartar borrador
            </button>
          )}
        </div>
      )}

      {/* Tabs */}
      {isEditing && (
        <div className="bg-white rounded-2xl border border-slate-200/80 shadow-sm">
          <div className="border-b border-slate-100">
            <nav className="flex gap-0" aria-label="Tabs">
              <button
                type="button"
                onClick={() => setActiveTab("form")}
                className={`flex items-center gap-2 px-4 py-3 text-sm font-medium border-b-2 transition-colors ${
                  activeTab === "form"
                    ? "border-primary-500 text-primary-600"
                    : "border-transparent text-slate-500 hover:text-slate-700 hover:bg-slate-50"
                }`}
              >
                <Stethoscope size={16} />
                <span>Formulario</span>
              </button>
              <button
                type="button"
                onClick={() => setActiveTab("comments")}
                className={`flex items-center gap-2 px-4 py-3 text-sm font-medium border-b-2 transition-colors ${
                  activeTab === "comments"
                    ? "border-primary-500 text-primary-600"
                    : "border-transparent text-slate-500 hover:text-slate-700 hover:bg-slate-50"
                }`}
              >
                <MessageSquare size={16} />
                <span>Comentarios internos</span>
                {comments.length > 0 && (
                  <span className="inline-flex items-center justify-center min-w-[20px] h-5 px-1.5 rounded-full bg-slate-100 text-slate-600 text-[11px] font-semibold">
                    {comments.length}
                  </span>
                )}
              </button>
              <button
                type="button"
                onClick={() => setActiveTab("history")}
                className={`flex items-center gap-2 px-4 py-3 text-sm font-medium border-b-2 transition-colors ${
                  activeTab === "history"
                    ? "border-primary-500 text-primary-600"
                    : "border-transparent text-slate-500 hover:text-slate-700 hover:bg-slate-50"
                }`}
              >
                <History size={16} />
                <span>Historial</span>
              </button>
            </nav>
          </div>
          <div className="p-4">
            {activeTab === "comments" && (
              <div className="space-y-4">
                {commentsLoading ? (
                  <div className="flex items-center justify-center py-10 text-slate-500 gap-2">
                    <Loader2 size={18} className="animate-spin" /> Cargando comentarios…
                  </div>
                ) : comments.length === 0 ? (
                  <div className="text-center py-10">
                    <MessageSquare size={40} className="mx-auto text-slate-300 mb-2" />
                    <p className="text-sm text-slate-500">Aún no hay comentarios internos en este estudio.</p>
                  </div>
                ) : (
                  <div className="space-y-3">
                    {comments.map((comment) => (
                      <div key={comment.id} className="flex gap-3 rounded-xl border border-slate-200 bg-slate-50/50 p-3">
                        <div className="h-8 w-8 rounded-full bg-primary-100 text-primary-700 flex items-center justify-center text-xs font-semibold shrink-0">
                          {(comment.author?.full_name || "?").charAt(0).toUpperCase()}
                        </div>
                        <div className="min-w-0 flex-1">
                          <div className="flex flex-wrap items-center gap-x-2 gap-y-0.5">
                            <span className="text-sm font-medium text-slate-900">{comment.author?.full_name || "Usuario"}</span>
                            <span className="text-xs text-slate-400">
                              {format(parseISO(comment.created_at), "dd MMM yyyy HH:mm", { locale: es })}
                            </span>
                          </div>
                          <p className="text-sm text-slate-700 mt-1 whitespace-pre-wrap break-words">{comment.content}</p>
                        </div>
                      </div>
                    ))}
                  </div>
                )}
                <div className="border-t border-slate-100 pt-4">
                  <label className="block text-sm font-medium text-slate-700 mb-1">Nuevo comentario interno</label>
                  <textarea
                    value={commentText}
                    onChange={(e) => setCommentText(e.target.value)}
                    rows={3}
                    placeholder="Escriba una nota para el equipo (solo visible para usuarios autenticados)…"
                    className="w-full px-3 py-2 border border-slate-200 rounded-xl text-sm text-slate-800 placeholder:text-slate-400 focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-primary-500 resize-y"
                  />
                  <div className="flex justify-end mt-2">
                    <button
                      type="button"
                      onClick={handleAddComment}
                      disabled={commentSubmitting || !commentText.trim()}
                      className="btn-primary disabled:opacity-50"
                    >
                      {commentSubmitting ? <Loader2 size={16} className="animate-spin" /> : <Send size={16} />}
                      Publicar comentario
                    </button>
                  </div>
                </div>
              </div>
            )}
            {activeTab === "history" && (
              <div className="space-y-4">
                {auditLoading ? (
                  <div className="flex items-center justify-center py-12">
                    <div className="animate-spin rounded-full h-8 w-8 border-4 border-primary-500 border-t-transparent" />
                    <span className="ml-3 text-slate-500">Cargando historial...</span>
                  </div>
                ) : auditLogs.length === 0 ? (
                  <div className="text-center py-12">
                    <History size={48} className="mx-auto text-slate-300 mb-3" />
                    <p className="text-slate-500">No hay registros de auditoría para este estudio.</p>
                  </div>
                ) : (
                  <div className="overflow-x-auto">
                    <table className="w-full">
                      <thead>
                        <tr className="border-b border-slate-200">
                          <th className="px-4 py-3 text-left text-xs font-semibold text-slate-500 uppercase tracking-wider">Fecha / Hora</th>
                          <th className="px-4 py-3 text-left text-xs font-semibold text-slate-500 uppercase tracking-wider">Usuario</th>
                          <th className="px-4 py-3 text-left text-xs font-semibold text-slate-500 uppercase tracking-wider">Acción</th>
                          <th className="px-4 py-3 text-left text-xs font-semibold text-slate-500 uppercase tracking-wider">Cambios</th>
                          <th className="px-4 py-3 text-left text-xs font-semibold text-slate-500 uppercase tracking-wider">IP</th>
                        </tr>
                      </thead>
                      <tbody className="divide-y divide-slate-100">
                        {auditLogs.map((log) => (
                          <tr key={log.id} className="hover:bg-slate-50">
                            <td className="px-4 py-3 text-sm text-slate-900">
                              {format(parseISO(log.created_at), "dd MMM yyyy HH:mm", { locale: es })}
                            </td>
                            <td className="px-4 py-3 text-sm text-slate-900">
                              {log.user ? (
                                <div>
                                  <div className="font-medium">{log.user.full_name}</div>
                                  <div className="text-xs text-slate-500">@{log.user.username}</div>
                                </div>
                              ) : (
                                <span className="text-slate-400">Sistema</span>
                              )}
                            </td>
                            <td className="px-4 py-3">
                              <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-blue-100 text-blue-700">
                                {log.action}
                              </span>
                            </td>
                            <td className="px-4 py-3 text-sm text-slate-600 max-w-md">
                              {log.old_values || log.new_values ? (
                                <details className="cursor-pointer">
                                  <summary className="text-blue-600 hover:underline">Ver cambios</summary>
                                  <div className="mt-2 p-3 bg-slate-50 rounded-lg text-xs overflow-auto max-h-48">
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
                                <span className="text-slate-400">—</span>
                              )}
                            </td>
                            <td className="px-4 py-3 text-sm text-slate-500 font-mono">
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

      {isEditing && reviewNotes && (currentStatus === "recibido" || currentStatus === "revisado") && (
        <div className="bg-amber-50 border border-amber-200 text-amber-900 rounded-xl p-4 flex gap-3">
          <AlertCircle size={20} className="text-amber-600 shrink-0 mt-0.5" />
          <div>
            <p className="font-medium">Observaciones del especialista</p>
            <p className="text-sm mt-1 whitespace-pre-wrap">{reviewNotes}</p>
          </div>
        </div>
      )}

      {/* Estudios previos del paciente */}
      {isEditing && selectedPatient && (
        <div className="bg-white rounded-2xl border border-slate-200/80 shadow-sm">
          <button
            type="button"
            onClick={() => setShowPrevious((v) => !v)}
            className="w-full flex items-center justify-between px-5 py-4 text-left"
          >
            <span className="flex items-center gap-2 text-sm font-semibold text-slate-900">
              <Archive size={17} className="text-primary-600" />
              Estudios previos del paciente
              {currentModality && (
                <span className="inline-flex items-center rounded-full bg-primary-50 px-2 py-0.5 text-xs font-semibold text-primary-700">
                  {currentModality}
                </span>
              )}
              {!previousLoading && (
                <span className="inline-flex items-center rounded-full bg-slate-100 px-2 py-0.5 text-xs font-semibold text-slate-600">
                  {previousStudies.length}
                </span>
              )}
            </span>
            <span className="text-xs text-slate-500">{showPrevious ? "Ocultar" : "Mostrar"}</span>
          </button>
          {showPrevious && (
            <div className="px-5 pb-4">
              {previousLoading ? (
                <div className="flex items-center gap-2 text-sm text-slate-500 py-4">
                  <Loader2 size={16} className="animate-spin" /> Cargando estudios previos…
                </div>
              ) : previousStudies.length === 0 ? (
                <p className="text-sm text-slate-500 py-2">No hay otros estudios registrados para este paciente.</p>
              ) : (
                <div className="overflow-x-auto rounded-xl border border-slate-100">
                  <table className="w-full">
                    <thead>
                      <tr className="bg-slate-50 text-left text-xs font-semibold text-slate-500 uppercase tracking-wider">
                        <th className="px-3 py-2">Acceso</th>
                        <th className="px-3 py-2">Modalidad</th>
                        <th className="px-3 py-2">Descripción</th>
                        <th className="px-3 py-2">Fecha</th>
                        <th className="px-3 py-2">Estado</th>
                        <th className="px-3 py-2 text-right">Acción</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-slate-100">
                      {previousStudies.map((prev) => (
                        <tr key={prev.id} className="hover:bg-slate-50">
                          <td className="px-3 py-2 font-mono text-xs text-slate-900">{prev.accession_number}</td>
                          <td className="px-3 py-2">
                            <span className="px-2 py-0.5 rounded-full text-xs font-medium bg-primary-50 text-primary-700">{prev.modality}</span>
                          </td>
                          <td className="px-3 py-2 text-sm text-slate-600 truncate max-w-[240px]">{prev.study_description || "—"}</td>
                          <td className="px-3 py-2 text-xs text-slate-500">
                            {prev.study_date ? format(parseISO(prev.study_date), "dd/MM/yyyy", { locale: es }) : "—"}
                          </td>
                          <td className="px-3 py-2">
                            <span className={`inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-xs font-medium ${statusConfig[prev.status].color}`}>
                              {statusConfig[prev.status].icon}
                              {statusConfig[prev.status].label}
                            </span>
                          </td>
                          <td className="px-3 py-2 text-right">
                            <button
                              type="button"
                              onClick={() => navigate(`/studies/${prev.id}`)}
                              className="inline-flex items-center gap-1 text-xs font-medium text-primary-600 hover:text-primary-700"
                            >
                              <Eye size={14} /> Ver
                            </button>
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
      )}

      <form id="study-form" onSubmit={handleSubmit(onSubmit)} className="space-y-6">
        <fieldset disabled={!canEditContent} className="space-y-6 border-0 p-0 m-0 min-w-0">
        {/* Patient & Study Info */}
        <div className="bg-white rounded-2xl border border-slate-200/80 shadow-sm p-5 sm:p-6">
          <h2 className="text-lg font-semibold text-slate-900 mb-4 flex items-center gap-2">
            <Stethoscope size={20} className="text-primary-600" />
            Información del Estudio
          </h2>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
            <div className="lg:col-span-2">
              <label className="block text-sm font-medium text-slate-700 mb-1">Paciente *</label>
              {isEditing && selectedPatient ? (
                <div className="w-full px-3 py-2 border border-slate-200 rounded-lg bg-slate-50">
                  <p className="font-medium text-slate-900">
                    {selectedPatient.last_name}, {selectedPatient.first_name}
                  </p>
                  <p className="text-xs text-slate-500">
                    MRN: {selectedPatient.mrn} {selectedPatient.ci ? `| CI: ${selectedPatient.ci}` : ""}
                  </p>
                  <input type="hidden" {...register("patient_id")} />
                </div>
              ) : (
                <select
                  {...register("patient_id")}
                  className="w-full px-3 py-2 border border-slate-200 rounded-xl focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
                >
                  <option value="">Seleccionar paciente...</option>
                  {patients.map((p) => (
                    <option key={p.id} value={p.id}>
                      {p.last_name}, {p.first_name} — MRN: {p.mrn} {p.ci ? `| CI: ${p.ci}` : ""}
                    </option>
                  ))}
                </select>
              )}
              {errors.patient_id && <p className="mt-1 text-sm text-red-600">{errors.patient_id.message}</p>}
            </div>

            <div>
              <label className="block text-sm font-medium text-slate-700 mb-1">Modalidad *</label>
              <select
                {...register("modality")}
                className="w-full px-3 py-2 border border-slate-200 rounded-xl focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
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
              <label className="block text-sm font-medium text-slate-700 mb-1">Número de Acceso *</label>
              <input
                {...register("accession_number")}
                className="w-full px-3 py-2 border border-slate-200 rounded-xl focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-primary-500 font-mono"
                placeholder="ACC-2026-001234"
              />
              {errors.accession_number && <p className="mt-1 text-sm text-red-600">{errors.accession_number.message}</p>}
            </div>

            <div>
              <label className="block text-sm font-medium text-slate-700 mb-1">Médico Referente</label>
              {(() => {
                const currentReviewerId = studyReviewerId;
                const canAssignReferrer = isResidentOrTecnico && currentStatus === "recibido" && canEditContent;
                const assignedInList = specialists.some((s) => s.id === currentReviewerId);
                const assignedFallbackName = studyReviewerName || "Especialista asignado";

                return (
                  <select
                    {...register("reviewer_id")}
                    disabled={!canAssignReferrer}
                    title={canAssignReferrer ? undefined : "El médico referente se asigna automáticamente al especialista que aprueba"}
                    className={`w-full px-3 py-2 border border-slate-200 rounded-xl focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-primary-500 ${
                      canAssignReferrer ? "" : "bg-slate-50 text-slate-600 cursor-not-allowed"
                    }`}
                  >
                    <option value="">— Seleccionar especialista —</option>
                    {currentReviewerId && !assignedInList && (
                      <option value={currentReviewerId}>{assignedFallbackName}</option>
                    )}
                    {specialists.map((s) => (
                      <option key={s.id} value={s.id}>
                        {s.full_name}
                      </option>
                    ))}
                  </select>
                );
              })()}
            </div>

            <div>
              <label className="block text-sm font-medium text-slate-700 mb-1">Descripción del Estudio</label>
              <input
                {...register("study_description")}
                className="w-full px-3 py-2 border border-slate-200 rounded-xl focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
                placeholder="TAC de Tórax con contraste"
              />
            </div>

            <div>
              <label className="block text-sm font-medium text-slate-700 mb-1">Parte Corporal</label>
              <input
                {...register("body_part")}
                className="w-full px-3 py-2 border border-slate-200 rounded-xl focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
                placeholder="Tórax, Abdomen, Cráneo..."
              />
            </div>

            <div>
              <label className="block text-sm font-medium text-slate-700 mb-1">Fecha</label>
              <input
                {...register("study_date")}
                type="date"
                className="w-full px-3 py-2 border border-slate-200 rounded-xl focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
              />
            </div>

            <div>
              <label className="block text-sm font-medium text-slate-700 mb-1">Hora</label>
              <input
                {...register("study_time")}
                type="time"
                className="w-full px-3 py-2 border border-slate-200 rounded-xl focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
              />
            </div>

            <div>
              <label className="block text-sm font-medium text-slate-700 mb-1">Prioridad</label>
              <select
                {...register("priority", { valueAsNumber: true })}
                className="w-full px-3 py-2 border border-slate-200 rounded-xl focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
              >
                <option value={0}>Normal</option>
                <option value={1}>Urgente</option>
                <option value={2}>STAT</option>
              </select>
            </div>

            <div className="lg:col-span-2">
              <label className="block text-sm font-medium text-slate-700 mb-1">Plantilla</label>
              {/* Search input for templates */}
              <div className="relative mb-2">
                <Search className="absolute left-3 top-1/2 -translate-y-1/2 text-slate-400 w-4 h-4" />
                <input
                  type="text"
                  placeholder="Buscar plantilla por nombre..."
                  value={templateSearch}
                  onChange={(e) => setTemplateSearch(e.target.value)}
                  className="w-full h-9 pl-9 pr-3 rounded-xl border border-slate-200 bg-white text-sm text-slate-800 placeholder:text-slate-400 focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
                />
                {templateSearch && (
                  <button
                    type="button"
                    onClick={() => setTemplateSearch("")}
                    className="absolute right-2.5 top-1/2 -translate-y-1/2 p-1 text-slate-400 hover:text-slate-700"
                    aria-label="Limpiar búsqueda"
                  >
                    <X size={15} />
                  </button>
                )}
              </div>
              <select
                {...register("template_id")}
                onChange={(e) => handleTemplateChange(e.target.value || null)}
                className="w-full px-3 py-2 border border-slate-200 rounded-xl focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
              >
                <option value="">Sin plantilla (reporte libre)</option>
                {(() => {
                  // Filtrar por búsqueda
                  const filtered = templateSearch
                    ? filteredTemplates.filter((t) =>
                        t.name.toLowerCase().includes(templateSearch.toLowerCase()) ||
                        t.body_part?.toLowerCase().includes(templateSearch.toLowerCase())
                      )
                    : filteredTemplates;

                  // Agrupar por parte corporal para mejor organización visual
                  const grouped = filtered.reduce((acc, t) => {
                    const key = t.body_part || "SIN PARTE CORPORAL";
                    if (!acc[key]) acc[key] = [];
                    acc[key].push(t);
                    return acc;
                  }, {} as Record<string, typeof filteredTemplates>);

                  return Object.entries(grouped).map(([bodyPart, templates]) => (
                    <optgroup key={bodyPart} label={bodyPart}>
                      {templates.map((t) => (
                        <option key={t.id} value={t.id}>
                          {t.name}
                        </option>
                      ))}
                    </optgroup>
                  ));
                })()}
              </select>
              {currentModality && filteredTemplates.length === 0 && (
                <p className="text-xs text-amber-600 mt-1">No hay plantillas para esta modalidad</p>
              )}
            </div>
          </div>
        </div>

        {/* Report Sections */}
        <div className="bg-white rounded-2xl border border-slate-200/80 shadow-sm p-5 sm:p-6">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-lg font-semibold text-slate-900 flex items-center gap-2">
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
            <div className="text-center py-12 border-2 border-dashed border-slate-200 rounded-lg">
              <FileText size={48} className="mx-auto text-slate-300 mb-3" />
              <p className="text-slate-500">No hay secciones. Seleccione una plantilla o agregue secciones manualmente.</p>
            </div>
          ) : (
            <div className="space-y-4">
              {sections.map((section, index) => (
                <div key={section.id} className="border border-slate-200 rounded-xl overflow-hidden bg-slate-50/50">
                  <div className="flex items-start gap-3 p-4">
                    <div className="flex flex-col items-center gap-1 text-slate-400">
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
                          className="flex-1 px-3 py-2 border border-slate-200 rounded-lg text-sm font-medium focus:outline-none focus:ring-2 focus:ring-primary-500"
                          placeholder="Título de la sección"
                        />
                        <label className="flex items-center gap-1 text-sm text-slate-600">
                          <input
                            {...register(`sections.${index}.required`)}
                            type="checkbox"
                            className="rounded border-slate-300 text-primary-600 focus:ring-primary-500"
                          />
                          Requerida
                        </label>
                        <button
                          type="button"
                          onClick={() => remove(index)}
                          className="p-2 text-slate-400 hover:text-red-600 hover:bg-red-50 rounded-lg"
                        >
                          <Trash2 size={18} />
                        </button>
                      </div>

                      <textarea
                        {...register(`sections.${index}.content`)}
                        rows={4}
                        className="w-full px-3 py-2 border border-slate-200 rounded-xl bg-white text-slate-800 focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-primary-500 resize-y"
                        placeholder={watch(`sections.${index}.placeholder`) || "Contenido de la sección..."}
                      />
                      {errors.sections?.[index]?.content && (
                        <p className="mt-1 text-sm text-red-600">{errors.sections[index].content.message}</p>
                      )}
                    </div>
                  </div>
                </div>
              ))}
            </div>
          )}

          {/* Free text report fallback */}
          <div className="mt-6 pt-6 border-t border-slate-100">
            <label className="block text-sm font-medium text-slate-700 mb-2">
              Reporte Libre (se usa si no hay secciones estructuradas)
            </label>
            <textarea
              {...register("report_text")}
              rows={8}
              className="w-full px-3 py-2 border border-slate-200 rounded-xl focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-primary-500 resize-y"
              placeholder="Redacte el informe completo aquí si no usa plantilla estructurada..."
            />
          </div>
        </div>
        </fieldset>
      </form>

      {/* Modal de reasignación con motivo */}
      {showReassignModal && isEditing && id && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-900/50 backdrop-blur-sm">
          <div className="bg-white rounded-2xl shadow-xl border border-slate-200/80 max-w-md w-full">
            <div className="p-5 border-b border-slate-100 flex items-center justify-between">
              <div>
                <h3 className="text-lg font-semibold text-slate-900">Asignar / reasignar estudio</h3>
                <p className="text-xs text-slate-500 mt-0.5">
                  Acceso {watch("accession_number")}
                  {studyAssigneeName ? ` · actualmente ${studyAssigneeName}` : " · sin asignar"}
                </p>
              </div>
              <button
                type="button"
                onClick={() => setShowReassignModal(false)}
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
                  {specialists.map((sp) => (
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
              <button type="button" onClick={() => setShowReassignModal(false)} className="btn-secondary">Cancelar</button>
              <button
                type="button"
                onClick={handleReassignSubmit}
                disabled={reassigning}
                className="btn-primary"
              >
                {reassigning ? <Loader2 size={16} className="animate-spin" /> : <UserCheck size={16} />}
                Asignar
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}