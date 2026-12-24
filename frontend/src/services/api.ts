import axios, { AxiosInstance, InternalAxiosRequestConfig } from "axios";

// Relative URL by default so the app works from any LAN host via the Vite/nginx proxy
const API_BASE_URL = import.meta.env.VITE_API_URL || "/api/v1";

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

    // Response interceptor: renueva la sesión automáticamente ante un 401
    this.client.interceptors.response.use(
      (response) => response,
      async (error) => {
        const original = error.config as (InternalAxiosRequestConfig & { _retry?: boolean }) | undefined;
        const status = error.response?.status;
        const url: string = original?.url || "";
        const isAuthCall = url.includes("/auth/login") || url.includes("/auth/refresh");

        if (status === 401 && original && !original._retry && !isAuthCall) {
          const refreshToken = localStorage.getItem("refresh_token");
          if (refreshToken) {
            original._retry = true;
            try {
              const res = await axios.post(
                `${API_BASE_URL}/auth/refresh`,
                null,
                { headers: { Authorization: `Bearer ${refreshToken}` } }
              );
              const { access_token, refresh_token } = res.data || {};
              if (!access_token) throw new Error("No se recibió access_token");
              localStorage.setItem("access_token", access_token);
              if (refresh_token) localStorage.setItem("refresh_token", refresh_token);
              original.headers = original.headers || ({} as any);
              original.headers.Authorization = `Bearer ${access_token}`;
              return this.client(original);
            } catch (refreshError) {
              localStorage.removeItem("access_token");
              localStorage.removeItem("refresh_token");
              if (!window.location.pathname.startsWith("/login")) {
                window.location.href = "/login";
              }
              return Promise.reject(refreshError);
            }
          }
          localStorage.removeItem("access_token");
          localStorage.removeItem("refresh_token");
          if (!window.location.pathname.startsWith("/login")) {
            window.location.href = "/login";
          }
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

  async getSpecialists() {
    const response = await this.client.get("/users/specialists");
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

  async getPatientDuplicates(params?: { limit?: number; offset?: number }) {
    const response = await this.client.get("/patients/duplicates", { params });
    return response.data;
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
    date_from?: string;
    date_to?: string;
  }) {
    const response = await this.client.get("/studies", { params });
    return response.data;
  }

  async getDashboard() {
    const response = await this.client.get("/studies/dashboard");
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

  async assignStudy(id: string, assigneeId: string | null, reason?: string) {
    const response = await this.client.post(`/studies/${id}/assign`, {
      assignee_id: assigneeId,
      radiologist_id: assigneeId,
      reason,
    });
    return response.data;
  }

  async getStudyComments(id: string) {
    const response = await this.client.get(`/studies/${id}/comments`);
    return response.data;
  }

  async addStudyComment(id: string, content: string) {
    const response = await this.client.post(`/studies/${id}/comments`, { content });
    return response.data;
  }

  async getStudyAnalytics(params?: { date_from?: string; date_to?: string }) {
    const response = await this.client.get("/studies/analytics", { params });
    return response.data;
  }

  async bulkDownloadPdfs(studyIds: string[]) {
    const response = await this.client.post("/studies/bulk-pdf", { study_ids: studyIds }, { responseType: "blob" });
    return response;
  }

  async globalSearch(q: string) {
    const response = await this.client.get("/search", { params: { q } });
    return response.data;
  }

  async requestReview(id: string) {
    const response = await this.client.post(`/studies/${id}/request-review`);
    return response.data;
  }

  async approveStudy(id: string) {
    const response = await this.client.post(`/studies/${id}/approve`);
    return response.data;
  }

  async returnStudy(id: string) {
    const response = await this.client.post(`/studies/${id}/return`);
    return response.data;
  }

  async signStudy(id: string) {
    const response = await this.client.post(`/studies/${id}/sign`);
    return response.data;
  }

  async unsignStudy(id: string) {
    const response = await this.client.post(`/studies/${id}/unsign`);
    return response.data;
  }

  async duplicateStudy(id: string) {
    const response = await this.client.post(`/studies/${id}/duplicate`);
    return response.data;
  }

  async deleteStudy(id: string) {
    await this.client.delete(`/studies/${id}`);
  }

  async downloadStudyPdf(id: string, download: boolean = false) {
    const response = await this.client.get(`/studies/${id}/pdf`, { 
      params: { download },
      responseType: 'blob' 
    });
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

  // HL7
  async getHL7Messages(params?: { skip?: number; limit?: number; direction?: string; status?: string; study_id?: string }) {
    const response = await this.client.get("/hl7", { params });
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

  async getAuditLogList(params?: {
    skip?: number;
    limit?: number;
    entity_type?: string;
    entity_id?: string;
    action?: string;
    user_id?: string;
    date_from?: string;
    date_to?: string;
  }) {
    const response = await this.client.get("/audit", { params });
    return response.data;
  }

  async getAuditStats() {
    const response = await this.client.get("/audit/stats");
    return response.data;
  }

  // Licenses
  async getLicenseStatus() {
    const response = await this.client.get("/licenses/status");
    return response.data;
  }

  async getLicenses() {
    const response = await this.client.get("/licenses");
    return response.data;
  }

  async createLicense(data: any) {
    const response = await this.client.post("/licenses", data);
    return response.data;
  }

  async getLicense(id: string) {
    const response = await this.client.get(`/licenses/${id}`);
    return response.data;
  }

  async renewLicense(id: string, additionalDays: number) {
    const response = await this.client.post(`/licenses/${id}/renew`, { additional_days: additionalDays });
    return response.data;
  }

  async revokeLicense(id: string) {
    const response = await this.client.post(`/licenses/${id}/revoke`);
    return response.data;
  }

  async getPublicKey() {
    const response = await this.client.get("/licenses/public-key");
    return response.data;
  }

  async validateLicenseKey(licenseKey: string) {
    const response = await this.client.post("/licenses/validate-key", null, { params: { license_key: licenseKey } });
    return response.data;
  }

  async importLicense(data: { license_key: string; signature: string; hospital_name: string; hospital_code: string; contact_email?: string; contact_phone?: string; expires_at: string; max_users: number; max_studies_per_month: number; modules_enabled: string[]; hardware_id?: string }) {
    const response = await this.client.post("/licenses", data);
    return response.data;
  }

  // System Config
  async getAllSystemConfigs() {
    const response = await this.client.get("/system-config");
    return response.data;
  }

  async getSystemConfigCategory(category: string) {
    const response = await this.client.get(`/system-config/category/${category}`);
    return response.data;
  }

  async getSystemConfig(key: string) {
    const response = await this.client.get(`/system-config/${key}`);
    return response.data;
  }

  async updateSystemConfig(key: string, value: any) {
    const response = await this.client.put(`/system-config/${key}`, { value });
    return response.data;
  }

  async initDefaultSystemConfigs() {
    const response = await this.client.post("/system-config/init-defaults");
    return response.data;
  }

  // Structured configs for runtime use
  async getXaviaConfig() {
    const response = await this.client.get("/system-config/xavia/config");
    return response.data;
  }

  async getImedigConfig() {
    const response = await this.client.get("/system-config/imedig/config");
    return response.data;
  }

  async getHL7Config() {
    const response = await this.client.get("/system-config/hl7/config");
    return response.data;
  }

  async getDicomStorageConfig() {
    const response = await this.client.get("/system-config/dicom/storage/config");
    return response.data;
  }

  async getDicomMwlConfig() {
    const response = await this.client.get("/system-config/dicom/mwl/config");
    return response.data;
  }

  // DICOM PACS patient search
  async searchXaviaPatients(params: { patient_name?: string; patient_id?: string; patient_birth_date?: string; patient_sex?: string }) {
    const response = await this.client.post("/dicom/xavia/patients", params);
    return response.data;
  }

  async searchImedigPatients(params: { patient_name?: string; patient_id?: string; patient_birth_date?: string; patient_sex?: string }) {
    const response = await this.client.post("/dicom/imedig/patients", params);
    return response.data;
  }

  async syncFromXavia() {
    const response = await this.client.post("/dicom/xavia/sync");
    return response.data;
  }

  async syncFromImedig() {
    const response = await this.client.post("/dicom/imedig/sync");
    return response.data;
  }

  async syncFromPacs(dateFrom?: string, dateTo?: string) {
    const toYmd = (d: Date) =>
      `${d.getFullYear()}${String(d.getMonth() + 1).padStart(2, "0")}${String(d.getDate()).padStart(2, "0")}`;
    const today = new Date();
    const params = new URLSearchParams();
    params.append("study_date_from", (dateFrom || toYmd(today)).replace(/-/g, ""));
    params.append("study_date_to", (dateTo || toYmd(today)).replace(/-/g, ""));
    const response = await this.client.post(`/dicom/pacs/sync?${params.toString()}`);
    return response.data;
  }

  // Notifications
  async getNotifications(params?: { skip?: number; limit?: number; unread_only?: boolean; type?: string }) {
    const response = await this.client.get("/notifications", { params });
    return response.data;
  }

  async getUnreadCount() {
    const response = await this.client.get("/notifications/unread-count");
    return response.data;
  }

  async markNotificationAsRead(id: string) {
    const response = await this.client.patch(`/notifications/${id}/read`);
    return response.data;
  }

  async markAllNotificationsAsRead() {
    const response = await this.client.patch("/notifications/read-all");
    return response.data;
  }

  async deleteNotification(id: string) {
    await this.client.delete(`/notifications/${id}`);
  }

  // Backup / restauración de la base de datos (solo admin)
  async downloadDatabaseBackup() {
    const response = await this.client.get("/backup/download", { responseType: "blob" });
    return response;
  }

  async restoreDatabaseBackup(file: File) {
    const form = new FormData();
    form.append("file", file);
    const response = await this.client.post("/backup/restore", form, {
      headers: { "Content-Type": "multipart/form-data" },
    });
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

export const backupService = {
  downloadDatabase: () => apiService.downloadDatabaseBackup(),
  restoreDatabase: (file: File) => apiService.restoreDatabaseBackup(file),
};

export const userService = {
  getUsers: (params?: any) => apiService.getUsers(params),
  getUser: (id: string) => apiService.getUser(id),
  createUser: (data: any) => apiService.createUser(data),
  updateUser: (id: string, data: any) => apiService.updateUser(id, data),
  deleteUser: (id: string) => apiService.deleteUser(id),
  getSpecialists: () => apiService.getSpecialists(),
};

export const patientService = {
  getPatients: (params?: any) => apiService.getPatients(params),
  getPatient: (id: string) => apiService.getPatient(id),
  getPatientByMrn: (mrn: string) => apiService.getPatientByMrn(mrn),
  createPatient: (data: any) => apiService.createPatient(data),
  updatePatient: (id: string, data: any) => apiService.updatePatient(id, data),
  deletePatient: (id: string) => apiService.deletePatient(id),
  getDuplicates: (params?: { limit?: number; offset?: number }) => apiService.getPatientDuplicates(params),
};

export const studyService = {
  getDashboard: () => apiService.getDashboard(),
  getStudies: (params?: any) => apiService.getStudies(params),
  getStudy: (id: string) => apiService.getStudy(id),
  createStudy: (data: any) => apiService.createStudy(data),
  updateStudy: (id: string, data: any) => apiService.updateStudy(id, data),
  assignStudy: (id: string, assigneeId: string | null, reason?: string) => apiService.assignStudy(id, assigneeId, reason),
  getComments: (id: string) => apiService.getStudyComments(id),
  addComment: (id: string, content: string) => apiService.addStudyComment(id, content),
  getAnalytics: (params?: any) => apiService.getStudyAnalytics(params),
  bulkDownloadPdfs: (ids: string[]) => apiService.bulkDownloadPdfs(ids),
  globalSearch: (q: string) => apiService.globalSearch(q),
  signStudy: (id: string) => apiService.signStudy(id),
  unsignStudy: (id: string) => apiService.unsignStudy(id),
  duplicateStudy: (id: string) => apiService.duplicateStudy(id),
  deleteStudy: (id: string) => apiService.deleteStudy(id),
  downloadPdf: (id: string, download?: boolean) => apiService.downloadStudyPdf(id, download),
  getAuditLogs: (entityType: string, entityId: string) => apiService.getAuditLogs(entityType, entityId),
};

export const templateService = {
  getTemplates: (params?: any) => apiService.getTemplates(params),
  // Obtiene todas las páginas de plantillas (el endpoint limita el page_size a 100)
  getAllTemplates: async (params?: any) => {
    const limit = 100;
    let skip = 0;
    let total = Number.POSITIVE_INFINITY;
    let items: any[] = [];
    while (items.length < total) {
      const res = await apiService.getTemplates({ ...params, skip, limit });
      const pageItems = res.items || res || [];
      items = items.concat(pageItems);
      total = typeof res.total === "number" ? res.total : items.length;
      if (pageItems.length === 0) break;
      skip += limit;
    }
    return { items, total: items.length };
  },
  getTemplate: (id: string) => apiService.getTemplate(id),
  createTemplate: (data: any) => apiService.createTemplate(data),
  updateTemplate: (id: string, data: any) => apiService.updateTemplate(id, data),
  deleteTemplate: (id: string) => apiService.deleteTemplate(id),
};

export const hl7Service = {
  getMessages: (params?: any) => apiService.getHL7Messages(params),
};

export const syncService = {
  sync: (actions: any[], lastSync?: string) => apiService.sync(actions, lastSync),
  getPending: () => apiService.getPendingSync(),
};

export const licenseService = {
  getStatus: () => apiService.getLicenseStatus(),
  getLicenses: () => apiService.getLicenses(),
  createLicense: (data: any) => apiService.createLicense(data),
  getLicense: (id: string) => apiService.getLicense(id),
  renewLicense: (id: string, additionalDays: number) => apiService.renewLicense(id, additionalDays),
  revokeLicense: (id: string) => apiService.revokeLicense(id),
  getPublicKey: () => apiService.getPublicKey(),
  validateKey: (licenseKey: string) => apiService.validateLicenseKey(licenseKey),
  importLicense: (data: any) => apiService.importLicense(data),
};

export const notificationService = {
  getNotifications: (params?: any) => apiService.getNotifications(params),
  getUnreadCount: () => apiService.getUnreadCount(),
  markAsRead: (id: string) => apiService.markNotificationAsRead(id),
  markAllAsRead: () => apiService.markAllNotificationsAsRead(),
  deleteNotification: (id: string) => apiService.deleteNotification(id),
};

export const auditService = {
  getLogs: (params?: any) => apiService.getAuditLogList(params),
  getEntityLogs: (entityType: string, entityId: string) => apiService.getAuditLogs(entityType, entityId),
  getStats: () => apiService.getAuditStats(),
};

export const systemConfigService = {
  getAll: () => apiService.getAllSystemConfigs(),
  getCategory: (category: string) => apiService.getSystemConfigCategory(category),
  get: (key: string) => apiService.getSystemConfig(key),
  update: (key: string, value: any) => apiService.updateSystemConfig(key, value),
  initDefaults: () => apiService.initDefaultSystemConfigs(),
  getXaviaConfig: () => apiService.getXaviaConfig(),
  getImedigConfig: () => apiService.getImedigConfig(),
  getHL7Config: () => apiService.getHL7Config(),
  getDicomStorageConfig: () => apiService.getDicomStorageConfig(),
  getDicomMwlConfig: () => apiService.getDicomMwlConfig(),
  searchXaviaPatients: (params: any) => apiService.searchXaviaPatients(params),
  searchImedigPatients: (params: any) => apiService.searchImedigPatients(params),
  syncFromXavia: () => apiService.syncFromXavia(),
  syncFromImedig: () => apiService.syncFromImedig(),
  syncFromPacs: (dateFrom?: string, dateTo?: string) => apiService.syncFromPacs(dateFrom, dateTo),
};