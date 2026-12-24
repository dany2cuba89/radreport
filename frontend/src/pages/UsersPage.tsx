import { useEffect, useState } from "react";
import { useAuth } from "../contexts/AuthContext";
import { userService } from "../services/api";
import { UserResponse, UserRole } from "../types";
import { useForm, Controller } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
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
} from "lucide-react";
import { toast } from "sonner";
import { PageHeader } from "../components/PageHeader";
import { Users } from "lucide-react";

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

export function UsersPage() {
  const { user } = useAuth();
  const [users, setUsers] = useState<UserResponse[]>([]);
  const [loading, setLoading] = useState(true);
  const [search, setSearch] = useState("");
  const [roleFilter, setRoleFilter] = useState<UserRole | "all">("all");
  const [showModal, setShowModal] = useState(false);
  const [editingUser, setEditingUser] = useState<UserResponse | null>(null);
  const [showPassword, setShowPassword] = useState(false);
  const [showConfirmPassword, setShowConfirmPassword] = useState(false);
  const [submitting, setSubmitting] = useState(false);

  const {
    register,
    control,
    handleSubmit,
    reset,
    watch,
    setValue,
    formState: { errors },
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
      setLoading(false);
    }
  };

  useEffect(() => {
    loadUsers();
  }, []);

  const filteredUsers = users.filter((u) => {
    const matchesSearch =
      u.full_name.toLowerCase().includes(search.toLowerCase()) ||
      u.username.toLowerCase().includes(search.toLowerCase()) ||
      (u.email?.toLowerCase().includes(search.toLowerCase()) ?? false);
    const matchesRole = roleFilter === "all" || u.role === roleFilter;
    return matchesSearch && matchesRole;
  });

  const openCreateModal = () => {
    setEditingUser(null);
    reset({
      username: "",
      email: "",
      full_name: "",
      role: "residente",
      is_active: true,
      password: "",
      confirm_password: "",
    });
    setShowModal(true);
  };

  const openEditModal = (u: UserResponse) => {
    setEditingUser(u);
    reset({
      username: u.username,
      email: u.email || "",
      full_name: u.full_name,
      role: u.role,
      is_active: u.is_active,
      password: "",
      confirm_password: "",
    });
    setShowModal(true);
  };

  const closeModal = () => {
    setShowModal(false);
    setEditingUser(null);
    reset();
  };

  const onSubmit = async (data: UserForm) => {
    setSubmitting(true);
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
      closeModal();
      loadUsers();
    } catch (error: any) {
      toast.error(error.response?.data?.detail || "Error guardando usuario");
    } finally {
      setSubmitting(false);
    }
  };

  const handleDelete = async (user: UserResponse) => {
    if (!confirm(`¿Eliminar al usuario ${user.full_name} (${user.username})?`)) return;
    try {
      await userService.deleteUser(user.id);
      toast.success("Usuario eliminado");
      loadUsers();
    } catch (error) {
      toast.error("Error eliminando usuario");
    }
  };

  const handleToggleActive = async (user: UserResponse) => {
    try {
      await userService.updateUser(user.id, { is_active: !user.is_active });
      toast.success(user.is_active ? "Usuario desactivado" : "Usuario activado");
      loadUsers();
    } catch (error) {
      toast.error("Error cambiando estado");
    }
  };

  const handleResetPassword = async (user: UserResponse) => {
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

  if (!canManageUsers) {
    return (
      <div className="max-w-4xl mx-auto">
        <div className="text-center py-16 bg-white rounded-2xl border border-slate-200/80 shadow-sm">
          <Shield className="w-16 h-16 mx-auto text-slate-300 mb-4" />
          <h2 className="text-xl font-semibold text-slate-900 mb-2">Acceso restringido</h2>
          <p className="text-slate-500">Solo los administradores pueden gestionar usuarios.</p>
        </div>
      </div>
    );
  }

  return (
    <div className="max-w-6xl mx-auto space-y-6">
      {/* Header */}
      <PageHeader
        icon={<Users size={22} />}
        title="Usuarios"
        subtitle="Gestión de cuentas, roles y permisos"
        actions={
          <button onClick={openCreateModal} className="btn-primary">
            <UserPlus size={18} />
            Nuevo usuario
          </button>
        }
      />

      {/* Search & Filters */}
      <div className="bg-white rounded-2xl border border-slate-200/80 shadow-sm p-4">
        <div className="flex flex-col sm:flex-row gap-4">
          <div className="relative flex-1 max-w-md">
            <Search className="absolute left-3 top-1/2 -translate-y-1/2 text-slate-400" size={18} />
            <input
              type="text"
              placeholder="Buscar por nombre, usuario o email..."
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              className="w-full pl-10 pr-4 py-2 border border-slate-200 rounded-xl focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
            />
          </div>
          <select
            value={roleFilter}
            onChange={(e) => setRoleFilter(e.target.value as UserRole | "all")}
            className="px-4 py-2 border border-slate-200 rounded-xl focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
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
        {loading ? (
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
                            onChange={() => handleToggleActive(user)}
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
                            onClick={() => openEditModal(user)}
                            className="p-2 text-slate-400 hover:text-primary-600 hover:bg-primary-50 rounded-lg"
                            title="Editar"
                          >
                            <Edit size={18} />
                          </button>
                          <button
                            onClick={() => handleResetPassword(user)}
                            className="p-2 text-slate-400 hover:text-blue-600 hover:bg-blue-50 rounded-lg"
                            title="Restablecer contraseña"
                          >
                            <Key size={18} />
                          </button>
                          <button
                            onClick={() => handleDelete(user)}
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
      {showModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/50">
          <div className="bg-white rounded-xl shadow-xl max-w-md w-full max-h-[90vh] overflow-y-auto">
            <div className="p-6 border-b border-slate-100 flex items-center justify-between">
              <h2 className="text-xl font-semibold text-slate-900">
                {editingUser ? "Editar Usuario" : "Nuevo Usuario"}
              </h2>
              <button onClick={closeModal} className="p-2 text-slate-400 hover:text-slate-600">
                <X size={24} />
              </button>
            </div>
            <form onSubmit={handleSubmit(onSubmit)} className="p-6 space-y-4">
              <div>
                <label className="block text-sm font-medium text-slate-700 mb-1">Usuario *</label>
                <input
                  {...register("username")}
                  disabled={!!editingUser}
                  className="w-full px-3 py-2 border border-slate-200 rounded-xl focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-primary-500 disabled:bg-slate-50"
                />
                {errors.username && <p className="mt-1 text-sm text-red-600">{errors.username.message}</p>}
              </div>

              <div>
                <label className="block text-sm font-medium text-slate-700 mb-1">Nombre Completo *</label>
                <input
                  {...register("full_name")}
                  className="w-full px-3 py-2 border border-slate-200 rounded-xl focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
                />
                {errors.full_name && <p className="mt-1 text-sm text-red-600">{errors.full_name.message}</p>}
              </div>

              <div>
                <label className="block text-sm font-medium text-slate-700 mb-1">Email</label>
                <input
                  {...register("email")}
                  type="email"
                  className="w-full px-3 py-2 border border-slate-200 rounded-xl focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
                />
                {errors.email && <p className="mt-1 text-sm text-red-600">{errors.email.message}</p>}
              </div>

              <div>
                <label className="block text-sm font-medium text-slate-700 mb-1">Rol *</label>
                <Controller
                  name="role"
                  control={control}
                  render={({ field }) => (
                    <select
                      {...field}
                      className="w-full px-3 py-2 border border-slate-200 rounded-xl focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-primary-500"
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
                      {watch("password") ? "Nueva Contraseña (dejar vacío para no cambiar)" : "Contraseña"}
                    </label>
                    <div className="relative">
                      <input
                        {...register("password")}
                        type={showPassword ? "text" : "password"}
                        className="w-full px-3 py-2 border border-slate-200 rounded-lg pr-10 focus:outline-none focus:ring-2 focus:ring-primary-500"
                      />
                      <button
                        type="button"
                        onClick={() => setShowPassword(!showPassword)}
                        className="absolute right-3 top-1/2 -translate-y-1/2 text-slate-400 hover:text-slate-600"
                      >
                        {showPassword ? <EyeOff size={20} /> : <Eye size={20} />}
                      </button>
                    </div>
                    {errors.password && <p className="mt-1 text-sm text-red-600">{errors.password.message}</p>}
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-slate-700 mb-1">Confirmar Contraseña</label>
                    <div className="relative">
                      <input
                        {...register("confirm_password")}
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
                    {errors.confirm_password && <p className="mt-1 text-sm text-red-600">{errors.confirm_password.message}</p>}
                  </div>
                </>
              ) : (
                <>
                  <div>
                    <label className="block text-sm font-medium text-slate-700 mb-1">Contraseña *</label>
                    <div className="relative">
                      <input
                        {...register("password")}
                        type={showPassword ? "text" : "password"}
                        className="w-full px-3 py-2 border border-slate-200 rounded-lg pr-10 focus:outline-none focus:ring-2 focus:ring-primary-500"
                      />
                      <button
                        type="button"
                        onClick={() => setShowPassword(!showPassword)}
                        className="absolute right-3 top-1/2 -translate-y-1/2 text-slate-400 hover:text-slate-600"
                      >
                        {showPassword ? <EyeOff size={20} /> : <Eye size={20} />}
                      </button>
                    </div>
                    {errors.password && <p className="mt-1 text-sm text-red-600">{errors.password.message}</p>}
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-slate-700 mb-1">Confirmar Contraseña *</label>
                    <div className="relative">
                      <input
                        {...register("confirm_password")}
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
                    {errors.confirm_password && <p className="mt-1 text-sm text-red-600">{errors.confirm_password.message}</p>}
                  </div>
                </>
              )}

              <div className="flex items-center gap-2">
                <Controller
                  name="is_active"
                  control={control}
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
                <button type="button" onClick={closeModal} className="btn-secondary">
                  Cancelar
                </button>
                <button type="submit" disabled={submitting} className="btn-primary flex items-center gap-2">
                  {submitting ? <Loader2 size={18} className="animate-spin" /> : <Save size={18} />}
                  {submitting ? "Guardando..." : "Guardar"}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}