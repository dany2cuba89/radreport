export type UserRole = "admin" | "especialista" | "residente" | "tecnico";
export type StudyStatus = "borrador" | "dictado" | "en_revision" | "firmado" | "entregado";
export type Modality = "CT" | "MR" | "CR" | "DX" | "MG" | "US" | "XA" | "RF" | "NM" | "PT" | "RT" | "OT";

export interface UserResponse {
  id: string;
  username: string;
  email: string | null;
  full_name: string;
  role: UserRole;
  is_active: boolean;
  certificate_dn: string | null;
  certificate_pem: string | null;
  pkcs12_path: string | null;
  created_at: string;
  updated_at: string;
}

export interface LoginRequest {
  username: string;
  password: string;
}

export interface LoginResponse {
  access_token: string;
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
  status?: StudyStatus;
  report_text?: string;
  structured_data?: Record<string, any>;
  images_refs?: Record<string, any>;
}

export interface StudyListResponse {
  items: StudyResponse[];
  total: number;
  page: number;
  page_size: number;
}

export interface SignatureResponse {
  id: string;
  study_id: string;
  signer_id: string;
  role: "autor" | "revisor";
  algorithm: string;
  tsa_timestamp: string | null;
  is_valid: boolean;
  validated_at: string | null;
  created_at: string;
  signer?: UserResponse;
}

export interface SignatureCreate {
  study_id: string;
  role: "autor" | "revisor";
  signature_value: string;
  certificate: string;
  signed_hash: string;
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

export interface STTRequest {
  audio_base64: string;
  language: string;
}

export interface STTResponse {
  text: string;
  confidence: number;
  language: string;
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