import { useState, useEffect } from "react";
import { useAuth } from "../contexts/AuthContext";
import { userService, licenseService, systemConfigService, backupService } from "../services/api";
import { UserResponse, UserRole, LicenseStatusResponse, SystemConfigValue } from "../types";
import { useForm, Controller } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import { useSearchParams } from "react-router-dom";
import { PageHeader } from "../components/PageHeader";
import {
  Plus,
  Edit,
  Trash2,
  Shield,
  GraduationCap,
  Stethoscope,
  Cpu,
  Save,
  Loader2,
  X,
  Search,
  UserPlus,
  Key,
  Eye,
  EyeOff,
  Mail,
  Phone,
  User,
  AlertCircle,
  CheckCircle,
  Users,
  Settings,
  Server,
  Wifi,
  Database,
  HardDrive,
  Network,
  Globe,
  Lock,
  RotateCcw,
  Copy,
  Trash2 as Trash2Icon,
  Edit as EditIcon,
  FileText,
  Info,
  Bell,
  Download,
  Upload,
  Cpu as CpuIcon,
} from "lucide-react";
import { toast } from "sonner";
import { format } from "date-fns";
import { exportLocalData, downloadBackup, importLocalData, clearLocalData, getStorageInfo, formatBytes } from "../utils/backup";

const profileSchema = z.object({
  full_name: z.string().min(2, "Nombre completo requerido"),
  email: z.string().email("Email inválido").optional().or(z.literal("")),
});

const passwordSchema = z.object({
  current_password: z.string().min(1, "Contraseña actual requerida"),
  new_password: z.string().min(8, "Mínimo 8 caracteres"),
  confirm_password: z.string(),
}).refine((data) => data.new_password === data.confirm_password, {
  message: "Las contraseñas no coinciden",
  path: ["confirm_password"],
});

type ProfileForm = z.infer<typeof profileSchema>;
type PasswordForm = z.infer<typeof passwordSchema>;

const userSchema = z.object({
  username: z.string().min(3, "Mínimo 3 caracteres").max(64),
  email: z.string().email("Email inválido").optional().or(z.literal("")),
  full_name: z.string().min(2, "Nombre completo requerido"),
  role: z.enum(["admin", "especialista", "residente", "tecnico"]),
  is_active: z.boolean().default(true),
  password: z.string().min(8, "Mínimo 8 caracteres").optional(),
  confirm_password: z.string().optional(),
}).refine((data) => !data.password || data.password === data.confirm_password, {
  message: "Las contraseñas no coinciden",
  path: ["confirm_password"],
});

type UserForm = z.infer<typeof userSchema>;

const ROLE_LABELS: Record<UserRole, string> = {
  admin: "Administrador",
  especialista: "Especialista",
  residente: "Residente",
  tecnico: "Técnico",
};

const ROLE_COLORS: Record<UserRole, string> = {
  admin: "bg-purple-100 text-purple-700",
  especialista: "bg-blue-100 text-blue-700",
  residente: "bg-green-100 text-green-700",
  tecnico: "bg-slate-100 text-slate-700",
};

const ROLE_ICONS: Record<UserRole, React.ReactNode> = {
  admin: <Shield size={14} />,
  especialista: <Stethoscope size={14} />,
  residente: <GraduationCap size={14} />,
  tecnico: <Cpu size={14} />,
};

const baseTabs = [
  {
    id: "profile",
    label: "Perfil",
    description: "Sus datos personales y de contacto",
    icon: User,
  },
  {
    id: "security",
    label: "Seguridad",
    description: "Contraseña y recomendaciones de seguridad",
    icon: Shield,
  },
  {
    id: "preferences",
    label: "Datos y respaldo",
    description: "Almacenamiento local, copias de seguridad y caché",
    icon: Database,
  },
  {
    id: "system",
    label: "Sistema",
    description: "Versión, conectividad y estado del servicio",
    icon: Server,
  },
];

const adminTabs = [
  {
    id: "users",
    label: "Usuarios",
    description: "Cuentas, roles y estados de acceso",
    icon: Users,
  },
  {
    id: "license",
    label: "Licencia",
    description: "Vigencia, módulos y renovación de la licencia",
    icon: Key,
  },
  {
    id: "servers",
    label: "Servidores",
    description: "XAVIA, IMEDIG, HL7 y DICOM",
    icon: Network,
  },
];

