import { StudyStatus } from "../types";

export const statusConfig: Record<StudyStatus, { label: string; color: string; icon: React.ReactNode }> = {
  borrador: { 
    label: "Borrador", 
    color: "bg-gray-100 text-gray-700", 
    icon: <svg className="w-4 h-4 text-gray-500" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z" /></svg> 
  },
  dictado: { 
    label: "Dictado", 
    color: "bg-yellow-100 text-yellow-700", 
    icon: <svg className="w-4 h-4 text-yellow-500" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" /></svg> 
  },
  en_revision: { 
    label: "En revisión", 
    color: "bg-blue-100 text-blue-700", 
    icon: <svg className="w-4 h-4 text-blue-500" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" /></svg> 
  },
  firmado: { 
    label: "Firmado", 
    color: "bg-green-100 text-green-700", 
    icon: <svg className="w-4 h-4 text-green-500" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" /></svg> 
  },
  entregado: { 
    label: "Entregado", 
    color: "bg-purple-100 text-purple-700", 
    icon: <svg className="w-4 h-4 text-purple-500" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" /></svg> 
  },
};

export const modalityColors: Record<string, string> = {
  CT: "bg-red-100 text-red-700",
  MR: "bg-blue-100 text-blue-700",
  CR: "bg-green-100 text-green-700",
  DX: "bg-orange-100 text-orange-700",
  MG: "bg-pink-100 text-pink-700",
  US: "bg-cyan-100 text-cyan-700",
  XA: "bg-indigo-100 text-indigo-700",
  RF: "bg-teal-100 text-teal-700",
  NM: "bg-violet-100 text-violet-700",
  PT: "bg-rose-100 text-rose-700",
};

export const priorityLabels = { 0: "Normal", 1: "Urgente", 2: "STAT" };
export const priorityColors = {
  0: "bg-gray-100 text-gray-700",
  1: "bg-yellow-100 text-yellow-700",
  2: "bg-red-100 text-red-700",
};