import axios, { AxiosInstance, InternalAxiosRequestConfig } from "axios";

const API_BASE_URL = import.meta.env.VITE_API_URL || "http://localhost:8000/api/v1";

class ApiService {
  private client: AxiosInstance;

  constructor() {
    this.client = axios.create({
      baseURL: API_BASE_URL,
      headers: {
        "Content-Type": "application/json",
      },
      timeout: 30000,
    });

    // Request interceptor to add auth token
    this.client.interceptors.request.use(
      (config: InternalAxiosRequestConfig) => {
        const token = localStorage.getItem("access_token");
        if (token && config.headers) {
          config.headers.Authorization = `Bearer ${token}`;
        }
        return config;
      },
      (error) => Promise.reject(error)
    );

    // Response interceptor for error handling
    this.client.interceptors.response.use(
      (response) => response,
      async (error) => {
        if (error.response?.status === 401) {
          localStorage.removeItem("access_token");
          window.location.href = "/login";
        }
        return Promise.reject(error);
      }
    );
  }

  // Auth
  async login(credentials: { username: string; password: string }) {
    const response = await this.client.post("/auth/login", credentials);
    return response.data;
  }

  async getMe() {
    const response = await this.client.get("/auth/me");
    return response.data;
  }

  async refreshToken() {
    const response = await this.client.post("/auth/refresh");
    return response.data;
  }

  // Users
  async getUsers(params?: { skip?: number; limit?: number; role?: string; is_active?: boolean }) {
    const response = await this.client.get("/users", { params });
    return response.data;
  }

  async getUser(id: string) {
    const response = await this.client.get(`/users/${id}`);
    return response.data;
  }

  async createUser(data: any) {
    const response = await this.client.post("/users", data);
    return response.data;
  }

  async updateUser(id: string, data: any) {
    const response = await this.client.patch(`/users/${id}`, data);
    return response.data;
  }

  async deleteUser(id: string) {
    await this.client.delete(`/users/${id}`);
  }

  // Patients
  async getPatients(params?: { skip?: number; limit?: number; search?: string }) {
    const response = await this.client.get("/patients", { params });
    return response.data;
  }

  async getPatient(id: string) {
    const response = await this.client.get(`/patients/${id}`);
    return response.data;
  }

  async getPatientByMrn(mrn: string) {
    const response = await this.client.get(`/patients/mrn/${mrn}`);
    return response.data;
  }

  async createPatient(data: any) {
    const response = await this.client.post("/patients", data);
    return response.data;
  }

  async updatePatient(id: string, data: any) {
    const response = await this.client.patch(`/patients/${id}`, data);
    return response.data;
  }

  async deletePatient(id: string) {
    await this.client.delete(`/patients/${id}`);
  }

  // Studies
  async getStudies(params?: {
    skip?: number;
    limit?: number;
    status?: string;
    modality?: string;
    patient_id?: string;
    radiologist_id?: string;
    search?: string;
    my_studies?: boolean;
  }) {
    const response = await this.client.get("/studies", { params });
    return response.data;
  }

  async getStudy(id: string) {
    const response = await this.client.get(`/studies/${id}`);
    return response.data;
  }

  async createStudy(data: any) {
    const response = await this.client.post("/studies", data);
    return response.data;
  }

  async updateStudy(id: string, data: any) {
    const response = await this.client.patch(`/studies/${id}`, data);
    return response.data;
  }

  async assignStudy(id: string, radiologist_id: string) {
    const response = await this.client.post(`/studies/${id}/assign`, { radiologist_id });
    return response.data;
  }

  async deleteStudy(id: string) {
    await this.client.delete(`/studies/${id}`);
  }

  async downloadStudyPdf(id: string) {
    const response = await this.client.get(`/studies/${id}/pdf`, { responseType: 'blob' });
    return response.data;
  }

  // Templates
  async getTemplates(params?: { skip?: number; limit?: number; modality?: string; body_part?: string; is_active?: boolean }) {
    const response = await this.client.get("/templates", { params });
    return response.data;
  }

  async getTemplate(id: string) {
    const response = await this.client.get(`/templates/${id}`);
    return response.data;
  }