export function SettingsPage() {
  const { user, refreshUser } = useAuth();
  const [searchParams, setSearchParams] = useSearchParams();
  const initialTab = searchParams.get("tab") === "licenses" ? "license" : searchParams.get("tab") || "profile";
  const [activeTab, setActiveTab] = useState(initialTab);
  const isAdminRole = user?.role === "admin";
  const tabs = isAdminRole ? [...baseTabs, ...adminTabs] : baseTabs;
  const navGroups = [
    { label: "Cuenta", tabs: baseTabs.filter((tab) => ["profile", "security"].includes(tab.id)) },
    { label: "Aplicación", tabs: baseTabs.filter((tab) => ["preferences", "system"].includes(tab.id)) },
    ...(isAdminRole ? [{ label: "Administración", tabs: adminTabs }] : []),
  ];
  const activeTabMeta = tabs.find((tab) => tab.id === activeTab) || baseTabs[0];
  const [saving, setSaving] = useState(false);
  const [showCurrentPassword, setShowCurrentPassword] = useState(false);
  const [showNewPassword, setShowNewPassword] = useState(false);
  const [showConfirmPassword, setShowConfirmPassword] = useState(false);

  // License state
  const [licenseStatus, setLicenseStatus] = useState<LicenseStatusResponse | null>(null);
  const [licenseLoading, setLicenseLoading] = useState(false);
  const [showRenewModal, setShowRenewModal] = useState(false);
  const [renewDays, setRenewDays] = useState(365);
  const [renewLoading, setRenewLoading] = useState(false);
  const [showImportModal, setShowImportModal] = useState(false);
  const [importJson, setImportJson] = useState("");
  const [importLoading, setImportLoading] = useState(false);

  // Backup/Restore state
  const [showBackupModal, setShowBackupModal] = useState(false);
  const [backupLoading, setBackupLoading] = useState(false);
  const [dbBackupLoading, setDbBackupLoading] = useState(false);
  const [storageInfo, setStorageInfo] = useState<{ indexedDBSize: number; localStorageSize: number; totalSize: number } | null>(null);

  // Notification preferences (local)
  const [notifyPrefs, setNotifyPrefs] = useState<Record<string, boolean>>(() => {
    try {
      const saved = JSON.parse(localStorage.getItem("radreport_notify_prefs") || "{}");
      return { notify_assigned: saved.notify_assigned ?? true, notify_sync: saved.notify_sync ?? false };
    } catch {
      return { notify_assigned: true, notify_sync: false };
    }
  });
  const toggleNotifyPref = (key: string, value: boolean) => {
    setNotifyPrefs((prev) => {
      const next = { ...prev, [key]: value };
      localStorage.setItem("radreport_notify_prefs", JSON.stringify(next));
      return next;
    });
  };

  // System health state
  const [health, setHealth] = useState<{
    status: string;
    service?: string;
    version?: string;
    license?: { valid: boolean; status: string; message: string; days_remaining: number };
  } | null>(null);
  const [healthLoading, setHealthLoading] = useState(false);

  // System config state
  const [systemConfigs, setSystemConfigs] = useState<Record<string, Record<string, SystemConfigValue>>>({});
  const [configLoading, setConfigLoading] = useState(false);
  const [activeConfigCategory, setActiveConfigCategory] = useState<string>("xavia");
  const [editingConfig, setEditingConfig] = useState<{ category: string; key: string; value: SystemConfigValue } | null>(null);
  const [editValue, setEditValue] = useState("");
  const [initConfigsLoading, setInitConfigsLoading] = useState(false);

  // User management state (for admin users tab)
  const [users, setUsers] = useState<UserResponse[]>([]);
  const [usersLoading, setUsersLoading] = useState(true);
  const [usersSearch, setUsersSearch] = useState("");
  const [usersRoleFilter, setUsersRoleFilter] = useState<UserRole | "all">("all");
  const [showUserModal, setShowUserModal] = useState(false);
  const [editingUser, setEditingUser] = useState<UserResponse | null>(null);
  const [showUserPassword, setShowUserPassword] = useState(false);
  const [showUserConfirmPassword, setShowUserConfirmPassword] = useState(false);
  const [userSubmitting, setUserSubmitting] = useState(false);

  const {
    register: registerUser,
    control: userControl,
    handleSubmit: handleSubmitUser,
    reset: resetUser,
    watch: watchUser,
    setValue: setUserValue,
    formState: { errors: userErrors },
  } = useForm<UserForm>({
    resolver: zodResolver(userSchema),
    defaultValues: {
      username: "",
      email: "",
      full_name: "",
      role: "residente",
      is_active: true,
      password: "",
      confirm_password: "",
    },
  });

  const loadUsers = async () => {
    try {
      const res = await userService.getUsers({ limit: 100 });
      setUsers(res.items || res);
    } catch (error: any) {
      toast.error(error.response?.data?.detail || "Error cargando usuarios");
    } finally {
      setUsersLoading(false);
    }
  };

  const filteredUsers = users.filter((u) => {
    const matchesSearch =
      u.full_name.toLowerCase().includes(usersSearch.toLowerCase()) ||
      u.username.toLowerCase().includes(usersSearch.toLowerCase()) ||
      (u.email?.toLowerCase().includes(usersSearch.toLowerCase()) ?? false);
    const matchesRole = usersRoleFilter === "all" || u.role === usersRoleFilter;
    return matchesSearch && matchesRole;
  });

  const openCreateUserModal = () => {
    setEditingUser(null);
    resetUser({
      username: "",
      email: "",
      full_name: "",
      role: "residente",
      is_active: true,
      password: "",
      confirm_password: "",
    });
    setShowUserModal(true);
  };

  const openEditUserModal = (u: UserResponse) => {
    setEditingUser(u);
    resetUser({
      username: u.username,
      email: u.email || "",
      full_name: u.full_name,
      role: u.role,
      is_active: u.is_active,
      password: "",
      confirm_password: "",
    });
    setShowUserModal(true);
  };

  const closeUserModal = () => {
    setShowUserModal(false);
    setEditingUser(null);
    resetUser();
  };

  const onSubmitUser = async (data: UserForm) => {
    setUserSubmitting(true);
    try {
      const payload = {
        username: data.username,
        email: data.email || undefined,
        full_name: data.full_name,
        role: data.role,
        is_active: data.is_active,
        ...(data.password ? { password: data.password } : {}),
      };

      if (editingUser) {
        await userService.updateUser(editingUser.id, payload);
        toast.success("Usuario actualizado");
      } else {
        await userService.createUser(payload);
        toast.success("Usuario creado");
      }
      closeUserModal();
      loadUsers();
    } catch (error: any) {
      toast.error(error.response?.data?.detail || "Error guardando usuario");
    } finally {
      setUserSubmitting(false);
    }
  };

  const handleDeleteUser = async (user: UserResponse) => {
    if (!confirm(`¿Eliminar al usuario ${user.full_name} (${user.username})?`)) return;
    try {
      await userService.deleteUser(user.id);
      toast.success("Usuario eliminado");
      loadUsers();
    } catch (error) {
      toast.error("Error eliminando usuario");
    }
  };

  const handleToggleUserActive = async (user: UserResponse) => {
    try {
      await userService.updateUser(user.id, { is_active: !user.is_active });
      toast.success(user.is_active ? "Usuario desactivado" : "Usuario activado");
      loadUsers();
    } catch (error) {
      toast.error("Error cambiando estado");
    }
  };

  const handleResetUserPassword = async (user: UserResponse) => {
    const newPassword = prompt(`Nueva contraseña para ${user.full_name}:`);
    if (!newPassword || newPassword.length < 8) {
      toast.error("Contraseña debe tener al menos 8 caracteres");
      return;
    }
    try {
      await userService.updateUser(user.id, { password: newPassword });
      toast.success("Contraseña restablecida");
    } catch (error) {
      toast.error("Error restableciendo contraseña");
    }
  };

  const canManageUsers = user?.role === "admin";

  const {
    register: registerProfile,
    handleSubmit: handleSubmitProfile,
    reset: resetProfile,
    formState: { errors: profileErrors },
  } = useForm<ProfileForm>({
    resolver: zodResolver(profileSchema),
    defaultValues: {
      full_name: user?.full_name || "",
      email: user?.email || "",
    },
  });

  const {
    register: registerPassword,
    handleSubmit: handleSubmitPassword,
    reset: resetPassword,
    formState: { errors: passwordErrors },
  } = useForm<PasswordForm>({
    resolver: zodResolver(passwordSchema),
  });

  const onSubmitProfile = async (data: ProfileForm) => {
    if (!user) return;
    setSaving(true);
    try {
      await userService.updateUser(user.id, {
        full_name: data.full_name.trim(),
        email: data.email?.trim() || null,
      });
      await refreshUser();
      toast.success("Perfil actualizado");
    } catch (error: any) {
      toast.error(error.response?.data?.detail || "Error actualizando perfil");
    } finally {
      setSaving(false);
    }
  };

  const onSubmitPassword = async (data: PasswordForm) => {
    if (!user) return;
    setSaving(true);
    try {
      await userService.updateUser(user.id, {
        password: data.new_password,
        current_password: data.current_password,
      });
      toast.success("Contraseña cambiada");
      resetPassword();
    } catch (error: any) {
      toast.error(error.response?.data?.detail || "Error cambiando contraseña");
    } finally {
      setSaving(false);
    }
  };

  // Load license status
  const loadLicenseStatus = async () => {
    setLicenseLoading(true);
    try {
      const status = await licenseService.getStatus();
      setLicenseStatus(status);
    } catch (error) {
      console.error("Error loading license:", error);
    } finally {
      setLicenseLoading(false);
    }
  };

  // Renew license
  const handleRenewLicense = async () => {
    if (!licenseStatus || !licenseStatus.id) return;
    setRenewLoading(true);
    try {
      await licenseService.renewLicense(licenseStatus.id, renewDays);
      toast.success(`Licencia renovada por ${renewDays} días`);
      setShowRenewModal(false);
      setRenewDays(365);
      loadLicenseStatus();
    } catch (error: any) {
      toast.error(error.response?.data?.detail || "Error renovando licencia");
    } finally {
      setRenewLoading(false);
    }
  };

  // Import license
  const handleImportLicense = async () => {
    if (!importJson.trim()) {
      toast.error("Pegue el JSON de la licencia");
      return;
    }
    setImportLoading(true);
    try {
      const data = JSON.parse(importJson);
      // Validate required fields
      const required = ["license_key", "signature", "hospital_name", "hospital_code", "expires_at", "max_users", "max_studies_per_month", "modules_enabled"];
      for (const field of required) {
        if (!data[field]) {
          throw new Error(`Campo requerido faltante: ${field}`);
        }
      }
      await licenseService.importLicense(data);
      toast.success("Licencia importada correctamente");
      setShowImportModal(false);
      setImportJson("");
      loadLicenseStatus();
    } catch (error: any) {
      toast.error(error.message || "Error importando licencia (JSON inválido o campos faltantes)");
    } finally {
      setImportLoading(false);
    }
  };

  // Backup/Restore handlers
  const loadStorageInfo = async () => {
    try {
      const info = await getStorageInfo();
      setStorageInfo(info);
    } catch (error) {
      console.error("Error loading storage info:", error);
    }
  };

  const handleExportBackup = async () => {
    setBackupLoading(true);
    try {
      const backup = await exportLocalData();
      downloadBackup(backup);
      toast.success("Backup exportado correctamente");
    } catch (error: any) {
      toast.error(`Error exportando backup: ${error.message}`);
    } finally {
      setBackupLoading(false);
    }
  };

  const handleImportBackup = async (file: File) => {
    setBackupLoading(true);
    try {
      const text = await file.text();
      const backup = JSON.parse(text);
      const result = await importLocalData(backup);
      if (result.success) {
        toast.success(result.message);
        setShowBackupModal(false);
        // Reload page to apply changes
        setTimeout(() => window.location.reload(), 1500);
      } else {
        toast.error(result.message);
      }
    } catch (error: any) {
      toast.error(`Error importando backup: ${error.message}`);
    } finally {
      setBackupLoading(false);
    }
  };

  // Respaldo / restauración real de la base de datos SQLite (solo admin)
  const handleDownloadDatabaseBackup = async () => {
    setDbBackupLoading(true);
    try {
      const response = await backupService.downloadDatabase();
      const blob = response.data;
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = `radreport-db-${format(new Date(), "yyyyMMdd-HHmmss")}.db`;
      a.click();
      window.URL.revokeObjectURL(url);
      toast.success("Respaldo de la base de datos descargado");
    } catch (error: any) {
      toast.error(error.response?.data?.detail || "Error descargando el respaldo de la base de datos");
    } finally {
      setDbBackupLoading(false);
    }
  };

  const handleRestoreDatabaseBackup = async (file: File) => {
    if (!file.name.match(/\.(db|sqlite|sqlite3|bak)$/i)) {
      if (!confirm("El archivo no tiene extensión de base de datos SQLite. ¿Continuar de todas formas?")) return;
    }
    if (!confirm("Esto reemplazará TODA la base de datos actual (pacientes, estudios, usuarios, auditoría). Se guardará una copia automática del estado actual en el servidor. ¿Desea continuar?")) return;
    setDbBackupLoading(true);
    try {
      const res = await backupService.restoreDatabase(file);
      toast.success(res.detail || "Base de datos restaurada correctamente");
      setTimeout(() => window.location.reload(), 1500);
    } catch (error: any) {
      toast.error(error.response?.data?.detail || "Error restaurando la base de datos");
    } finally {
      setDbBackupLoading(false);
    }
  };

  const handleClearCache = async () => {
    if (!confirm("¿Está seguro? Esto eliminará todos los borradores locales, acciones pendientes de sincronizar y preferencias (excepto el tema).")) return;
    setBackupLoading(true);
    try {
      const result = await clearLocalData();
      if (result.success) {
        toast.success(result.message);
        setTimeout(() => window.location.reload(), 1500);
      } else {
        toast.error(result.message);
      }
    } catch (error: any) {
      toast.error(`Error limpiando caché: ${error.message}`);
    } finally {
      setBackupLoading(false);
    }
  };

  // Load system configs
  const loadSystemConfigs = async () => {
    setConfigLoading(true);
    try {
      const configs = await systemConfigService.getAll();
      setSystemConfigs(configs);
      // Set first category as active
      const firstCategory = Object.keys(configs)[0];
      if (firstCategory) setActiveConfigCategory(firstCategory);
    } catch (error) {
      console.error("Error loading system configs:", error);
    } finally {
      setConfigLoading(false);
    }
  };

  const loadHealth = async () => {
    setHealthLoading(true);
    try {
      const base = (import.meta.env.VITE_API_URL || "/api/v1")
        .replace(/\/+$/, "")
        .replace(/\/api\/v1$/, "");
      const response = await fetch(`${base}/health`, { headers: { Accept: "application/json" } });
      if (!response.ok) throw new Error(`HTTP ${response.status}`);
      setHealth(await response.json());
    } catch {
      setHealth(null);
    } finally {
      setHealthLoading(false);
    }
  };

  const handleTabChange = (tabId: string) => {
    setActiveTab(tabId);
    setSearchParams({ tab: tabId });
  };

  useEffect(() => {
    const allowedTabs = tabs.map((tab) => tab.id);
    if (!allowedTabs.includes(activeTab)) {
      setActiveTab("profile");
      setSearchParams({ tab: "profile" });
      return;
    }
    if (activeTab === "users") loadUsers();
    if (activeTab === "license") loadLicenseStatus();
    if (activeTab === "servers") loadSystemConfigs();
    if (activeTab === "preferences") loadStorageInfo();
    if (activeTab === "system") loadHealth();
  }, [activeTab, user?.role]);

  const handleConfigEdit = (category: string, key: string, config: SystemConfigValue) => {
    setActiveConfigCategory(category);
    setEditingConfig({ category, key, value: config });
    setEditValue(typeof config.value === "object" ? JSON.stringify(config.value, null, 2) : String(config.value));
  };

  const handleConfigSave = async () => {
    if (!editingConfig) return;
    setSaving(true);
    try {
      let value: any = editValue;
      if (editingConfig.value.type === "json") {
        value = JSON.parse(editValue);
      } else if (editingConfig.value.type === "int") {
        value = parseInt(editValue, 10);
      } else if (editingConfig.value.type === "bool") {
        value = editValue.toLowerCase() === "true" || editValue === "1";
      }
      await systemConfigService.update(editingConfig.key, value);
      toast.success("Configuración actualizada");
      setEditingConfig(null);
      loadSystemConfigs();
    } catch (error: any) {
      toast.error(error.response?.data?.detail || "Error guardando configuración");
    } finally {
      setSaving(false);
    }
  };

  const handleInitDefaults = async () => {
    if (!confirm("¿Inicializar configuraciones por defecto? Esto sobrescribirá valores existentes.")) return;
    setInitConfigsLoading(true);
    try {
      await systemConfigService.initDefaults();
      toast.success("Configuraciones por defecto inicializadas");
      loadSystemConfigs();
    } catch (error: any) {
      toast.error(error.response?.data?.detail || "Error inicializando");
    } finally {
      setInitConfigsLoading(false);
    }
  };

  const systemInfo = {
    version: health?.version || import.meta.env.VITE_APP_VERSION || "0.1.0",
    build: import.meta.env.PROD ? "Producción" : "Desarrollo",
    service: health?.service || "RadReport",
    api: healthLoading ? "Comprobando…" : health?.status === "ok" ? "Conectada" : "No disponible",
    license: health?.license?.valid
      ? `Válida · ${health.license.days_remaining} días`
      : health?.license?.message || "No disponible",
    connection: navigator.onLine ? "En línea" : "Sin conexión",
    offline_support: "Sí",
  };

  const formatLicenseDate = (dateStr?: string) => {
    if (!dateStr) return "—";
    return new Date(dateStr).toLocaleDateString("es-ES", {
      day: "2-digit",
      month: "2-digit",
      year: "numeric",
      hour: "2-digit",
      minute: "2-digit",
    });
  };

  const getLicenseStatusColor = (status: string) => {
    switch (status) {
      case "active": return "bg-green-100 text-green-700";
      case "expired": return "bg-red-100 text-red-700";
      case "revoked": return "bg-slate-100 text-slate-700";
      case "pending": return "bg-yellow-100 text-yellow-700";
      default: return "bg-slate-100 text-slate-700";
    }
  };

  const renderConfigValue = (value: any, type: string, isSensitive: boolean) => {
    if (isSensitive) return "••••••••";
    if (type === "json") return <pre className="whitespace-pre-wrap text-xs font-mono bg-slate-50 p-2 rounded">{JSON.stringify(value, null, 2)}</pre>;
    return String(value);
  };

  const ActiveTabIcon = activeTabMeta.icon;

  return (
    <div className="max-w-7xl mx-auto space-y-6">
      {/* Header */}
      <PageHeader
        icon={<Settings size={22} />}
        title="Configuración"
        subtitle="Cuenta, preferencias y administración de RadReport"
        actions={
          user ? (
            <div className="inline-flex items-center gap-3 rounded-2xl border border-slate-200 bg-white px-3 py-2 shadow-sm">
              <div className="h-9 w-9 rounded-full bg-primary-100 text-primary-700 flex items-center justify-center font-bold">
                {user.full_name?.charAt(0).toUpperCase()}
              </div>
              <div className="min-w-0">
                <p className="text-sm font-semibold text-slate-900 truncate max-w-[180px]">{user.full_name}</p>
                <span className={`inline-flex items-center gap-1 rounded-full px-2 py-0.5 text-[11px] font-medium ${ROLE_COLORS[user.role]}`}>
                  {ROLE_ICONS[user.role]}
                  {ROLE_LABELS[user.role]}
                </span>
              </div>
            </div>
          ) : undefined
        }
      />

      <div className="grid grid-cols-1 lg:grid-cols-[240px_minmax(0,1fr)] gap-6 items-start">
        {/* Settings navigation */}
        <aside className="bg-white rounded-2xl border border-slate-200/80 shadow-sm p-3 lg:sticky lg:top-20">
          <nav aria-label="Secciones de configuración" className="space-y-4">
            {navGroups.map((group) => (
              <div key={group.label}>
                <p className="px-3 pb-1.5 text-[11px] font-semibold uppercase tracking-wider text-slate-400">
                  {group.label}
                </p>
                <div className="space-y-1">
                  {group.tabs.map((tab) => {
                    const Icon = tab.icon;
                    const isActive = activeTab === tab.id;
                    return (
                      <button
                        key={tab.id}
                        type="button"
                        onClick={() => handleTabChange(tab.id)}
                        aria-current={isActive ? "page" : undefined}
                        className={`w-full flex items-center gap-3 rounded-xl px-3 py-2.5 text-sm text-left transition-colors ${
                          isActive
                            ? "bg-primary-50 text-primary-700 font-semibold ring-1 ring-primary-100"
                            : "text-slate-600 hover:bg-slate-50 hover:text-slate-900"
                        }`}
                      >
                        <Icon size={18} className={isActive ? "text-primary-600" : "text-slate-400"} />
                        <span className="flex-1">{tab.label}</span>
                        {isActive && <span className="h-1.5 w-1.5 rounded-full bg-primary-500" />}
                      </button>
                    );
                  })}
                </div>
              </div>
            ))}
          </nav>
          <div className="mt-4 rounded-xl border border-slate-100 bg-slate-50 p-3 text-xs text-slate-500">
            <p className="flex items-center gap-1.5 font-medium text-slate-600">
              <Lock size={13} /> Acceso por rol
            </p>
            <p className="mt-1 leading-relaxed">
              {isAdminRole
                ? "Como administrador puede gestionar usuarios, licencia y servidores."
                : "Las opciones de administración solo están disponibles para administradores."}
            </p>
          </div>
        </aside>

        {/* Active section */}
        <div className="min-w-0 bg-white rounded-2xl border border-slate-200/80 shadow-sm">
          <div className="px-5 sm:px-6 py-4 border-b border-slate-100 flex items-center gap-3">
            <div className="rounded-xl bg-primary-50 p-2 text-primary-600">
              <ActiveTabIcon size={18} />
            </div>
            <div>
              <h2 className="text-base font-semibold text-slate-900">{activeTabMeta.label}</h2>
              <p className="text-xs text-slate-500 mt-0.5">{activeTabMeta.description}</p>
            </div>
          </div>
          <div className="p-5 sm:p-6">
          {/* Profile Tab */}
          {activeTab === "profile" && (
            <form onSubmit={handleSubmitProfile(onSubmitProfile)} className="space-y-6">
              <div className="flex items-center gap-6">
                <div className="w-20 h-20 rounded-full bg-primary-100 flex items-center justify-center text-2xl font-bold text-primary-700">
                  {user?.full_name?.charAt(0).toUpperCase()}
                </div>
                <div>
                  <h3 className="text-lg font-semibold text-slate-900">{user?.full_name}</h3>
                  <p className="text-slate-500">{user ? ROLE_LABELS[user.role] || user.role : ""}</p>
                  <p className="text-sm text-slate-400 mt-1">Usuario: {user?.username}</p>
                </div>
              </div>

              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div>
                  <label className="block text-sm font-medium text-slate-700 mb-1">Nombre Completo *</label>
                  <input
                    {...registerProfile("full_name")}
                    className="w-full px-3 py-2 border border-slate-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
                  />
                  {profileErrors.full_name && <p className="mt-1 text-sm text-red-600">{profileErrors.full_name.message}</p>}
                </div>
                <div>
                  <label className="block text-sm font-medium text-slate-700 mb-1">Email</label>
                  <input
                    {...registerProfile("email")}
                    type="email"
                    className="w-full px-3 py-2 border border-slate-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
                  />
                  {profileErrors.email && <p className="mt-1 text-sm text-red-600">{profileErrors.email.message}</p>}
                </div>
              </div>

              <div className="pt-4 border-t border-slate-100">
                <button type="submit" disabled={saving} className="btn-primary flex items-center gap-2">
                  {saving ? <Loader2 size={18} className="animate-spin" /> : <Save size={18} />}
                  {saving ? "Guardando..." : "Guardar Cambios"}
                </button>
              </div>
            </form>
          )}

          {/* Security Tab */}
          {activeTab === "security" && (
            <div className="space-y-8">
              <div>
                <h3 className="text-lg font-semibold text-slate-900 mb-4 flex items-center gap-2">
                  <Key size={20} className="text-primary-600" />
                  Cambiar Contraseña
                </h3>
                <form onSubmit={handleSubmitPassword(onSubmitPassword)} className="space-y-4 max-w-md">
                  <div>
                    <label className="block text-sm font-medium text-slate-700 mb-1">Contraseña Actual *</label>
                    <div className="relative">
                      <input
                        {...registerPassword("current_password")}
                        type={showCurrentPassword ? "text" : "password"}
                        className="w-full px-3 py-2 border border-slate-200 rounded-lg pr-10 focus:outline-none focus:ring-2 focus:ring-primary-500"
                      />
                      <button
                        type="button"
                        onClick={() => setShowCurrentPassword(!showCurrentPassword)}
                        className="absolute right-3 top-1/2 -translate-y-1/2 text-slate-400 hover:text-slate-600"
                      >
                        {showCurrentPassword ? <EyeOff size={20} /> : <Eye size={20} />}
                      </button>
                    </div>
                    {passwordErrors.current_password && <p className="mt-1 text-sm text-red-600">{passwordErrors.current_password.message}</p>}
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-slate-700 mb-1">Nueva Contraseña *</label>
                    <div className="relative">
                      <input
                        {...registerPassword("new_password")}
                        type={showNewPassword ? "text" : "password"}
                        className="w-full px-3 py-2 border border-slate-200 rounded-lg pr-10 focus:outline-none focus:ring-2 focus:ring-primary-500"
                      />
                      <button
                        type="button"
                        onClick={() => setShowNewPassword(!showNewPassword)}
                        className="absolute right-3 top-1/2 -translate-y-1/2 text-slate-400 hover:text-slate-600"
                      >
                        {showNewPassword ? <EyeOff size={20} /> : <Eye size={20} />}
                      </button>
                    </div>
                    {passwordErrors.new_password && <p className="mt-1 text-sm text-red-600">{passwordErrors.new_password.message}</p>}
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-slate-700 mb-1">Confirmar Nueva Contraseña *</label>
                    <div className="relative">
                      <input
                        {...registerPassword("confirm_password")}
                        type={showConfirmPassword ? "text" : "password"}
                        className="w-full px-3 py-2 border border-slate-200 rounded-lg pr-10 focus:outline-none focus:ring-2 focus:ring-primary-500"
                      />
                      <button
                        type="button"
                        onClick={() => setShowConfirmPassword(!showConfirmPassword)}
                        className="absolute right-3 top-1/2 -translate-y-1/2 text-slate-400 hover:text-slate-600"
                      >
                        {showConfirmPassword ? <EyeOff size={20} /> : <Eye size={20} />}
                      </button>
                    </div>
                    {passwordErrors.confirm_password && <p className="mt-1 text-sm text-red-600">{passwordErrors.confirm_password.message}</p>}
                  </div>
                  <button type="submit" disabled={saving} className="btn-primary flex items-center gap-2">
                    {saving ? <Loader2 size={18} className="animate-spin" /> : <Key size={18} />}
                    {saving ? "Cambiando..." : "Cambiar Contraseña"}
                  </button>
                </form>
              </div>

              <div className="pt-6 border-t border-slate-100">
                <h3 className="text-lg font-semibold text-slate-900 mb-4 flex items-center gap-2">
                  <Shield size={20} className="text-primary-600" />
                  Sesiones Activas
                </h3>
                <div className="bg-slate-50 rounded-lg p-4">
                  <p className="text-slate-600">Esta es la única sesión activa.</p>
                  <p className="text-sm text-slate-500 mt-1">La gestión de sesiones múltiples estará disponible próximamente.</p>
                </div>
              </div>
            </div>
          )}

          {/* Preferences Tab */}
          {activeTab === "preferences" && (
            <div className="space-y-8">
              <div>
                <h3 className="text-lg font-semibold text-slate-900 flex items-center gap-2">
                  <Bell size={20} className="text-primary-600" />
                  Notificaciones
                </h3>
                <p className="text-sm text-slate-500 mt-1">
                  Elija qué avisos desea recibir en este dispositivo. Se guardan localmente.
                </p>
                <div className="mt-4 space-y-3">
                  {[
                    {
                      key: "notify_assigned",
                      title: "Notificaciones de estudios asignados",
                      description: "Recibir alerta cuando se le asigne un nuevo estudio",
                    },
                    {
                      key: "notify_sync",
                      title: "Notificaciones de sincronización",
                      description: "Alertas cuando hay datos pendientes de sincronizar",
                    },
                  ].map((pref) => (
                    <label
                      key={pref.key}
                      className="flex items-center justify-between gap-4 p-4 bg-slate-50 rounded-lg cursor-pointer"
                    >
                      <div>
                        <p className="font-medium text-slate-900">{pref.title}</p>
                        <p className="text-sm text-slate-500">{pref.description}</p>
                      </div>
                      <input
                        type="checkbox"
                        checked={notifyPrefs[pref.key]}
                        onChange={(e) => toggleNotifyPref(pref.key, e.target.checked)}
                        className="w-5 h-5 text-primary-600 rounded focus:ring-primary-500"
                      />
                    </label>
                  ))}
                </div>
              </div>

              <div className="pt-6 border-t border-slate-100">
                <h3 className="text-lg font-semibold text-slate-900 mb-4 flex items-center gap-2">
                  <Database size={20} className="text-primary-600" />
                  Datos Offline
                </h3>
                <div className="bg-slate-50 rounded-lg p-4">
                  <p className="text-slate-600">RadReport guarda automáticamente sus borradores localmente para trabajar sin conexión.</p>
                  
                  {/* Storage Info */}
                  {storageInfo && (
                    <div className="mt-3 p-3 bg-white rounded border border-slate-200 text-sm">
                      <div className="flex flex-wrap gap-4 text-slate-700">
                        <span><strong>IndexedDB:</strong> {formatBytes(storageInfo.indexedDBSize)}</span>
                        <span><strong>localStorage:</strong> {formatBytes(storageInfo.localStorageSize)}</span>
                        <span className="font-medium"><strong>Total:</strong> {formatBytes(storageInfo.totalSize)}</span>
                      </div>
                    </div>
                  )}
                  
                  <div className="mt-4 flex flex-wrap gap-3">
                    <button 
                      onClick={handleExportBackup}
                      disabled={backupLoading}
                      className="btn-secondary flex items-center gap-2"
                    >
                      <Download size={18} />
                      Exportar Datos Locales
                    </button>
                    <button 
                      onClick={() => { loadStorageInfo(); setShowBackupModal(true); }}
                      disabled={backupLoading}
                      className="btn-secondary flex items-center gap-2"
                    >
                      <Upload size={18} />
                      Importar Datos
                    </button>
                    <button 
                      onClick={handleClearCache}
                      disabled={backupLoading}
                      className="btn-secondary flex items-center gap-2 text-red-600 hover:bg-red-50"
                    >
                      <AlertCircle size={18} />
                      Limpiar Caché Local
                    </button>
                  </div>
                </div>
              </div>

              {isAdminRole && (
                <div className="pt-6 border-t border-slate-100">
                  <h3 className="text-lg font-semibold text-slate-900 mb-1 flex items-center gap-2">
                    <HardDrive size={20} className="text-primary-600" />
                    Respaldo de la base de datos
                  </h3>
                  <p className="text-sm text-slate-500 mb-4">
                    Descargue una copia completa y consistente de la base de datos SQLite del servidor o restáurela desde un archivo. Solo administradores.
                  </p>
                  <div className="bg-slate-50 rounded-xl p-4 border border-slate-200/80">
                    <div className="flex flex-wrap gap-3">
                      <button
                        type="button"
                        onClick={handleDownloadDatabaseBackup}
                        disabled={dbBackupLoading}
                        className="btn-secondary flex items-center gap-2"
                      >
                        {dbBackupLoading ? <Loader2 size={18} className="animate-spin" /> : <Download size={18} />}
                        Descargar respaldo (.db)
                      </button>
                      <label className={`btn-secondary flex items-center gap-2 cursor-pointer ${dbBackupLoading ? "opacity-50 pointer-events-none" : ""}`}>
                        {dbBackupLoading ? <Loader2 size={18} className="animate-spin" /> : <Upload size={18} />}
                        Restaurar base de datos
                        <input
                          type="file"
                          accept=".db,.sqlite,.sqlite3,.bak"
                          className="hidden"
                          onChange={(e) => {
                            const file = e.target.files?.[0];
                            e.target.value = "";
                            if (file) handleRestoreDatabaseBackup(file);
                          }}
                        />
                      </label>
                    </div>
                    <p className="text-xs text-slate-500 mt-3">
                      La restauración valida que el archivo sea una base SQLite íntegra de RadReport y conserva una copia del estado anterior en el servidor.
                    </p>
                  </div>
                </div>
              )}
            </div>
          )}

          {/* System Tab */}
          {activeTab === "system" && (
            <div className="space-y-6">
              <div className="flex items-center justify-between gap-3">
                <div>
                  <h3 className="text-lg font-semibold text-slate-900">Estado del servicio</h3>
                  <p className="text-sm text-slate-500 mt-0.5">
                    Información obtenida en tiempo real del servidor RadReport.
                  </p>
                </div>
                <button
                  type="button"
                  onClick={loadHealth}
                  disabled={healthLoading}
                  className="btn-secondary flex items-center gap-2 shrink-0"
                >
                  <RotateCcw size={16} className={healthLoading ? "animate-spin" : ""} />
                  Actualizar
                </button>
              </div>

              <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-4">
                <InfoTile label="Aplicación" value={systemInfo.service} icon={<Server size={18} />} />
                <InfoTile label="Versión" value={systemInfo.version} icon={<Info size={18} />} />
                <InfoTile label="Entorno" value={systemInfo.build} icon={<Globe size={18} />} />
                <InfoTile
                  label="API Backend"
                  value={systemInfo.api}
                  icon={<Wifi size={18} />}
                  tone={health?.status === "ok" ? "ok" : "error"}
                />
                <InfoTile
                  label="Licencia"
                  value={systemInfo.license}
                  icon={<Key size={18} />}
                  tone={health?.license?.valid ? "ok" : "warn"}
                />
                <InfoTile
                  label="Conexión"
                  value={systemInfo.connection}
                  icon={<Network size={18} />}
                  tone={navigator.onLine ? "ok" : "warn"}
                />
              </div>

              <div className="rounded-xl border border-slate-200 bg-slate-50 p-4">
                <p className="text-sm font-medium text-slate-700 flex items-center gap-2">
                  <Wifi size={16} className="text-primary-600" />
                  Estado de conectividad
                </p>
                <div className="mt-3 grid grid-cols-1 sm:grid-cols-2 gap-3">
                  <div className={`rounded-lg border p-4 flex items-start gap-3 ${health?.status === "ok" ? "border-emerald-200 bg-emerald-50" : "border-red-200 bg-red-50"}`}>
                    {health?.status === "ok" ? (
                      <CheckCircle size={22} className="text-emerald-600 shrink-0" />
                    ) : (
                      <AlertCircle size={22} className="text-red-600 shrink-0" />
                    )}
                    <div>
                      <p className={`font-medium ${health?.status === "ok" ? "text-emerald-800" : "text-red-800"}`}>
                        Servidor / API
                      </p>
                      <p className={`text-sm ${health?.status === "ok" ? "text-emerald-700" : "text-red-700"}`}>
                        {healthLoading
                          ? "Comprobando…"
                          : health?.status === "ok"
                            ? "Conectado y respondiendo"
                            : "No se pudo contactar con el backend"}
                      </p>
                    </div>
                  </div>
                  <div className={`rounded-lg border p-4 flex items-start gap-3 ${navigator.onLine ? "border-emerald-200 bg-emerald-50" : "border-amber-200 bg-amber-50"}`}>
                    {navigator.onLine ? (
                      <CheckCircle size={22} className="text-emerald-600 shrink-0" />
                    ) : (
                      <AlertCircle size={22} className="text-amber-600 shrink-0" />
                    )}
                    <div>
                      <p className={`font-medium ${navigator.onLine ? "text-emerald-800" : "text-amber-800"}`}>
                        Este dispositivo
                      </p>
                      <p className={`text-sm ${navigator.onLine ? "text-emerald-700" : "text-amber-700"}`}>
                        {navigator.onLine
                          ? "En línea · borradores offline disponibles"
                          : "Sin conexión · trabajando con datos locales"}
                      </p>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          )}

          {/* Users Tab (Admin only) */}
          {activeTab === "users" && (
            <div className="space-y-6">
              {!canManageUsers ? (
                <div className="text-center py-16 bg-white rounded-2xl border border-slate-200/80 shadow-sm">
                  <Shield className="w-16 h-16 mx-auto text-slate-300 mb-4" />
                  <h2 className="text-xl font-semibold text-slate-900 mb-2">Acceso restringido</h2>
                  <p className="text-slate-500">Solo los administradores pueden gestionar usuarios.</p>
                </div>
              ) : (
                <>
                  {/* Header */}
                  <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
                    <div>
                      <h3 className="text-lg font-semibold text-slate-900 mb-1 flex items-center gap-2">
                        <Users size={20} className="text-primary-600" />
                        Gestión de Usuarios
                      </h3>
                      <p className="text-slate-500 text-sm">Administrar cuentas, roles y permisos</p>
                    </div>
                    <button onClick={openCreateUserModal} className="btn-primary flex items-center gap-2">
                      <UserPlus size={18} />
                      Nuevo Usuario
                    </button>
                  </div>

                  {/* Search & Filters */}
                  <div className="bg-white rounded-2xl border border-slate-200/80 shadow-sm p-4">
                    <div className="flex flex-col sm:flex-row gap-4">
                      <div className="relative flex-1 max-w-md">
                        <Search className="absolute left-3 top-1/2 -translate-y-1/2 text-slate-400" size={18} />
                        <input
                          type="text"
                          placeholder="Buscar por nombre, usuario o email..."
                          value={usersSearch}
                          onChange={(e) => setUsersSearch(e.target.value)}
                          className="w-full pl-10 pr-4 py-2 border border-slate-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
                        />
                      </div>
                      <select
                        value={usersRoleFilter}
                        onChange={(e) => setUsersRoleFilter(e.target.value as UserRole | "all")}
                        className="px-4 py-2 border border-slate-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
                      >
                        <option value="all">Todos los roles</option>
                        <option value="admin">Administrador</option>
                        <option value="especialista">Especialista</option>
                        <option value="residente">Residente</option>
                        <option value="tecnico">Técnico</option>
                      </select>
                    </div>
                  </div>

                  {/* Users Table */}
                  <div className="bg-white rounded-2xl border border-slate-200/80 shadow-sm overflow-hidden">
                    {usersLoading ? (
                      <div className="flex items-center justify-center py-12">
                        <Loader2 size={24} className="animate-spin text-primary-600" />
                      </div>
                    ) : (
                      <div className="overflow-x-auto">
                        <table className="w-full">
                          <thead className="bg-slate-50 border-b border-slate-100">
                            <tr>
                              <th className="px-6 py-3 text-left text-xs font-semibold text-slate-500 uppercase tracking-wider">Usuario</th>
                              <th className="px-6 py-3 text-left text-xs font-semibold text-slate-500 uppercase tracking-wider">Nombre</th>
                              <th className="px-6 py-3 text-left text-xs font-semibold text-slate-500 uppercase tracking-wider">Email</th>
                              <th className="px-6 py-3 text-left text-xs font-semibold text-slate-500 uppercase tracking-wider">Rol</th>
                              <th className="px-6 py-3 text-left text-xs font-semibold text-slate-500 uppercase tracking-wider">Estado</th>
                              <th className="px-6 py-3 text-left text-xs font-semibold text-slate-500 uppercase tracking-wider">Creado</th>
                              <th className="px-6 py-3 text-right text-xs font-semibold text-slate-500 uppercase tracking-wider">Acciones</th>
                            </tr>
                          </thead>
                          <tbody className="divide-y divide-slate-100">
                            {filteredUsers.length === 0 ? (
                              <tr>
                                <td colSpan={7} className="px-6 py-12 text-center text-slate-500">
                                  <User size={24} className="mx-auto text-slate-300 mb-2" />
                                  <p>No se encontraron usuarios</p>
                                </td>
                              </tr>
                            ) : (
                              filteredUsers.map((user) => (
                                <tr key={user.id} className="hover:bg-slate-50">
                                  <td className="px-6 py-4">
                                    <div className="font-mono text-sm text-slate-900">{user.username}</div>
                                  </td>
                                  <td className="px-6 py-4">
                                    <div className="font-medium text-slate-900">{user.full_name}</div>
                                  </td>
                                  <td className="px-6 py-4">
                                    <div className="text-sm text-slate-500">{user.email || "—"}</div>
                                  </td>
                                  <td className="px-6 py-4">
                                    <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${ROLE_COLORS[user.role]}`}>
                                      {ROLE_ICONS[user.role]}
                                      {ROLE_LABELS[user.role]}
                                    </span>
                                  </td>
                                  <td className="px-6 py-4">
                                    <label className="flex items-center gap-2 cursor-pointer">
                                      <input
                                        type="checkbox"
                                        checked={user.is_active}
                                        onChange={() => handleToggleUserActive(user)}
                                        className="w-4 h-4 text-primary-600 rounded border-slate-300 focus:ring-primary-500"
                                      />
                                      <span className="text-sm font-medium">
                                        {user.is_active ? "Activo" : "Inactivo"}
                                      </span>
                                    </label>
                                  </td>
                                  <td className="px-6 py-4 text-sm text-slate-500">
                                    {new Date(user.created_at).toLocaleDateString("es-ES", {
                                      day: "2-digit",
                                      month: "2-digit",
                                      year: "numeric",
                                    })}
                                  </td>
                                  <td className="px-6 py-4 text-right">
                                    <div className="flex items-center justify-end gap-2">
                                      <button
                                        onClick={() => openEditUserModal(user)}
                                        className="p-2 text-slate-400 hover:text-primary-600 hover:bg-primary-50 rounded-lg"
                                        title="Editar"
                                      >
                                        <Edit size={18} />
                                      </button>
                                      <button
                                        onClick={() => handleResetUserPassword(user)}
                                        className="p-2 text-slate-400 hover:text-blue-600 hover:bg-blue-50 rounded-lg"
                                        title="Restablecer contraseña"
                                      >
                                        <Key size={18} />
                                      </button>
                                      <button
                                        onClick={() => handleDeleteUser(user)}
                                        disabled={user.username === "admin"}
                                        className="p-2 text-slate-400 hover:text-red-600 hover:bg-red-50 rounded-lg disabled:opacity-30 disabled:cursor-not-allowed"
                                        title="Eliminar"
                                      >
                                        <Trash2 size={18} />
                                      </button>
                                    </div>
                                  </td>
                                </tr>
                              ))
                            )}
                          </tbody>
                        </table>
                      </div>
                    )}
                  </div>

                  {/* Create/Edit Modal */}
                  {showUserModal && (
                    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/50">
                      <div className="bg-white rounded-xl shadow-xl max-w-md w-full max-h-[90vh] overflow-y-auto">
                        <div className="p-6 border-b border-slate-100 flex items-center justify-between">
                          <h2 className="text-xl font-semibold text-slate-900">
                            {editingUser ? "Editar Usuario" : "Nuevo Usuario"}
                          </h2>
                          <button onClick={closeUserModal} className="p-2 text-slate-400 hover:text-slate-600">
                            <X size={24} />
                          </button>
                        </div>
                        <form onSubmit={handleSubmitUser(onSubmitUser)} className="p-6 space-y-4">
                          <div>
                            <label className="block text-sm font-medium text-slate-700 mb-1">Usuario *</label>
                            <input
                              {...registerUser("username")}
                              disabled={!!editingUser}
                              className="w-full px-3 py-2 border border-slate-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500 disabled:bg-slate-50"
                            />
                            {userErrors.username && <p className="mt-1 text-sm text-red-600">{userErrors.username.message}</p>}
                          </div>

                          <div>
                            <label className="block text-sm font-medium text-slate-700 mb-1">Nombre Completo *</label>
                            <input
                              {...registerUser("full_name")}
                              className="w-full px-3 py-2 border border-slate-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
                            />
                            {userErrors.full_name && <p className="mt-1 text-sm text-red-600">{userErrors.full_name.message}</p>}
                          </div>

                          <div>
                            <label className="block text-sm font-medium text-slate-700 mb-1">Email</label>
                            <input
                              {...registerUser("email")}
                              type="email"
                              className="w-full px-3 py-2 border border-slate-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
                            />
                            {userErrors.email && <p className="mt-1 text-sm text-red-600">{userErrors.email.message}</p>}
                          </div>

                          <div>
                            <label className="block text-sm font-medium text-slate-700 mb-1">Rol *</label>
                            <Controller
                              name="role"
                              control={userControl}
                              render={({ field }) => (
                                <select
                                  {...field}
                                  className="w-full px-3 py-2 border border-slate-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
                                >
                                  <option value="admin">Administrador</option>
                                  <option value="especialista">Especialista</option>
                                  <option value="residente">Residente</option>
                                  <option value="tecnico">Técnico</option>
                                </select>
                              )}
                            />
                          </div>

                          {editingUser ? (
                            <>
                              <div className="pt-4 border-t border-slate-100">
                                <label className="block text-sm font-medium text-slate-700 mb-1">
                                  {watchUser("password") ? "Nueva Contraseña (dejar vacío para no cambiar)" : "Contraseña"}
                                </label>
                                <div className="relative">
                                  <input
                                    {...registerUser("password")}
                                    type={showUserPassword ? "text" : "password"}
                                    className="w-full px-3 py-2 border border-slate-200 rounded-lg pr-10 focus:outline-none focus:ring-2 focus:ring-primary-500"
                                  />
                                  <button
                                    type="button"
                                    onClick={() => setShowUserPassword(!showUserPassword)}
                                    className="absolute right-3 top-1/2 -translate-y-1/2 text-slate-400 hover:text-slate-600"
                                  >
                                    {showUserPassword ? <EyeOff size={20} /> : <Eye size={20} />}
                                  </button>
                                </div>
                                {userErrors.password && <p className="mt-1 text-sm text-red-600">{userErrors.password.message}</p>}
                              </div>
                              <div>
                                <label className="block text-sm font-medium text-slate-700 mb-1">Confirmar Contraseña</label>
                                <div className="relative">
                                  <input
                                    {...registerUser("confirm_password")}
                                    type={showUserConfirmPassword ? "text" : "password"}
                                    className="w-full px-3 py-2 border border-slate-200 rounded-lg pr-10 focus:outline-none focus:ring-2 focus:ring-primary-500"
                                  />
                                  <button
                                    type="button"
                                    onClick={() => setShowUserConfirmPassword(!showUserConfirmPassword)}
                                    className="absolute right-3 top-1/2 -translate-y-1/2 text-slate-400 hover:text-slate-600"
                                  >
                                    {showUserConfirmPassword ? <EyeOff size={20} /> : <Eye size={20} />}
                                  </button>
                                </div>
                                {userErrors.confirm_password && <p className="mt-1 text-sm text-red-600">{userErrors.confirm_password.message}</p>}
                              </div>
                            </>
                          ) : (
                            <>
                              <div>
                                <label className="block text-sm font-medium text-slate-700 mb-1">Contraseña *</label>
                                <div className="relative">
                                  <input
                                    {...registerUser("password")}
                                    type={showUserPassword ? "text" : "password"}
                                    className="w-full px-3 py-2 border border-slate-200 rounded-lg pr-10 focus:outline-none focus:ring-2 focus:ring-primary-500"
                                  />
                                  <button
                                    type="button"
                                    onClick={() => setShowUserPassword(!showUserPassword)}
                                    className="absolute right-3 top-1/2 -translate-y-1/2 text-slate-400 hover:text-slate-600"
                                  >
                                    {showUserPassword ? <EyeOff size={20} /> : <Eye size={20} />}
                                  </button>
                                </div>
                                {userErrors.password && <p className="mt-1 text-sm text-red-600">{userErrors.password.message}</p>}
                              </div>
                              <div>
                                <label className="block text-sm font-medium text-slate-700 mb-1">Confirmar Contraseña *</label>
                                <div className="relative">
                                  <input
                                    {...registerUser("confirm_password")}
                                    type={showUserConfirmPassword ? "text" : "password"}
                                    className="w-full px-3 py-2 border border-slate-200 rounded-lg pr-10 focus:outline-none focus:ring-2 focus:ring-primary-500"
                                  />
                                  <button
                                    type="button"
                                    onClick={() => setShowUserConfirmPassword(!showUserConfirmPassword)}
                                    className="absolute right-3 top-1/2 -translate-y-1/2 text-slate-400 hover:text-slate-600"
                                  >
                                    {showUserConfirmPassword ? <EyeOff size={20} /> : <Eye size={20} />}
                                  </button>
                                </div>
                                {userErrors.confirm_password && <p className="mt-1 text-sm text-red-600">{userErrors.confirm_password.message}</p>}
                              </div>
                            </>
                          )}

                          <div className="flex items-center gap-2">
                            <Controller
                              name="is_active"
                              control={userControl}
                              render={({ field }) => (
                                <label className="flex items-center gap-2 cursor-pointer">
                                  <input
                                    type="checkbox"
                                    checked={field.value}
                                    onChange={(e) => field.onChange(e.target.checked)}
                                    className="w-4 h-4 text-primary-600 rounded border-slate-300 focus:ring-primary-500"
                                  />
                                  <span className="text-sm text-slate-700">Activo</span>
                                </label>
                              )}
                            />
                          </div>

                          <div className="flex justify-end gap-3 pt-4 border-t border-slate-100">
                            <button type="button" onClick={closeUserModal} className="btn-secondary">
                              Cancelar
                            </button>
                            <button type="submit" disabled={userSubmitting} className="btn-primary flex items-center gap-2">
                              {userSubmitting ? <Loader2 size={18} className="animate-spin" /> : <Save size={18} />}
                              {userSubmitting ? "Guardando..." : "Guardar"}
                            </button>
                          </div>
                        </form>
                      </div>
                    </div>
                  )}
                </>
              )}
            </div>
          )}

          {/* License Tab (Admin only) */}
          {activeTab === "license" && (
            <div className="space-y-6">
              <div>
                <h3 className="text-lg font-semibold text-slate-900 mb-4 flex items-center gap-2">
                  <Key size={20} className="text-primary-600" />
                  Licencia del Sistema
                </h3>
              </div>

              {licenseLoading ? (
                <div className="flex items-center justify-center py-12">
                  <Loader2 size={24} className="animate-spin text-primary-600" />
                  <span className="ml-3 text-slate-500">Cargando estado de licencia...</span>
                </div>
              ) : licenseStatus ? (
                <div className="space-y-6">
                  {/* License Status Card */}
                  <div className={`bg-white rounded-2xl border border-slate-200/80 shadow-sm p-6 ${licenseStatus.valid ? "border-green-200" : "border-red-200"}`}>
                    <div className="flex flex-col md:flex-row md:items-center md:justify-between gap-4">
                      <div>
                        <div className="flex items-center gap-3">
                          <div className={`px-3 py-1 rounded-full text-sm font-medium ${getLicenseStatusColor(licenseStatus.status)}`}>
                            {licenseStatus.valid ? (
                              <>
                                <CheckCircle size={14} className="inline-block mr-1" />
                                Licencia Válida
                              </>
                            ) : (
                              <>
                                <AlertCircle size={14} className="inline-block mr-1" />
                                {licenseStatus.message}
                              </>
                            )}
                          </div>
                          {licenseStatus.hospital_name && (
                            <span className="text-lg font-semibold text-slate-900">{licenseStatus.hospital_name}</span>
                          )}
                        </div>
                        <p className="text-slate-500 mt-1">
                          Código: {licenseStatus.hospital_code || "—"}
                        </p>
                      </div>
                      <div className="flex flex-col items-end gap-2 text-right">
                        <div className="text-sm text-slate-500">
                          Expira: <span className="font-medium text-slate-900">{formatLicenseDate(licenseStatus.expires_at)}</span>
                        </div>
                        <div className="text-sm text-slate-500">
                          Días restantes: <span className={`font-medium {licenseStatus.days_remaining < 30 ? "text-red-600" : "text-slate-900"}`}>{licenseStatus.days_remaining}</span>
                        </div>
                        {licenseStatus.max_users && (
                          <div className="text-sm text-slate-500">
                            Max usuarios: <span className="font-medium text-slate-900">{licenseStatus.max_users}</span>
                          </div>
                        )}
                      </div>
                    </div>
                  </div>

                  {/* License Details */}
                  <div className="bg-white rounded-2xl border border-slate-200/80 shadow-sm p-6">
                    <h4 className="text-lg font-semibold text-slate-900 mb-4">Detalles de la Licencia</h4>
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                      <div>
                        <label className="block text-sm font-medium text-slate-500">Hospital</label>
                        <p className="font-mono text-slate-900">{licenseStatus.hospital_name || "—"}</p>
                      </div>
                      <div>
                        <label className="block text-sm font-medium text-slate-500">Código Hospital</label>
                        <p className="font-mono text-slate-900">{licenseStatus.hospital_code || "—"}</p>
                      </div>
                      <div>
                        <label className="block text-sm font-medium text-slate-500">Emitida</label>
                        <p className="font-mono text-slate-900">{formatLicenseDate(licenseStatus.issued_at)}</p>
                      </div>
                      <div>
                        <label className="block text-sm font-medium text-slate-500">Expira</label>
                        <p className="font-mono text-slate-900">{formatLicenseDate(licenseStatus.expires_at)}</p>
                      </div>
                      <div>
                        <label className="block text-sm font-medium text-slate-500">Máx. Usuarios</label>
                        <p className="font-mono text-slate-900">{licenseStatus.max_users || "—"}</p>
                      </div>
                      <div>
                        <label className="block text-sm font-medium text-slate-500">Máx. Estudios/mes</label>
                        <p className="font-mono text-slate-900">{licenseStatus.max_studies_per_month || "—"}</p>
                      </div>
                      <div>
                        <label className="block text-sm font-medium text-slate-500">Módulos habilitados</label>
                        <p className="font-mono text-slate-900">{licenseStatus.modules_enabled?.join(", ") || "—"}</p>
                      </div>
                      <div>
                        <label className="block text-sm font-medium text-slate-500">Hardware ID</label>
                        <p className="font-mono text-slate-900 text-xs">{licenseStatus.hardware_id || "No vinculado"}</p>
                      </div>
                    </div>
                  </div>

                  {/* Actions */}
                  <div className="bg-white rounded-2xl border border-slate-200/80 shadow-sm p-6">
                    <h4 className="text-lg font-semibold text-slate-900 mb-4">Acciones</h4>
                    <div className="flex flex-wrap gap-3 mb-4">
                      <button
                        onClick={() => navigator.clipboard.writeText(licenseStatus.license_key || "")}
                        className="btn-secondary flex items-center gap-2"
                      >
                        <Copy size={18} />
                        Copiar Clave
                      </button>
                      <button
                        onClick={loadLicenseStatus}
                        className="btn-secondary flex items-center gap-2"
                      >
                        <RotateCcw size={18} />
                        Actualizar Estado
                      </button>
                      <button
                        onClick={() => setShowRenewModal(true)}
                        className="btn-primary flex items-center gap-2"
                      >
                        <Key size={18} />
                        Renovar Licencia
                      </button>
                      <button
                        onClick={() => setShowImportModal(true)}
                        className="btn-secondary flex items-center gap-2"
                      >
                        <FileText size={18} />
                        Importar Licencia
                      </button>
                    </div>
                    <p className="text-sm text-slate-500">
                      Para renovar la licencia, contacte al proveedor y proporcione la clave de licencia actual.
                      O use el botón "Renovar Licencia" si ya tiene la autorización del proveedor.
                      <br />
                      Para importar una licencia generada externamente, use "Importar Licencia" y pegue el JSON.
                    </p>
                  </div>
                </div>
              ) : (
                <div className="text-center py-12">
                  <Key size={48} className="mx-auto text-slate-300 mb-3" />
                  <p className="text-slate-500">No se pudo cargar el estado de la licencia.</p>
                  <button onClick={loadLicenseStatus} className="btn-primary mt-4 flex items-center gap-2 mx-auto">
                    <RotateCcw size={18} />
                    Reintentar
                  </button>
                </div>
              )}

              {/* Renew License Modal */}
              {showRenewModal && (
                <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/50">
                  <div className="bg-white rounded-2xl shadow-xl max-w-md w-full">
                    <div className="p-6 border-b border-slate-100 flex items-center justify-between">
                      <h2 className="text-xl font-bold text-slate-900">Renovar Licencia</h2>
                      <button onClick={() => setShowRenewModal(false)} className="p-2 text-slate-400 hover:text-slate-600">
                        <X size={24} />
                      </button>
                    </div>
                    <div className="p-6 space-y-4">
                      <div>
                        <label className="block text-sm font-medium text-slate-700 mb-1">Días adicionales</label>
                        <select
                          value={renewDays}
                          onChange={(e) => setRenewDays(parseInt(e.target.value))}
                          className="w-full px-3 py-2 border border-slate-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
                        >
                          <option value={30}>30 días (1 mes)</option>
                          <option value={90}>90 días (3 meses)</option>
                          <option value={180}>180 días (6 meses)</option>
                          <option value={365}>365 días (1 año)</option>
                          <option value={730}>730 días (2 años)</option>
                        </select>
                      </div>
                      <p className="text-sm text-slate-500">
                        La licencia actual expira el <strong>{formatLicenseDate(licenseStatus?.expires_at)}</strong>.
                        Se extenderá {renewDays} días desde la fecha de expiración actual.
                      </p>
                      <div className="flex justify-end gap-3 pt-4 border-t border-slate-100">
                        <button
                          onClick={() => setShowRenewModal(false)}
                          className="px-4 py-2 border border-slate-200 rounded-lg text-slate-700 hover:bg-slate-50"
                        >
                          Cancelar
                        </button>
                        <button
                          onClick={handleRenewLicense}
                          disabled={renewLoading}
                          className="btn-primary flex items-center gap-2"
                        >
                          {renewLoading ? <Loader2 size={18} className="animate-spin" /> : <Key size={18} />}
                          {renewLoading ? "Renovando..." : `Renovar por ${renewDays} días`}
                        </button>
                      </div>
                    </div>
                  </div>
                </div>
              )}
            </div>
          )}

          {/* Import License Modal */}
          {showImportModal && (
            <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/50">
              <div className="bg-white rounded-2xl shadow-xl max-w-2xl w-full max-h-[80vh] flex flex-col">
                <div className="p-6 border-b border-slate-100 flex items-center justify-between">
                  <h2 className="text-xl font-bold text-slate-900">Importar Licencia</h2>
                  <button onClick={() => { setShowImportModal(false); setImportJson(""); }} className="p-2 text-slate-400 hover:text-slate-600">
                    <X size={24} />
                  </button>
                </div>
                <div className="p-6 overflow-y-auto flex-1">
                  <p className="text-sm text-slate-600 mb-4">
                    Pegue el JSON de la licencia generada por el proveedor (salida de <code className="bg-slate-100 px-1 rounded">generate_license.py</code>).
                    El JSON debe contener: <code className="bg-slate-100 px-1 rounded">license_key</code>, <code className="bg-slate-100 px-1 rounded">signature</code>, <code className="bg-slate-100 px-1 rounded">hospital_name</code>, <code className="bg-slate-100 px-1 rounded">hospital_code</code>, <code className="bg-slate-100 px-1 rounded">expires_at</code>, <code className="bg-slate-100 px-1 rounded">max_users</code>, <code className="bg-slate-100 px-1 rounded">max_studies_per_month</code>, <code className="bg-slate-100 px-1 rounded">modules_enabled</code>, y opcionalmente <code className="bg-slate-100 px-1 rounded">contact_email</code>, <code className="bg-slate-100 px-1 rounded">contact_phone</code>, <code className="bg-slate-100 px-1 rounded">hardware_id</code>.
                  </p>
                  <div className="mb-4">
                    <label className="block text-sm font-medium text-slate-700 mb-2">JSON de la licencia</label>
                    <textarea
                      value={importJson}
                      onChange={(e) => setImportJson(e.target.value)}
                      className="w-full h-64 px-4 py-3 border border-slate-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500 font-mono text-sm"
                      placeholder='{
  "license_key": "eyJ...",
  "signature": "XXqc...",
  "hospital_name": "Hospital X",
  "hospital_code": "HOSPX",
  "expires_at": "2027-12-16T00:00:00",
  "max_users": 50,
  "max_studies_per_month": 10000,
  "modules_enabled": ["core", "hl7", "dicom", "pwa"],
  "contact_email": "admin@hospital.cu",
  "contact_phone": "+53 7 1234567",
  "hardware_id": "optional"
}'
                    />
                  </div>
                  <div className="flex justify-end gap-3 pt-4 border-t border-slate-100">
                    <button
                      onClick={() => { setShowImportModal(false); setImportJson(""); }}
                      className="px-4 py-2 border border-slate-200 rounded-lg text-slate-700 hover:bg-slate-50"
                    >
                      Cancelar
                    </button>
                    <button
                      onClick={handleImportLicense}
                      disabled={importLoading}
                      className="btn-primary flex items-center gap-2"
                    >
                      {importLoading ? <Loader2 size={18} className="animate-spin" /> : <FileText size={18} />}
                      {importLoading ? "Importando..." : "Importar Licencia"}
                    </button>
                  </div>
                </div>
              </div>
            </div>
          )}

          {/* Backup/Restore Modal */}
          {showBackupModal && (
            <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/50">
              <div className="bg-white rounded-2xl shadow-xl max-w-md w-full">
                <div className="p-6 border-b border-slate-100 flex items-center justify-between">
                  <h2 className="text-xl font-bold text-slate-900">Importar Datos Locales</h2>
                  <button onClick={() => setShowBackupModal(false)} className="p-2 text-slate-400 hover:text-slate-600">
                    <X size={24} />
                  </button>
                </div>
                <div className="p-6 space-y-4">
                  <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
                    <p className="text-sm text-blue-800 flex items-center gap-2">
                      <Info size={16} />
                      Seleccione un archivo JSON de backup exportado previamente desde esta misma página.
                      El backup incluye: borradores locales, acciones pendientes de sincronizar, preferencias de tema y token de autenticación.
                    </p>
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-slate-700 mb-2">Archivo de Backup (.json)</label>
                    <input
                      type="file"
                      accept=".json"
                      onChange={(e) => {
                        const file = e.target.files?.[0];
                        if (file) handleImportBackup(file);
                      }}
                      disabled={backupLoading}
                      className="w-full px-4 py-3 border border-slate-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500 text-sm"
                    />
                  </div>
                  {storageInfo && (
                    <div className="p-3 bg-slate-50 rounded-lg text-sm text-slate-600">
                      <p><strong>Uso actual:</strong> {formatBytes(storageInfo.totalSize)}</p>
                      <p className="text-xs">IndexedDB: {formatBytes(storageInfo.indexedDBSize)} | localStorage: {formatBytes(storageInfo.localStorageSize)}</p>
                    </div>
                  )}
                  <div className="flex justify-end gap-3 pt-4 border-t border-slate-100">
                    <button
                      onClick={() => setShowBackupModal(false)}
                      className="px-4 py-2 border border-slate-200 rounded-lg text-slate-700 hover:bg-slate-50"
                    >
                      Cancelar
                    </button>
                  </div>
                </div>
              </div>
            </div>
          )}

          {/* Servers Tab (Admin only) */}
          {activeTab === "servers" && (
            <div className="space-y-6">
              <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
                <div>
                  <h3 className="text-lg font-semibold text-slate-900 mb-1 flex items-center gap-2">
                    <Server size={20} className="text-primary-600" />
                    Configuración de Servidores Externos
                  </h3>
                  <p className="text-slate-500 text-sm">IP, puertos y AE Titles para XAVIA, IMEDIG, HL7 y DICOM</p>
                </div>
                <div className="flex gap-2">
                  <button
                    onClick={handleInitDefaults}
                    disabled={initConfigsLoading}
                    className="btn-secondary flex items-center gap-2"
                  >
                    {initConfigsLoading ? <Loader2 size={18} className="animate-spin" /> : <RotateCcw size={18} />}
                    Inicializar Defectos
                  </button>
                  <button
                    onClick={loadSystemConfigs}
                    disabled={configLoading}
                    className="btn-secondary flex items-center gap-2"
                  >
                    {configLoading ? <Loader2 size={18} className="animate-spin" /> : <RotateCcw size={18} />}
                    Recargar
                  </button>
                </div>
              </div>

              {configLoading ? (
                <div className="flex items-center justify-center py-12">
                  <Loader2 size={24} className="animate-spin text-primary-600" />
                </div>
              ) : Object.keys(systemConfigs).length === 0 ? (
                <div className="text-center py-12">
                  <Server size={48} className="mx-auto text-slate-300 mb-3" />
                  <p className="text-slate-500">No hay configuraciones cargadas.</p>
                  <button onClick={loadSystemConfigs} className="btn-primary mt-4">
                    Cargar Configuraciones
                  </button>
                </div>
              ) : (
                <>
                  {/* Category Tabs */}
                  <div className="border-b border-slate-100 overflow-x-auto">
                    <nav className="flex gap-1 px-4" role="tablist">
                      {Object.keys(systemConfigs).map((category) => (
                        <button
                          key={category}
                          onClick={() => setActiveConfigCategory(category)}
                          className={`flex items-center gap-2 px-4 py-2 text-sm font-medium border-b-2 transition-colors ${
                            activeConfigCategory === category
                              ? "border-primary-600 text-primary-600"
                              : "border-transparent text-slate-500 hover:text-slate-700 hover:bg-slate-50"
                          }`}
                        >
                          {category === "xavia" && <Network size={16} />}
                          {category === "imedig" && <Cpu size={16} />}
                          {category === "hl7" && <Globe size={16} />}
                          {category === "dicom" && <HardDrive size={16} />}
                          {category === "general" && <Settings size={16} />}
                          {category.charAt(0).toUpperCase() + category.slice(1)}
                        </button>
                      ))}
                    </nav>
                  </div>

                  {/* Config Table */}
                  <div className="mt-4">
                    <div className="overflow-x-auto">
                      <table className="w-full">
                        <thead>
                          <tr className="border-b border-slate-100">
                            <th className="px-4 py-3 text-left text-xs font-semibold text-slate-500 uppercase tracking-wider">Parámetro</th>
                            <th className="px-4 py-3 text-left text-xs font-semibold text-slate-500 uppercase tracking-wider">Valor</th>
                            <th className="px-4 py-3 text-left text-xs font-semibold text-slate-500 uppercase tracking-wider">Tipo</th>
                            <th className="px-4 py-3 text-left text-xs font-semibold text-slate-500 uppercase tracking-wider">Descripción</th>
                            <th className="px-4 py-3 text-right text-xs font-semibold text-slate-500 uppercase tracking-wider">Acciones</th>
                          </tr>
                        </thead>
                        <tbody className="divide-y divide-slate-100">
                          {systemConfigs[activeConfigCategory] &&
                            Object.entries(systemConfigs[activeConfigCategory]).map(([key, config]) => (
                              <tr key={key} className="hover:bg-slate-50">
                                <td className="px-4 py-3">
                                  <code className="text-sm font-mono text-slate-900">{key}</code>
                                </td>
                                <td className="px-4 py-3">
                                  {editingConfig?.key === key && editingConfig?.category === activeConfigCategory ? (
                                    <input
                                      type="text"
                                      value={editValue}
                                      onChange={(e) => setEditValue(e.target.value)}
                                      className="w-full px-3 py-2 border border-primary-500 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500 font-mono text-sm"
                                    />
                                  ) : (
                                    renderConfigValue(config.value, config.type, config.is_sensitive)
                                  )}
                                </td>
                                <td className="px-4 py-3 text-sm text-slate-500 capitalize">{config.type}</td>
                                <td className="px-4 py-3 text-sm text-slate-500 max-w-xs truncate">{config.description || "—"}</td>
                                <td className="px-4 py-3 text-right">
                                  {editingConfig?.key === key && editingConfig?.category === activeConfigCategory ? (
                                    <div className="flex items-center justify-end gap-2">
                                      <button
                                        onClick={handleConfigSave}
                                        disabled={saving}
                                        className="btn-primary text-sm flex items-center gap-1"
                                      >
                                        {saving ? <Loader2 size={14} className="animate-spin" /> : <Save size={14} />}
                                        Guardar
                                      </button>
                                      <button
                                        onClick={() => setEditingConfig(null)}
                                        className="btn-secondary text-sm"
                                      >
                                        <X size={14} />
                                      </button>
                                    </div>
                                  ) : config.editable ? (
                                    <button
                                      onClick={() => handleConfigEdit(activeConfigCategory, key, config)}
                                      className="p-2 text-slate-400 hover:text-primary-600 hover:bg-primary-50 rounded-lg"
                                      aria-label="Editar"
                                    >
                                      <Edit size={16} />
                                    </button>
                                  ) : (
                                    <Lock size={16} className="mx-auto text-slate-300" aria-label="Solo lectura" />
                                  )}
                                </td>
                              </tr>
                            ))}
                        </tbody>
                      </table>
                    </div>
                  </div>
                </>
              )}
            </div>
          )}
        </div>
        </div>
      </div>
    </div>
  );
}
function InfoTile({
  label,
  value,
  icon,
  tone = "neutral",
}: {
  label: string;
  value: string;
  icon: React.ReactNode;
  tone?: "neutral" | "ok" | "warn" | "error";
}) {
  const toneClass =
    tone === "ok"
      ? "bg-emerald-50 text-emerald-600"
      : tone === "warn"
        ? "bg-amber-50 text-amber-600"
        : tone === "error"
          ? "bg-red-50 text-red-600"
          : "bg-primary-50 text-primary-600";
  return (
    <div className="rounded-xl border border-slate-200 bg-white p-4 flex items-start gap-3">
      <div className={`rounded-lg p-2 shrink-0 ${toneClass}`}>{icon}</div>
      <div className="min-w-0">
        <p className="text-xs font-medium uppercase tracking-wider text-slate-400">{label}</p>
        <p className="mt-0.5 text-sm font-semibold text-slate-900 break-words">{value}</p>
      </div>
    </div>
  );
}
