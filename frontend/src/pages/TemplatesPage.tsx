import { useEffect, useState } from "react";
import { templateService } from "../services/api";
import { TemplateResponse, TemplateCreate, Modality, TemplateSection } from "../types";
import { useForm, useFieldArray } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import {
  Plus,
  Edit,
  Trash2,
  FileText,
  Search,
  Loader2,
  Save,
  X,
  ArrowUpDown,
  Copy,
  Eye,
  LayoutTemplate,
} from "lucide-react";
import { toast } from "sonner";
import { PageHeader } from "../components/PageHeader";

const sectionSchema = z.object({
  id: z.string(),
  label: z.string().min(1, "Etiqueta requerida"),
  required: z.boolean().default(false),
  default_text: z.string().optional(),
  placeholder: z.string().optional(),
  order: z.number().default(0),
});

const templateSchema = z.object({
  name: z.string().min(1, "Nombre requerido"),
  modality: z.enum(["CT", "MR", "CR", "DX", "MG", "US", "XA", "RF", "NM", "PT", "RT", "OT"]),
  body_part: z.string().optional(),
  description: z.string().optional(),
  sections: z.array(sectionSchema).default([]),
});

type TemplateForm = z.infer<typeof templateSchema>;

const modalityLabels: Record<string, string> = {
  CT: "Tomografía Computarizada",
  MR: "Resonancia Magnética",
  CR: "Radiografía Computarizada",
  DX: "Radiografía Digital",
  MG: "Mamografía",
  US: "Ultrasonido",
  XA: "Angiografía",
  RF: "Fluoroscopia",
  NM: "Medicina Nuclear",
  PT: "Tomografía por Emisión de Positrones",
  RT: "Radioterapia",
  OT: "Otra",
};

