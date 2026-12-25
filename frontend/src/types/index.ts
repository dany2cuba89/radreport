export type UserRole = "admin" | "especialista" | "residente" | "tecnico";
export type StudyStatus = "recibido" | "revisado" | "aprobado";
export type Modality = "CT" | "MR" | "CR" | "DX" | "MG" | "US" | "XA" | "RF" | "NM" | "PT" | "RT" | "OT";

export interface UserResponse {
  id: string;
  username: string;
  email: string | null;
  full_name: string;
  role: UserRole;
  is_active: boolean;
  created_at: string;
  updated_at: string;
}

export interface LoginRequest {
  username: string;
  password: string;
}

export interface LoginResponse {
  access_token: string;
  refresh_token: string;
  token_type: string;
  expires_in: number;
  user: UserResponse;
}

export interface PatientResponse {
  id: string;
  mrn: string;
  ci: string | null;
  first_name: string;
  last_name: string;
  birth_date: string | null;
  sex: "M" | "F" | null;
  phone: string | null;
  address: string | null;
  created_at: string;
  updated_at: string;
}

export interface PatientCreate {
  mrn: string;
  ci?: string;
  first_name: string;
  last_name: string;
  birth_date?: string;
  sex?: "M" | "F";
  phone?: string;
  address?: string;
}

export interface TemplateSection {
  id: string;
  label: string;
  required: boolean;
  default_text?: string;
  placeholder?: string;
  order: number;
}

export interface TemplateResponse {
  id: string;
  name: string;
  modality: Modality;
  body_part: string | null;
  description: string | null;
  sections: TemplateSection[];
  version: string;
  is_active: boolean;
  is_builtin: boolean;
  created_by: string | null;
  created_at: string;
  updated_at: string;
}

export interface TemplateCreate {
  name: string;
  modality: Modality;
  body_part?: string;
  description?: string;
  sections: TemplateSection[];
}

export interface StudyResponse {
  id: string;
  accession_number: string;
  study_instance_uid: string | null;
  patient_id: string;
  author_id: string;
  reviewer_id: string | null;
  assignee_id: string | null;
  assignee?: UserResponse | null;
  referring_physician: string | null;
  modality: Modality;
  study_description: string | null;
  body_part: string | null;
  study_date: string | null;
  study_time: string | null;
  priority: number;
  template_id: string | null;
  status: StudyStatus;
  report_text: string | null;
  structured_data: Record<string, any> | null;
  images_refs: Record<string, any> | null;
  review_notes: string | null;
  is_author_system: boolean;
  created_at: string;
  updated_at: string;
  dictated_at: string | null;
  author_signed_at: string | null;
  reviewer_signed_at: string | null;
  delivered_at: string | null;
  patient?: PatientResponse;
  author?: UserResponse;
  reviewer?: UserResponse;
  template?: TemplateResponse;
}

export interface StudyCreate {
  accession_number: string;
  patient_id: string;
  referring_physician?: string;
  modality: Modality;
  study_description?: string;
  body_part?: string;
  study_date?: string;
  study_time?: string;
  priority: number;
  template_id?: string;
  study_instance_uid?: string;
}

export interface StudyUpdate {
  referring_physician?: string;
  study_description?: string;
  body_part?: string;
  priority?: number;
  template_id?: string;
  reviewer_id?: string | null;
  assignee_id?: string | null;
  status?: StudyStatus;
  report_text?: string;
  structured_data?: Record<string, any>;
  images_refs?: Record<string, any>;
  review_notes?: string;
}

export interface StudyListResponse {
  items: StudyResponse[];
  total: number;
  page: number;
  page_size: number;
}

export interface HL7MessageResponse {
  id: string;
  study_id: string | null;
  message_type: string;
  message_control_id: string;
  direction: string;
  status: string;
  error_message: string | null;
  received_at: string;
  processed_at: string | null;
}

export interface OfflineAction {
  action: string;
  payload: Record<string, any>;
  timestamp: string;
}

export interface SyncRequest {
  actions: OfflineAction[];
  last_sync?: string;
}

export interface SyncResponse {
  synced: number;
  failed: number;
  studies: StudyResponse[];
  templates: TemplateResponse[];
  patients: PatientResponse[];
}

export interface OfflineQueueItem {
  id: string;
  action: string;
  payload: Record<string, any>;
  status: "pending" | "synced" | "failed";
  retry_count: number;
  error_message: string | null;
  created_at: string;
  synced_at: string | null;
}

export type LicenseStatus = "active" | "expired" | "revoked" | "pending";

export interface LicenseResponse {
  id: string;
  hospital_name: string;
  hospital_code: string;
  contact_email: string | null;
  contact_phone: string | null;
  license_key: string;
  issued_at: string;
  expires_at: string;
  status: LicenseStatus;
  max_users: number;
  max_studies_per_month: number;
  modules_enabled: string[] | null;
  hardware_id: string | null;
  signature: string | null;
  created_at: string;
  updated_at: string;
}

export interface LicenseStatusResponse {
  valid: boolean;
  status: string;
  message: string;
  days_remaining: number;
  id?: string;
  hospital_name?: string;
  hospital_code?: string;
  expires_at?: string;
  issued_at?: string;
  max_users?: number;
  max_studies_per_month?: number;
  modules_enabled?: string[];
  hardware_id?: string;
  license_key?: string;
}

export interface LicenseCreate {
  hospital_name: string;
  hospital_code: string;
  contact_email?: string;
  contact_phone?: string;
  expires_in_days: number;
  max_users: number;
  max_studies_per_month: number;
  modules_enabled?: string[];
  hardware_id?: string;
}

export interface SystemConfigValue {
  value: any;
  type: string;
  description: string | null;
  editable: boolean;
  is_sensitive: boolean;
}

export interface SystemConfigCategory {
  category: string;
  configs: Record<string, SystemConfigValue>;
}

export interface XaviaConfig {
  host: string;
  port: number;
  ae_title: string;
  calling_ae: string;
}

export interface ImedigConfig {
  host: string;
  port: number;
  ae_title: string;
  calling_ae: string;
}

export interface HL7Config {
  host: string;
  port: number;
  ack_timeout: number;
}

export interface DicomStorageConfig {
  host: string;
  port: number;
  ae_title: string;
}

export interface DicomMwlConfig {
  host: string;
  port: number;
  ae_title: string;
}

export interface StudyCommentResponse {
  id: string;
  study_id: string;
  author_id: string;
  content: string;
  created_at: string;
  author?: UserResponse | null;
}

export interface StudyAnalytics {
  date_from: string;
  date_to: string;
  total: number;
  by_status: Record<StudyStatus, number>;
  by_modality: { modality: string; count: number }[];
  by_day: { date: string; created: number; approved: number }[];
  by_specialist: { user_id: string; name: string; approved: number; avg_tat_hours: number | null }[];
  approved: number;
  returned: number;
  avg_tat_hours: number | null;
  approval_rate: number;
}

export interface PatientDuplicateGroup {
  id: string;
  reasons: string[];
  labels: string[];
  patients: PatientResponse[];
}

export interface GlobalSearchResponse {
  studies: StudyResponse[];
  patients: PatientResponse[];
}