  async createTemplate(data: any) {
    const response = await this.client.post("/templates", data);
    return response.data;
  }

  async updateTemplate(id: string, data: any) {
    const response = await this.client.patch(`/templates/${id}`, data);
    return response.data;
  }

  async deleteTemplate(id: string) {
    await this.client.delete(`/templates/${id}`);
  }

  // Signatures
  async createSignature(data: { study_id: string; signature_value: string; certificate: string; signed_hash: string }) {
    const response = await this.client.post("/signatures", data);
    return response.data;
  }

  async getStudySignatures(studyId: string) {
    const response = await this.client.get(`/signatures/study/${studyId}`);
    return response.data;
  }

  // HL7
  async getHL7Messages(params?: { skip?: number; limit?: number; direction?: string; status?: string; study_id?: string }) {
    const response = await this.client.get("/hl7", { params });
    return response.data;
  }

  // STT
  async transcribe(audioBase64: string, language: string = "es") {
    const response = await this.client.post("/stt/transcribe", { audio_base64: audioBase64, language });
    return response.data;
  }

  // Sync
  async sync(actions: any[], lastSync?: string) {
    const response = await this.client.post("/sync", { actions, last_sync: lastSync });
    return response.data;
  }

  async getPendingSync() {
    const response = await this.client.get("/sync/pending");
    return response.data;
  }

  // Audit
  async getAuditLogs(entityType: string, entityId: string) {
    const response = await this.client.get(`/audit/entity/${entityType}/${entityId}`);
    return response.data;
  }
}

export const apiService = new ApiService();

// Named exports for each domain
export const authService = {
  login: (credentials: { username: string; password: string }) => apiService.login(credentials),
  getMe: () => apiService.getMe(),
  refreshToken: () => apiService.refreshToken(),
};

export const userService = {
  getUsers: (params?: any) => apiService.getUsers(params),
  getUser: (id: string) => apiService.getUser(id),
  createUser: (data: any) => apiService.createUser(data),
  updateUser: (id: string, data: any) => apiService.updateUser(id, data),
  deleteUser: (id: string) => apiService.deleteUser(id),
};

export const patientService = {
  getPatients: (params?: any) => apiService.getPatients(params),
  getPatient: (id: string) => apiService.getPatient(id),
  getPatientByMrn: (mrn: string) => apiService.getPatientByMrn(mrn),
  createPatient: (data: any) => apiService.createPatient(data),
  updatePatient: (id: string, data: any) => apiService.updatePatient(id, data),
  deletePatient: (id: string) => apiService.deletePatient(id),
};

export const studyService = {
  getStudies: (params?: any) => apiService.getStudies(params),
  getStudy: (id: string) => apiService.getStudy(id),
  createStudy: (data: any) => apiService.createStudy(data),
  updateStudy: (id: string, data: any) => apiService.updateStudy(id, data),
  assignStudy: (id: string, radiologist_id: string) => apiService.assignStudy(id, radiologist_id),
  deleteStudy: (id: string) => apiService.deleteStudy(id),
  downloadPdf: (id: string) => apiService.downloadStudyPdf(id),
  getAuditLogs: (entityType: string, entityId: string) => apiService.getAuditLogs(entityType, entityId),
};

export const templateService = {
  getTemplates: (params?: any) => apiService.getTemplates(params),
  getTemplate: (id: string) => apiService.getTemplate(id),
  createTemplate: (data: any) => apiService.createTemplate(data),
  updateTemplate: (id: string, data: any) => apiService.updateTemplate(id, data),
  deleteTemplate: (id: string) => apiService.deleteTemplate(id),
};

export const signatureService = {
  createSignature: (data: any) => apiService.createSignature(data),
  getStudySignatures: (studyId: string) => apiService.getStudySignatures(studyId),
};

export const hl7Service = {
  getMessages: (params?: any) => apiService.getHL7Messages(params),
};

export const sttService = {
  transcribe: (audioBase64: string, language?: string) => apiService.transcribe(audioBase64, language),
};

export const syncService = {
  sync: (actions: any[], lastSync?: string) => apiService.sync(actions, lastSync),
  getPending: () => apiService.getPendingSync(),
};