export function TemplatesPage() {
  const [templates, setTemplates] = useState<TemplateResponse[]>([]);
  const [loading, setLoading] = useState(false);
  const [showModal, setShowModal] = useState(false);
  const [editingTemplate, setEditingTemplate] = useState<TemplateResponse | null>(null);
  const [viewingTemplate, setViewingTemplate] = useState<TemplateResponse | null>(null);
  const [search, setSearch] = useState("");
  const [modalityFilter, setModalityFilter] = useState<string>("");

  const {
    register,
    control,
    handleSubmit,
    reset,
    setValue,
    watch,
    formState: { errors },
  } = useForm<TemplateForm>({
    resolver: zodResolver(templateSchema),
    defaultValues: {
      name: "",
      modality: "CT",
      body_part: "",
      description: "",
      sections: [],
    },
  });

  const { fields: sections, append, remove, move } = useFieldArray({ control, name: "sections" });

  useEffect(() => {
    loadTemplates();
  }, []);

  const loadTemplates = async () => {
    setLoading(true);
    try {
      const res = await templateService.getAllTemplates({ is_active: true });
      setTemplates(res.items);
    } catch (error) {
      toast.error("Error cargando plantillas");
    } finally {
      setLoading(false);
    }
  };

  const onSubmit = async (data: TemplateForm) => {
    try {
      if (editingTemplate) {
        await templateService.updateTemplate(editingTemplate.id, data);
        toast.success("Plantilla actualizada");
      } else {
        await templateService.createTemplate(data);
        toast.success("Plantilla creada");
      }
      setShowModal(false);
      setEditingTemplate(null);
      reset();
      loadTemplates();
    } catch (error: any) {
      toast.error(error.response?.data?.detail || "Error guardando plantilla");
    }
  };

  const openCreateModal = () => {
    setEditingTemplate(null);
    reset({
      name: "",
      modality: "CT",
      body_part: "",
      description: "",
      sections: [],
    });
    setShowModal(true);
  };

  const openEditModal = (template: TemplateResponse) => {
    setEditingTemplate(template);
    reset({
      name: template.name,
      modality: template.modality,
      body_part: template.body_part || "",
      description: template.description || "",
      sections: template.sections.map((s, idx) => ({ ...s, order: idx })),
    });
    setShowModal(true);
  };

  const openViewModal = (template: TemplateResponse) => {
    setViewingTemplate(template);
  };

  const handleDelete = async (id: string) => {
    if (!confirm("¿Desactivar esta plantilla? Los informes anteriores conservarán su referencia.")) return;
    try {
      await templateService.deleteTemplate(id);
      toast.success("Plantilla desactivada");
      loadTemplates();
    } catch (error) {
      toast.error("Error eliminando plantilla");
    }
  };

  const handleDuplicate = async (template: TemplateResponse) => {
    try {
      await templateService.createTemplate({
        name: `${template.name} (Copia)`,
        modality: template.modality,
        body_part: template.body_part,
        description: template.description,
        sections: template.sections,
      });
      toast.success("Plantilla duplicada");
      loadTemplates();
    } catch (error) {
      toast.error("Error duplicando plantilla");
    }
  };

  const filteredTemplates = templates.filter((t) => {
    const matchesSearch = t.name.toLowerCase().includes(search.toLowerCase()) ||
      t.body_part?.toLowerCase().includes(search.toLowerCase()) ||
      t.modality.toLowerCase().includes(search.toLowerCase());
    const matchesModality = !modalityFilter || t.modality === modalityFilter;
    return matchesSearch && matchesModality;
  });

  const groupedTemplates = filteredTemplates.reduce((acc, t) => {
    if (!acc[t.modality]) acc[t.modality] = [];
    acc[t.modality].push(t);
    return acc;
  }, {} as Record<string, TemplateResponse[]>);

  return (
    <div className="space-y-6">
      {/* Header */}
      <PageHeader
        icon={<LayoutTemplate size={22} />}
        title="Plantillas"
        subtitle="Catálogo oficial integrado y plantillas personalizadas"
        badge={!loading ? templates.length.toLocaleString("es-ES") : undefined}
        actions={
          <button onClick={openCreateModal} className="btn-primary">
            <Plus size={18} />
            Nueva plantilla
          </button>
        }
      />

      {/* Filters */}
      <div className="bg-white rounded-2xl border border-slate-200/80 shadow-sm p-4">
        <div className="flex flex-col sm:flex-row sm:items-end gap-3">
          <div className="relative flex-1 min-w-[240px]">
            <label className="block text-xs font-medium text-slate-500 mb-1">Buscar</label>
            <Search className="absolute left-3 top-[30px] text-slate-400 w-4 h-4" />
            <input
              type="text"
              placeholder="Nombre, descripción, parte corporal…"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              className="w-full h-10 pl-9 pr-9 rounded-xl border border-slate-200 bg-white text-sm text-slate-800 placeholder:text-slate-400 focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
            />
            {search && (
              <button
                type="button"
                onClick={() => setSearch("")}
                className="absolute right-2.5 top-[26px] p-1 text-slate-400 hover:text-slate-700"
                aria-label="Limpiar búsqueda"
              >
                <X size={15} />
              </button>
            )}
          </div>
          <div className="w-full sm:w-64">
            <label className="block text-xs font-medium text-slate-500 mb-1">Modalidad</label>
            <select
              value={modalityFilter}
              onChange={(e) => setModalityFilter(e.target.value)}
              className="w-full h-10 px-3 rounded-xl border border-slate-200 bg-white text-sm text-slate-800 focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
            >
              <option value="">Todas las modalidades</option>
              {Object.entries(modalityLabels).map(([key, label]) => (
                <option key={key} value={key}>{label}</option>
              ))}
            </select>
          </div>
        </div>
      </div>

      {/* Templates by Modality */}
      <div className="space-y-6">
        {Object.entries(groupedTemplates).length === 0 ? (
          <div className="text-center py-12 bg-white rounded-2xl border border-slate-200/80 shadow-sm">
            <LayoutTemplate size={48} className="mx-auto text-slate-300 mb-3" />
            <p className="text-slate-500">No hay plantillas. Cree su primera plantilla.</p>
          </div>
        ) : (
          Object.entries(groupedTemplates).map(([modality, modTemplates]) => (
            <div key={modality} className="bg-white rounded-2xl border border-slate-200/80 shadow-sm overflow-hidden">
              <div className="px-6 py-4 bg-slate-50 border-b border-slate-100">
                <h3 className="text-lg font-semibold text-slate-900 flex items-center gap-2">
                  <span className="px-2 py-0.5 rounded-full text-xs font-medium bg-primary-100 text-primary-700">
                    {modality}
                  </span>
                  {modalityLabels[modality]} ({modTemplates.length})
                </h3>
              </div>
              <div className="divide-y divide-slate-100">
                {modTemplates.map((template) => (
                  <div key={template.id} className="p-4 hover:bg-slate-50 transition-colors">
                    <div className="flex items-start justify-between gap-4">
                      <div className="flex-1 min-w-0">
                        <div className="flex items-center gap-3">
                          <h4 className="font-medium text-slate-900">{template.name}</h4>
                          {template.body_part && (
                            <span className="px-2 py-0.5 rounded-full text-xs text-slate-600 bg-slate-100">
                              {template.body_part}
                            </span>
                          )}
                          <span className="px-2 py-0.5 rounded-full text-xs text-green-700 bg-green-100">
                            v{template.version}
                          </span>
                        </div>
                        <p className="text-sm text-slate-500 mt-1">{template.description || "Sin descripción"}</p>
                        <div className="flex items-center gap-4 mt-2 text-xs text-slate-400">
                          <span>{template.sections.length} secciones</span>
                          <span>Creada: {new Date(template.created_at).toLocaleDateString("es-ES")}</span>
                        </div>
                      </div>
                      <div className="flex items-center gap-1">
                        <button
                          onClick={() => openViewModal(template)}
                          className="p-2 text-slate-400 hover:text-primary-600 hover:bg-primary-50 rounded"
                          title="Ver"
                        >
                          <Eye size={18} />
                        </button>
                        {template.is_builtin ? (
                          <span className="px-2 py-1 rounded-lg bg-slate-100 text-slate-600 text-xs font-medium">Oficial · protegida</span>
                        ) : (
                          <>
                            <button
                              onClick={() => openEditModal(template)}
                              className="p-2 text-slate-400 hover:text-primary-600 hover:bg-primary-50 rounded"
                              title="Editar"
                            >
                              <Edit size={18} />
                            </button>
                          </>
                        )}
                        <button
                          onClick={() => handleDuplicate(template)}
                          className="p-2 text-slate-400 hover:text-blue-600 hover:bg-blue-50 rounded"
                          title="Crear copia personalizada"
                        >
                          <Copy size={18} />
                        </button>
                        {!template.is_builtin && (
                          <button
                            onClick={() => handleDelete(template.id)}
                            className="p-2 text-slate-400 hover:text-red-600 hover:bg-red-50 rounded"
                            title="Eliminar"
                          >
                            <Trash2 size={18} />
                          </button>
                        )}
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          ))
        )}
      </div>

      {/* Create/Edit Modal */}
      {showModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/50">
          <div className="bg-white rounded-2xl shadow-xl max-w-3xl w-full max-h-[90vh] overflow-y-auto">
            <div className="p-6 border-b border-slate-100 flex items-center justify-between sticky top-0 bg-white z-10">
              <h2 className="text-xl font-bold text-slate-900">{editingTemplate ? "Editar Plantilla" : "Nueva Plantilla"}</h2>
              <button onClick={() => { setShowModal(false); setEditingTemplate(null); reset(); }} className="p-2 text-slate-400 hover:text-slate-600">
                <X size={24} />
              </button>
            </div>
            <form onSubmit={handleSubmit(onSubmit)} className="p-6 space-y-6">
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div>
                  <label className="block text-sm font-medium text-slate-700 mb-1">Nombre *</label>
                  <input {...register("name")} className="w-full px-3 py-2 border border-slate-200 rounded-xl focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-primary-500" />
                  {errors.name && <p className="mt-1 text-sm text-red-600">{errors.name.message}</p>}
                </div>
                <div>
                  <label className="block text-sm font-medium text-slate-700 mb-1">Modalidad *</label>
                  <select {...register("modality")} className="w-full px-3 py-2 border border-slate-200 rounded-xl focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-primary-500">
                    {Object.entries(modalityLabels).map(([key, label]) => (
                      <option key={key} value={key}>{label}</option>
                    ))}
                  </select>
                </div>
                <div>
                  <label className="block text-sm font-medium text-slate-700 mb-1">Parte Corporal</label>
                  <input {...register("body_part")} className="w-full px-3 py-2 border border-slate-200 rounded-xl focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-primary-500" placeholder="Tórax, Abdomen, Cráneo..." />
                </div>
                <div>
                  <label className="block text-sm font-medium text-slate-700 mb-1">Descripción</label>
                  <input {...register("description")} className="w-full px-3 py-2 border border-slate-200 rounded-xl focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-primary-500" placeholder="Descripción de la plantilla..." />
                </div>
              </div>

              <div>
                <div className="flex items-center justify-between mb-3">
                  <h3 className="text-lg font-semibold text-slate-900">Secciones ({sections.length})</h3>
                  <button type="button" onClick={() => append({ id: crypto.randomUUID(), label: "Nueva Sección", required: false, default_text: "", placeholder: "", order: sections.length })} className="btn-secondary text-sm flex items-center gap-1">
                    <Plus size={16} />
                    Agregar Sección
                  </button>
                </div>

                {sections.length === 0 ? (
                  <div className="text-center py-8 border-2 border-dashed border-slate-200 rounded-lg">
                    <FileText size={32} className="mx-auto text-slate-300 mb-2" />
                    <p className="text-slate-500">No hay secciones. Agregue secciones para estructurar el informe.</p>
                  </div>
                ) : (
                  <div className="space-y-3">
                    {sections.map((section, index) => (
                      <div key={section.id} className="border border-slate-200 rounded-xl p-4 bg-slate-50/50">
                        <div className="flex items-start gap-3">
                          <div className="flex flex-col items-center gap-1 text-slate-400">
                            <button type="button" onClick={() => index > 0 && move(index, index - 1)} disabled={index === 0} className="p-1 hover:text-primary-600 disabled:opacity-30"><ArrowUpDown size={16} /></button>
                            <button type="button" onClick={() => index < sections.length - 1 && move(index, index + 1)} disabled={index === sections.length - 1} className="p-1 hover:text-primary-600 disabled:opacity-30"><ArrowUpDown size={16} className="rotate-180" /></button>
                          </div>
                          <div className="flex-1 min-w-0 space-y-2">
                            <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                              <div>
                                <label className="block text-xs font-medium text-slate-600 mb-1">Etiqueta *</label>
                                <input {...register(`sections.${index}.label`)} className="w-full px-3 py-2 border border-slate-200 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-primary-500" />
                              </div>
                              <div>
                                <label className="block text-xs font-medium text-slate-600 mb-1">Placeholder</label>
                                <input {...register(`sections.${index}.placeholder`)} className="w-full px-3 py-2 border border-slate-200 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-primary-500" />
                              </div>
                            </div>
                            <div className="flex items-center gap-3">
                              <label className="flex items-center gap-2 text-sm text-slate-700">
                                <input {...register(`sections.${index}.required`)} type="checkbox" className="rounded border-slate-300 text-primary-600 focus:ring-primary-500" />
                                Requerida
                              </label>
                            </div>
                            <div>
                              <label className="block text-xs font-medium text-slate-600 mb-1">Texto por defecto</label>
                              <textarea {...register(`sections.${index}.default_text`)} rows={2} className="w-full px-3 py-2 border border-slate-200 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-primary-500" placeholder="Texto predefinido para esta sección..." />
                            </div>
                            <div>
                              <label className="block text-xs font-medium text-slate-600 mb-1">Guía / placeholder (no se inserta en el informe)</label>
                              <textarea {...register(`sections.${index}.placeholder`)} rows={3} className="w-full px-3 py-2 border border-slate-200 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-primary-500" placeholder="Indicaciones para redactar esta sección..." />
                            </div>
                            <button type="button" onClick={() => remove(index)} className="mt-2 text-red-600 hover:text-red-800 text-sm font-medium flex items-center gap-1">
                              <Trash2 size={16} />
                              Eliminar sección
                            </button>
                          </div>
                        </div>
                      </div>
                    ))}
                  </div>
                )}
              </div>

              <div className="flex justify-end gap-3 pt-4 border-t border-slate-100">
                <button type="button" onClick={() => { setShowModal(false); setEditingTemplate(null); reset(); }} className="px-4 py-2 border border-slate-200 rounded-lg text-slate-700 hover:bg-slate-50">Cancelar</button>
                <button type="submit" className="btn-primary flex items-center gap-2"><Save size={18} /> {editingTemplate ? "Actualizar" : "Crear"}</button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* View Modal */}
      {viewingTemplate && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/50">
          <div className="bg-white rounded-2xl shadow-xl max-w-2xl w-full max-h-[90vh] overflow-y-auto">
            <div className="p-6 border-b border-slate-100 flex items-center justify-between sticky top-0 bg-white z-10">
              <h2 className="text-xl font-bold text-slate-900">{viewingTemplate.name}</h2>
              <button onClick={() => setViewingTemplate(null)} className="p-2 text-slate-400 hover:text-slate-600"><X size={24} /></button>
            </div>
            <div className="p-6 space-y-4">
              <div className="flex items-center gap-3 flex-wrap">
                <span className="px-2 py-1 rounded-full text-xs font-medium bg-primary-100 text-primary-700">{viewingTemplate.modality}</span>
                {viewingTemplate.body_part && <span className="px-2 py-1 rounded-full text-xs text-slate-600 bg-slate-100">{viewingTemplate.body_part}</span>}
                <span className="px-2 py-1 rounded-full text-xs text-green-700 bg-green-100">v{viewingTemplate.version}</span>
              </div>
              {viewingTemplate.description && <p className="text-slate-600">{viewingTemplate.description}</p>}
              <div className="pt-4 border-t border-slate-100">
                <h3 className="font-semibold text-slate-900 mb-3">Secciones ({viewingTemplate.sections.length})</h3>
                <div className="space-y-2">
                  {viewingTemplate.sections.map((s, idx) => (
                    <div key={s.id} className="bg-slate-50 p-3 rounded-lg border border-slate-200">
                      <div className="flex items-center gap-2">
                        <span className="font-medium text-slate-900">{idx + 1}. {s.label}</span>
                        {s.required && <span className="px-1.5 py-0.5 rounded text-xs bg-red-100 text-red-700">Requerida</span>}
                      </div>
                      {s.default_text && <p className="text-sm text-slate-600 mt-1 text-indigo-600 bg-indigo-50 p-2 rounded">{s.default_text}</p>}
                      {s.placeholder && <p className="text-sm text-slate-400 mt-1 italic">Placeholder: {s.placeholder}</p>}
                    </div>
                  ))}
                </div>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}