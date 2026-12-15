import { useState } from "react";
import { useAuth } from "../contexts/AuthContext";
import { userService } from "../services/api";
import { UserResponse, UserRole } from "../types";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import {
  User,
  Settings,
  Shield,
  Key,
  Bell,
  Palette,
  Download,
  Upload,
  Database,
  Server,
  Wifi,
  CheckCircle,
  AlertCircle,
  Loader2,
  Save,
  Eye,
  EyeOff,
  Users,
} from "lucide-react";
import { toast } from "sonner";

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

const baseTabs = [
  { id: "profile", label: "Perfil", icon: User },
  { id: "security", label: "Seguridad", icon: Shield },
  { id: "preferences", label: "Preferencias", icon: Settings },
  { id: "system", label: "Sistema", icon: Server },
];

const adminTabs = [
  { id: "users", label: "Usuarios", icon: Users },
];

export function SettingsPage() {
  const { user, refreshUser } = useAuth();
  const [activeTab, setActiveTab] = useState("profile");
  const tabs = user?.role === "admin" ? [...baseTabs, ...adminTabs] : baseTabs;
  const [saving, setSaving] = useState(false);
  const [showCurrentPassword, setShowCurrentPassword] = useState(false);
  const [showNewPassword, setShowNewPassword] = useState(false);
  const [showConfirmPassword, setShowConfirmPassword] = useState(false);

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
      await userService.updateUser(user.id, data);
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
      await userService.updateUser(user.id, { password: data.new_password });
      toast.success("Contraseña cambiada");
      resetPassword();
    } catch (error: any) {
      toast.error(error.response?.data?.detail || "Error cambiando contraseña");
    } finally {
      setSaving(false);
    }
  };

  const systemInfo = {
    version: "0.1.0",
    build: "development",
    database: "PostgreSQL 16",
    cache: "Redis 7",
    hl7_port: 2575,
    dicom_port: 11112,
    stt_engine: "Vosk (offline)",
    offline_support: true,
    pwa_enabled: true,
  };

  return (
    <div className="max-w-4xl mx-auto space-y-6">
      {/* Header */}
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Configuración</h1>
        <p className="text-gray-500 mt-1">Preferencias de usuario y configuración del sistema</p>
      </div>

      {/* Tabs */}
      <div className="bg-white rounded-xl border border-gray-100 shadow-sm overflow-hidden">
        <div className="border-b border-gray-100 overflow-x-auto">
          <nav className="flex gap-1 px-4" role="tablist">
            {tabs.map((tab) => (
              <button
                key={tab.id}
                onClick={() => setActiveTab(tab.id)}
                role="tab"
                aria-selected={activeTab === tab.id}
                className={`flex items-center gap-2 px-4 py-3 text-sm font-medium border-b-2 transition-colors ${
                  activeTab === tab.id
                    ? "border-primary-600 text-primary-600"
                    : "border-transparent text-gray-500 hover:text-gray-700 hover:bg-gray-50"
                }`}
              >
                <tab.icon size={18} />
                {tab.label}
              </button>
            ))}
          </nav>
        </div>

        <div className="p-6">
          {/* Profile Tab */}
          {activeTab === "profile" && (
            <form onSubmit={handleSubmitProfile(onSubmitProfile)} className="space-y-6">
              <div className="flex items-center gap-6">
                <div className="w-20 h-20 rounded-full bg-primary-100 flex items-center justify-center text-2xl font-bold text-primary-700">
                  {user?.full_name?.charAt(0).toUpperCase()}
                </div>
                <div>
                  <h3 className="text-lg font-semibold text-gray-900">{user?.full_name}</h3>
                  <p className="text-gray-500 capitalize">{user?.role}</p>
                  <p className="text-sm text-gray-400 mt-1">Usuario: {user?.username}</p>
                </div>
              </div>

              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">Nombre Completo *</label>
                  <input
                    {...registerProfile("full_name")}
                    className="w-full px-3 py-2 border border-gray-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
                  />
                  {profileErrors.full_name && <p className="mt-1 text-sm text-red-600">{profileErrors.full_name.message}</p>}
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">Email</label>
                  <input
                    {...registerProfile("email")}
                    type="email"
                    className="w-full px-3 py-2 border border-gray-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
                  />
                  {profileErrors.email && <p className="mt-1 text-sm text-red-600">{profileErrors.email.message}</p>}
                </div>
              </div>

              <div className="pt-4 border-t border-gray-100">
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
                <h3 className="text-lg font-semibold text-gray-900 mb-4 flex items-center gap-2">
                  <Key size={20} className="text-primary-600" />
                  Cambiar Contraseña
                </h3>
                <form onSubmit={handleSubmitPassword(onSubmitPassword)} className="space-y-4 max-w-md">
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-1">Contraseña Actual *</label>
                    <div className="relative">
                      <input
                        {...registerPassword("current_password")}
                        type={showCurrentPassword ? "text" : "password"}
                        className="w-full px-3 py-2 border border-gray-200 rounded-lg pr-10 focus:outline-none focus:ring-2 focus:ring-primary-500"
                      />
                      <button
                        type="button"
                        onClick={() => setShowCurrentPassword(!showCurrentPassword)}
                        className="absolute right-3 top-1/2 -translate-y-1/2 text-gray-400 hover:text-gray-600"
                      >
                        {showCurrentPassword ? <EyeOff size={20} /> : <Eye size={20} />}
                      </button>
                    </div>
                    {passwordErrors.current_password && <p className="mt-1 text-sm text-red-600">{passwordErrors.current_password.message}</p>}
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-1">Nueva Contraseña *</label>
                    <div className="relative">
                      <input
                        {...registerPassword("new_password")}
                        type={showNewPassword ? "text" : "password"}
                        className="w-full px-3 py-2 border border-gray-200 rounded-lg pr-10 focus:outline-none focus:ring-2 focus:ring-primary-500"
                      />
                      <button
                        type="button"
                        onClick={() => setShowNewPassword(!showNewPassword)}
                        className="absolute right-3 top-1/2 -translate-y-1/2 text-gray-400 hover:text-gray-600"
                      >
                        {showNewPassword ? <EyeOff size={20} /> : <Eye size={20} />}
                      </button>
                    </div>
                    {passwordErrors.new_password && <p className="mt-1 text-sm text-red-600">{passwordErrors.new_password.message}</p>}
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-1">Confirmar Nueva Contraseña *</label>
                    <div className="relative">
                      <input
                        {...registerPassword("confirm_password")}
                        type={showConfirmPassword ? "text" : "password"}
                        className="w-full px-3 py-2 border border-gray-200 rounded-lg pr-10 focus:outline-none focus:ring-2 focus:ring-primary-500"
                      />
                      <button
                        type="button"
                        onClick={() => setShowConfirmPassword(!showConfirmPassword)}
                        className="absolute right-3 top-1/2 -translate-y-1/2 text-gray-400 hover:text-gray-600"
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

              <div className="pt-6 border-t border-gray-100">
                <h3 className="text-lg font-semibold text-gray-900 mb-4 flex items-center gap-2">
                  <Shield size={20} className="text-primary-600" />
                  Sesiones Activas
                </h3>
                <div className="bg-gray-50 rounded-lg p-4">
                  <p className="text-gray-600">Esta es la única sesión activa.</p>
                  <p className="text-sm text-gray-500 mt-1">La gestión de sesiones múltiples estará disponible próximamente.</p>
                </div>
              </div>

              <div className="pt-6 border-t border-gray-100">
                <h3 className="text-lg font-semibold text-gray-900 mb-4 flex items-center gap-2">
                  <Key size={20} className="text-primary-600" />
                  Firma Digital (Certificado X.509)
                </h3>
                <div className="bg-gray-50 rounded-lg p-4">
                  <p className="text-gray-600">Para firmar informes digitalmente, suba su certificado X.509 (.pfx o .p12).</p>
                  <div className="mt-4">
                    <label className="block text-sm font-medium text-gray-700 mb-1">Certificado Digital</label>
                    <input type="file" accept=".pfx,.p12" className="w-full px-3 py-2 border border-gray-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500" />
                    <p className="text-xs text-gray-500 mt-1">El certificado debe ser válido y emitido por una AC reconocida (ONAT).</p>
                  </div>
                  <div className="mt-4">
                    <label className="block text-sm font-medium text-gray-700 mb-1">Contraseña del Certificado</label>
                    <input type="password" className="w-full px-3 py-2 border border-gray-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500" placeholder="Contraseña del archivo .pfx" />
                  </div>
                </div>
              </div>
            </div>
          )}

          {/* Preferences Tab */}
          {activeTab === "preferences" && (
            <div className="space-y-8">
              <div>
                <h3 className="text-lg font-semibold text-gray-900 mb-4 flex items-center gap-2">
                  <Palette size={20} className="text-primary-600" />
                  Apariencia
                </h3>
                <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                  <label className="flex items-center gap-3 p-4 border-2 rounded-xl cursor-pointer hover:bg-gray-50">
                    <input type="radio" name="theme" value="light" className="text-primary-600 focus:ring-primary-500" defaultChecked />
                    <div className="flex items-center gap-3">
                      <div className="w-8 h-8 rounded-lg bg-white border border-gray-200 flex items-center justify-center">
                        <Palette size={20} className="text-gray-600" />
                      </div>
                      <span className="font-medium text-gray-900">Claro</span>
                    </div>
                  </label>
                  <label className="flex items-center gap-3 p-4 border-2 rounded-xl cursor-pointer hover:bg-gray-50">
                    <input type="radio" name="theme" value="dark" className="text-primary-600 focus:ring-primary-500" />
                    <div className="flex items-center gap-3">
                      <div className="w-8 h-8 rounded-lg bg-gray-800 flex items-center justify-center">
                        <Palette size={20} className="text-gray-300" />
                      </div>
                      <span className="font-medium text-gray-900">Oscuro</span>
                    </div>
                  </label>
                  <label className="flex items-center gap-3 p-4 border-2 rounded-xl cursor-pointer hover:bg-gray-50">
                    <input type="radio" name="theme" value="system" className="text-primary-600 focus:ring-primary-500" />
                    <div className="flex items-center gap-3">
                      <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-yellow-300 to-blue-500 flex items-center justify-center">
                        <Palette size={20} className="text-white" />
                      </div>
                      <span className="font-medium text-gray-900">Sistema</span>
                    </div>
                  </label>
                </div>
              </div>

              <div className="pt-6 border-t border-gray-100">
                <h3 className="text-lg font-semibold text-gray-900 mb-4 flex items-center gap-2">
                  <Bell size={20} className="text-primary-600" />
                  Notificaciones
                </h3>
                <div className="space-y-3">
                  <label className="flex items-center justify-between p-4 bg-gray-50 rounded-lg cursor-pointer">
                    <div>
                      <p className="font-medium text-gray-900">Notificaciones de estudios asignados</p>
                      <p className="text-sm text-gray-500">Recibir alerta cuando se le asigne un nuevo estudio</p>
                    </div>
                    <input type="checkbox" defaultChecked className="w-5 h-5 text-primary-600 rounded focus:ring-primary-500" />
                  </label>
                  <label className="flex items-center justify-between p-4 bg-gray-50 rounded-lg cursor-pointer">
                    <div>
                      <p className="font-medium text-gray-900">Notificaciones de firma pendiente</p>
                      <p className="text-sm text-gray-500">Recordatorio de informes dictados sin firmar</p>
                    </div>
                    <input type="checkbox" defaultChecked className="w-5 h-5 text-primary-600 rounded focus:ring-primary-500" />
                  </label>
                  <label className="flex items-center justify-between p-4 bg-gray-50 rounded-lg cursor-pointer">
                    <div>
                      <p className="font-medium text-gray-900">Notificaciones de sincronización</p>
                      <p className="text-sm text-gray-500">Alertas cuando hay datos pendientes de sincronizar</p>
                    </div>
                    <input type="checkbox" className="w-5 h-5 text-primary-600 rounded focus:ring-primary-500" />
                  </label>
                </div>
              </div>

              <div className="pt-6 border-t border-gray-100">
                <h3 className="text-lg font-semibold text-gray-900 mb-4 flex items-center gap-2">
                  <Database size={20} className="text-primary-600" />
                  Datos Offline
                </h3>
                <div className="bg-gray-50 rounded-lg p-4">
                  <p className="text-gray-600">RadReport guarda automáticamente sus borradores localmente para trabajar sin conexión.</p>
                  <div className="mt-4 flex gap-3">
                    <button className="btn-secondary flex items-center gap-2">
                      <Download size={18} />
                      Exportar Datos Locales
                    </button>
                    <button className="btn-secondary flex items-center gap-2">
                      <Upload size={18} />
                      Importar Datos
                    </button>
                    <button className="btn-secondary flex items-center gap-2 text-red-600 hover:bg-red-50">
                      <AlertCircle size={18} />
                      Limpiar Caché Local
                    </button>
                  </div>
                </div>
              </div>
            </div>
          )}

          {/* System Tab */}
          {activeTab === "system" && (
            <div className="space-y-6">
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
                {Object.entries(systemInfo).map(([key, value]) => (
                  <div key={key} className="bg-gray-50 rounded-xl p-4">
                    <p className="text-xs font-medium text-gray-500 uppercase tracking-wider mb-1">{key.replace(/_/g, " ")}</p>
                    <p className="font-mono text-lg text-gray-900">{value}</p>
                  </div>
                ))}
              </div>

              <div className="pt-6 border-t border-gray-100">
                <h3 className="text-lg font-semibold text-gray-900 mb-4 flex items-center gap-2">
                  <Wifi size={20} className="text-primary-600" />
                  Estado de Conectividad
                </h3>
                <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                  <div className="bg-green-50 border border-green-200 rounded-xl p-4">
                    <div className="flex items-center gap-3">
                      <CheckCircle size={24} className="text-green-600" />
                      <div>
                        <p className="font-medium text-green-800">Backend API</p>
                        <p className="text-sm text-green-600">Conectado</p>
                      </div>
                    </div>
                  </div>
                  <div className="bg-green-50 border border-green-200 rounded-xl p-4">
                    <div className="flex items-center gap-3">
                      <CheckCircle size={24} className="text-green-600" />
                      <div>
                        <p className="font-medium text-green-800">Base de Datos</p>
                        <p className="text-sm text-green-600">PostgreSQL OK</p>
                      </div>
                    </div>
                  </div>
                  <div className="bg-yellow-50 border border-yellow-200 rounded-xl p-4">
                    <div className="flex items-center gap-3">
                      <AlertCircle size={24} className="text-yellow-600" />
                      <div>
                        <p className="font-medium text-yellow-800">HL7 MLLP</p>
                        <p className="text-sm text-yellow-600">Puerto 2575 - Esperando conexión</p>
                      </div>
                    </div>
                  </div>
                </div>
              </div>

              <div className="pt-6 border-t border-gray-100">
                <h3 className="text-lg font-semibold text-gray-900 mb-4 flex items-center gap-2">
                  <Database size={20} className="text-primary-600" />
                  Acciones de Mantenimiento
                </h3>
                <div className="flex flex-wrap gap-3">
                  <button className="btn-secondary flex items-center gap-2">
                    <Database size={18} />
                    Ejecutar Migraciones
                  </button>
                  <button className="btn-secondary flex items-center gap-2">
                    <Server size={18} />
                    Reiniciar Servicios
                  </button>
                  <button className="btn-secondary flex items-center gap-2 text-red-600 hover:bg-red-50">
                    <AlertCircle size={18} />
                    Limpiar Logs
                  </button>
                </div>
              </div>
            </div>
          )}

          {/* Users Tab (Admin only) */}
          {activeTab === "users" && (
            <div className="space-y-6">
              <div>
                <h3 className="text-lg font-semibold text-gray-900 mb-4 flex items-center gap-2">
                  <Users size={20} className="text-primary-600" />
                  Gestión de Usuarios
                </h3>
                <p className="text-gray-500 mb-4">
                  Administrar cuentas de usuario, roles y permisos del sistema.
                </p>
                <div className="bg-blue-50 border border-blue-200 rounded-xl p-4">
                  <p className="text-blue-800">
                    Para una gestión completa de usuarios (crear, editar, eliminar), acceda a la
                    <a href="/users" className="font-medium underline hover:text-blue-600">
                      página de Usuarios
                    </a>
                    desde el menú lateral.
                  </p>
                </div>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}