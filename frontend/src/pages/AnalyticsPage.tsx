import { useEffect, useMemo, useState } from "react";
import { format, parseISO } from "date-fns";
import { es } from "date-fns/locale";
import {
  BarChart3,
  Calendar,
  CheckCircle,
  Clock,
  Download,
  FileText,
  RotateCcw,
  TrendingUp,
  Loader2,
} from "lucide-react";
import { toast } from "sonner";
import { PageHeader } from "../components/PageHeader";
import { studyService } from "../services/api";
import type { StudyAnalytics } from "../types";

const toYmd = (d: Date) =>
  `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;

export function AnalyticsPage() {
  const today = new Date();
  const thirtyDaysAgo = new Date(today.getTime() - 29 * 24 * 60 * 60 * 1000);
  const [dateFrom, setDateFrom] = useState(toYmd(thirtyDaysAgo));
  const [dateTo, setDateTo] = useState(toYmd(today));
  const [data, setData] = useState<StudyAnalytics | null>(null);
  const [loading, setLoading] = useState(false);

  const loadAnalytics = async (from = dateFrom, to = dateTo) => {
    if (!from || !to) {
      toast.error("Seleccione ambas fechas");
      return;
    }
    if (from > to) {
      toast.error("La fecha desde no puede ser posterior a la fecha hasta");
      return;
    }
    setLoading(true);
    try {
      const res = await studyService.getAnalytics({ date_from: from, date_to: to });
      setData(res);
    } catch (error: any) {
      toast.error(error.response?.data?.detail || "Error cargando estadísticas");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadAnalytics(dateFrom, dateTo);
  }, []);

  const maxDay = useMemo(() => {
    if (!data?.by_day?.length) return 1;
    return Math.max(1, ...data.by_day.map((d) => Math.max(d.created, d.approved)));
  }, [data]);

  const formatHours = (value: number | null | undefined) => {
    if (value === null || value === undefined) return "—";
    if (value < 1) return `${Math.round(value * 60)} min`;
    return `${value.toFixed(1)} h`;
  };

  const applyPreset = (days: number) => {
    const to = new Date();
    const from = new Date(to.getTime() - (days - 1) * 24 * 60 * 60 * 1000);
    const f = toYmd(from);
    const t = toYmd(to);
    setDateFrom(f);
    setDateTo(t);
    loadAnalytics(f, t);
  };

  const exportCSV = () => {
    if (!data) return;
    const rows: string[][] = [
      ["Indicador", "Valor"],
      ["Rango", `${data.date_from} a ${data.date_to}`],
      ["Total estudios", String(data.total)],
      ["Recibidos", String(data.by_status.recibido)],
      ["Revisados", String(data.by_status.revisado)],
      ["Aprobados", String(data.by_status.aprobado)],
      ["Tasa de aprobación (%)", String(data.approval_rate)],
      ["Devoluciones", String(data.returned)],
      ["TAT promedio (horas)", data.avg_tat_hours !== null ? String(data.avg_tat_hours) : ""],
      [],
      ["Fecha", "Creados", "Aprobados"],
      ...data.by_day.map((d) => [d.date, String(d.created), String(d.approved)]),
      [],
      ["Especialista", "Aprobados", "TAT promedio (h)"],
      ...data.by_specialist.map((s) => [s.name, String(s.approved), s.avg_tat_hours !== null ? String(s.avg_tat_hours) : ""]),
    ];
    const csv = rows.map((r) => r.map((c) => `"${(c || "").replace(/"/g, '""')}"`).join(",")).join("\n");
    const blob = new Blob(["\uFEFF" + csv], { type: "text/csv;charset=utf-8;" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `estadisticas-${data.date_from}-${data.date_to}.csv`;
    a.click();
    URL.revokeObjectURL(url);
    toast.success("Estadísticas exportadas a CSV");
  };

  const summaryCards = [
    {
      label: "Total estudios",
      value: data?.total ?? 0,
      hint: `${data?.approved ?? 0} aprobados en el rango`,
      icon: FileText,
      color: "text-primary-600 bg-primary-50",
    },
    {
      label: "Tasa de aprobación",
      value: `${data?.approval_rate ?? 0}%`,
      hint: `${data?.by_status.aprobado ?? 0} de ${data?.total ?? 0}`,
      icon: TrendingUp,
      color: "text-emerald-600 bg-emerald-50",
    },
    {
      label: "TAT promedio",
      value: formatHours(data?.avg_tat_hours),
      hint: "Tiempo hasta la aprobación",
      icon: Clock,
      color: "text-sky-600 bg-sky-50",
    },
    {
      label: "Devoluciones",
      value: data?.returned ?? 0,
      hint: "Informes devueltos para corrección",
      icon: RotateCcw,
      color: "text-amber-600 bg-amber-50",
    },
  ];

  return (
    <div className="space-y-6">
      <PageHeader
        icon={<BarChart3 size={22} />}
        title="Estadísticas"
        subtitle="Productividad, tiempos de aprobación y devoluciones por rango de fechas"
        actions={
          <button type="button" onClick={exportCSV} disabled={!data} className="btn-secondary">
            <Download size={17} />
            Exportar CSV
          </button>
        }
      />

      {/* Date range */}
      <div className="bg-white rounded-2xl border border-slate-200/80 shadow-sm p-4">
        <div className="flex flex-wrap items-end gap-3">
          <div>
            <label className="block text-xs font-medium text-slate-500 mb-1">Desde</label>
            <div className="relative">
              <Calendar className="absolute left-3 top-1/2 -translate-y-1/2 text-slate-400 w-4 h-4 pointer-events-none" />
              <input
                type="date"
                value={dateFrom}
                onChange={(e) => setDateFrom(e.target.value)}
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
                value={dateTo}
                onChange={(e) => setDateTo(e.target.value)}
                className="h-10 pl-9 pr-3 rounded-xl border border-slate-200 bg-white text-sm text-slate-800 focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
              />
            </div>
          </div>
          <button type="button" onClick={() => loadAnalytics()} disabled={loading} className="btn-primary">
            {loading ? <Loader2 size={16} className="animate-spin" /> : <BarChart3 size={16} />}
            Actualizar
          </button>
          <div className="flex flex-wrap gap-2 sm:ml-auto">
            {[
              { label: "Hoy", days: 1 },
              { label: "7 días", days: 7 },
              { label: "30 días", days: 30 },
              { label: "90 días", days: 90 },
            ].map((preset) => (
              <button
                key={preset.days}
                type="button"
                onClick={() => applyPreset(preset.days)}
                className="h-9 px-3 rounded-full border border-slate-200 bg-white text-xs font-medium text-slate-600 hover:bg-slate-50 hover:text-slate-900"
              >
                {preset.label}
              </button>
            ))}
          </div>
        </div>
      </div>

      {/* Summary cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-4">
        {summaryCards.map((card) => (
          <div key={card.label} className="bg-white rounded-2xl border border-slate-200/80 shadow-sm p-5">
            <div className="flex items-start justify-between gap-3">
              <div>
                <p className="text-xs font-medium uppercase tracking-wider text-slate-500">{card.label}</p>
                <p className="text-2xl font-bold text-slate-900 mt-1.5">{loading && !data ? "…" : card.value}</p>
                <p className="text-xs text-slate-500 mt-1">{card.hint}</p>
              </div>
              <span className={`h-10 w-10 rounded-xl flex items-center justify-center shrink-0 ${card.color}`}>
                <card.icon size={19} />
              </span>
            </div>
          </div>
        ))}
      </div>

      <div className="grid grid-cols-1 xl:grid-cols-3 gap-6">
        {/* Studies per day */}
        <div className="xl:col-span-2 bg-white rounded-2xl border border-slate-200/80 shadow-sm p-5">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-base font-semibold text-slate-900">Estudios por día</h2>
            <div className="flex items-center gap-4 text-xs text-slate-500">
              <span className="inline-flex items-center gap-1.5"><span className="w-2.5 h-2.5 rounded-sm bg-primary-500" /> Creados</span>
              <span className="inline-flex items-center gap-1.5"><span className="w-2.5 h-2.5 rounded-sm bg-emerald-500" /> Aprobados</span>
            </div>
          </div>
          {!data || data.by_day.length === 0 ? (
            <p className="text-sm text-slate-500 py-12 text-center">Sin datos en el rango seleccionado</p>
          ) : (
            <div className="overflow-x-auto">
              <div className="flex items-end gap-2 min-h-[200px] pt-4" style={{ minWidth: Math.max(data.by_day.length * 30, 320) }}>
                {data.by_day.map((day) => (
                  <div key={day.date} className="flex-1 min-w-[18px] flex flex-col items-center gap-1 group">
                    <div className="flex items-end gap-0.5 h-40 w-full justify-center">
                      <div
                        className="w-1/2 max-w-[10px] rounded-t bg-primary-500/80 group-hover:bg-primary-600 transition-colors"
                        style={{ height: `${Math.max((day.created / maxDay) * 100, day.created ? 4 : 0)}%` }}
                        title={`${day.date}: ${day.created} creados`}
                      />
                      <div
                        className="w-1/2 max-w-[10px] rounded-t bg-emerald-500/80 group-hover:bg-emerald-600 transition-colors"
                        style={{ height: `${Math.max((day.approved / maxDay) * 100, day.approved ? 4 : 0)}%` }}
                        title={`${day.date}: ${day.approved} aprobados`}
                      />
                    </div>
                    <span className="text-[10px] text-slate-400 whitespace-nowrap">
                      {format(parseISO(day.date), "dd/MM", { locale: es })}
                    </span>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>

        {/* By modality + status */}
        <div className="space-y-6">
          <div className="bg-white rounded-2xl border border-slate-200/80 shadow-sm p-5">
            <h2 className="text-base font-semibold text-slate-900 mb-4">Por estado</h2>
            <div className="space-y-3">
              {[
                { label: "Recibidos", value: data?.by_status.recibido ?? 0, bar: "bg-sky-500" },
                { label: "Revisados", value: data?.by_status.revisado ?? 0, bar: "bg-amber-500" },
                { label: "Aprobados", value: data?.by_status.aprobado ?? 0, bar: "bg-emerald-500" },
              ].map((row) => {
                const total = Math.max(1, data?.total ?? 1);
                return (
                  <div key={row.label}>
                    <div className="flex items-center justify-between text-sm mb-1">
                      <span className="text-slate-600">{row.label}</span>
                      <span className="font-semibold text-slate-900">{row.value}</span>
                    </div>
                    <div className="h-2 rounded-full bg-slate-100 overflow-hidden">
                      <div className={`h-full rounded-full ${row.bar}`} style={{ width: `${(row.value / total) * 100}%` }} />
                    </div>
                  </div>
                );
              })}
            </div>
          </div>

          <div className="bg-white rounded-2xl border border-slate-200/80 shadow-sm p-5">
            <h2 className="text-base font-semibold text-slate-900 mb-4">Por modalidad</h2>
            {!data || data.by_modality.length === 0 ? (
              <p className="text-sm text-slate-500">Sin datos</p>
            ) : (
              <div className="space-y-2.5">
                {data.by_modality.map((item) => (
                  <div key={item.modality} className="flex items-center justify-between text-sm">
                    <span className="px-2 py-0.5 rounded-full bg-slate-100 text-slate-700 text-xs font-medium">{item.modality}</span>
                    <span className="font-semibold text-slate-900">{item.count}</span>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>
      </div>

      {/* By specialist */}
      <div className="bg-white rounded-2xl border border-slate-200/80 shadow-sm overflow-hidden">
        <div className="px-5 py-4 border-b border-slate-100">
          <h2 className="text-base font-semibold text-slate-900">Aprobaciones por especialista</h2>
          <p className="text-xs text-slate-500 mt-0.5">Estudios aprobados en el rango y tiempo medio hasta la aprobación</p>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full">
            <thead>
              <tr className="bg-slate-50 text-left text-xs font-semibold text-slate-500 uppercase tracking-wider">
                <th className="px-5 py-3">Especialista</th>
                <th className="px-5 py-3 text-right">Aprobados</th>
                <th className="px-5 py-3 text-right">TAT promedio</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {!data || data.by_specialist.length === 0 ? (
                <tr>
                  <td colSpan={3} className="px-5 py-10 text-center text-sm text-slate-500">
                    Sin aprobaciones en el rango seleccionado
                  </td>
                </tr>
              ) : (
                data.by_specialist.map((spec) => (
                  <tr key={spec.user_id} className="hover:bg-slate-50">
                    <td className="px-5 py-3 text-sm font-medium text-slate-900">{spec.name}</td>
                    <td className="px-5 py-3 text-sm text-slate-700 text-right">{spec.approved}</td>
                    <td className="px-5 py-3 text-sm text-slate-600 text-right">{formatHours(spec.avg_tat_hours)}</td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
