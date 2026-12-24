# Manual de Usuario — RadReport

Guía práctica para radiólogos, residentes y técnicos de radiología.

---

## 1. Primeros pasos

### 1.1 Acceso al sistema
- Abre el navegador y ve a la URL del hospital (ej: `https://radreport.hospital.cu`)
- Ingresa tu **usuario** y **contraseña** proporcionados por el administrador
- Si es tu primera vez, el admin te dará credenciales temporales; cámbialas en **Configuración → Perfil**

### 1.2 Roles y permisos
| Rol | Qué puede hacer |
|-----|-----------------|
| **Radiólogo** | Crear/editar/firmar sus estudios, ver asignados, plantillas |
| **Residente** | Crear/editar borradores, solicitar revisión, ver asignados |
| **Técnico** | Ver worklist, crear pacientes, buscar en PACS |
| **Admin** | Todo + usuarios, plantillas globales, licencias, auditoría |

---

## 2. Pantalla principal (Dashboard)

Al entrar ves **Inicio** con tarjetas de resumen:
- **Total estudios** (mes actual)
- **Por firmar** (tuyos pendientes)
- **En revisión** (solicitaste revisión)
- **Archivados** (finalizados)
- **Actividad reciente** (últimos 5 movimientos)

Click en cualquier tarjeta → filtra la lista de **Estudios**.

---

## 3. Estudios (Worklist)

### 3.1 Lista de estudios
**Ruta**: Menú lateral → **Estudios** (`/studies`)

Filtros disponibles:
- **Texto libre**: Busca por nombre paciente, ID, descripción
- **Estado**: Borrador / Firmado / Archivado / Todos
- **Modalidad**: CT / MR / US / RX / OTRO
- **Fechas**: Desde / Hasta (creación o actualización)
- **Asignado a mí**: Toggle 🎯 (solo tus estudios)
- **Paginación**: 20 / 50 / 100 por página

Columnas: Paciente, Estudio, Modalidad, Estado, Radiólogo, Fechas, Acciones.

### 3.2 Acciones en fila
| Icono | Acción |
|-------|--------|
| ✏️ Editar | Abre editor (solo borrador) |
| 👁️ Ver | Solo lectura (firmado/archivado) |
| 📋 Duplicar | Copia a nuevo borrador |
| 🖨️ Imprimir | PDF del informe |
| ⬇️ PDF | Descarga PDF |
| 👤 Asignarme | Te auto-asigna (si libre) |
| 🔄 Solicitar revisión | Pide a senior que revise |
| ✅ Aprobar | Senior aprueba (cambia a Firmado) |
| ↩️ Devolver | Senior devuelve con comentarios |

### 3.3 Acciones en lote (checkboxes)
Selecciona múltiples → barra inferior:
- **Asignar a…** (elige radiólogo)
- **Cambiar estado** (Borrador/Firmado/Archivado)
- **Exportar CSV** (columnas visibles)
- **Eliminar** (solo borradores tuyos, con confirmación)

---

## 4. Editor de informes

### 4.1 Abrir editor
- **Nuevo**: Botón `+ Nuevo estudio` en lista → elige paciente + plantilla
- **Editar**: Click ✏️ en fila de borrador

### 4.2 Estructura del editor
```
┌─────────────────────────────────────────────┐
│ Paciente: Juan Pérez (CI: 12345678)  [X]    │
│ Plantilla: TAC Torax (v3)        [Cambiar]  │
├─────────────────────────────────────────────┤
│ [Técnica] [Hallazgos] [Conclusión] [+ Add]  │  ← Tabs de secciones
├─────────────────────────────────────────────┤
│ Técnica:                                    │
│ Se realizó TAC de tórax... [variable]       │
│                                             │
│ [Guardar borrador] [Firmar] [Previsualizar] │
└─────────────────────────────────────────────┘
```

### 4.3 Secciones y variables
- **Tabs**: Cada plantilla define sus secciones (Técnica, Hallazgos, Conclusión, etc.)
- **Variables**: Texto entre `{{ }}` se auto-rellena (ej: `{{patient_name}}`, `{{study_date}}`)
- **Arrastra** tabs para reordenar (si plantilla lo permite)
- **Añade secciones libres** con `+ Add` (solo tu borrador)

### 4.4 Guardado y firma
| Botón | Qué hace |
|-------|----------|
| **Guardar borrador** | Salva en BD + IndexedDB (offline), sigue editando |
| **Firmar** | Cambia estado a **Firmado**, bloquea edición, registra timestamp + hash |
| **Previsualizar** | Modal con render final (PDF-like) |

> ⚠️ **Offline**: Si pierdes conexión, ves badge 🟡 "Offline". Los cambios se guardan localmente y se sincronizan automáticamente al volver.

### 4.5 Firmas digitales
Al firmar:
1. Se genera hash SHA-256 del contenido
2. Se registra: usuario, timestamp, IP, user-agent
3. El PDF incluye bloque de firma con datos del radiólogo
4. **No se puede deshacer** (solo admin puede revertir via auditoría)

---

## 5. Pacientes

### 5.1 Lista de pacientes
**Ruta**: Menú lateral → **Pacientes** (`/patients`)

Filtros: Nombre, CI, Fecha nacimiento, Sexo. Paginación 20/50/100.

### 5.2 Buscar en PACS (XAVIA / IMEDIG)
1. Click **🔍 Buscar en PACS**
2. Ingresa: Nombre / CI / Accession Number / Fecha estudio
3. Selecciona origen: **XAVIA** o **IMEDIG**
4. Click **Buscar** → lista resultados (C-FIND DICOM)
5. Click **Importar** → crea/actualiza paciente en RadReport

> ℹ️ Requiere conectividad de red al PACS. Si falla, verifica con admin.

### 5.3 Crear paciente manual
Botón `+ Nuevo paciente` → formulario:
- Nombre completo, CI, Fecha nacimiento, Sexo
- Teléfono, Email, Dirección (opcional)
- **Guardar** → disponible para nuevos estudios

---

## 6. Plantillas

### 6.1 Ver plantillas
**Ruta**: Menú lateral → **Plantillas** (`/templates`)

Lista con: Nombre, Versión, Descripción, Creado por, Última modificación.

### 6.2 Usar plantilla
En **Nuevo estudio** → dropdown "Plantilla" → elige una.

### 6.3 Nota para radiólogos
**No puedes crear/editar plantillas globales** (solo admin).
Puedes personalizar secciones en **tu borrador** (se guardan solo en ese estudio).

---

## 7. Notificaciones

### 7.1 Campanita (🔔) en barra superior
- Badge rojo = no leídas
- Click → dropdown con últimas 20
- Íconos por tipo: 📋 Asignación, 🔄 Revisión, ✅ Aprobación, ↩️ Devolución
- Click en notificación → navega al estudio

### 7.2 Acciones en notificación
- **Marcar leída** (icono ✓)
- **Eliminar** (icono 🗑️)
- **Marcar todas leídas** (botón superior)

### 7.3 Notificaciones de escritorio (opcional)
Al cargar, el navegador pide permiso. Si aceptas:
- Recibes notificación nativa aunque la pestaña esté en segundo plano
- Click en notificación → abre RadReport en ese estudio

---

## 8. Configuración personal

**Ruta**: Menú lateral → **Configuración** (`/settings`) → pestaña **Perfil**

### 8.1 Cambiar contraseña
- Contraseña actual + nueva (2x) → **Actualizar**

### 8.2 Tema
- **Claro** / **Oscuro** / **Sistema** (usa preferencia del SO)
- Cambio inmediato, se guarda en localStorage

### 8.3 Datos offline (Pestaña Preferencias → Datos Offline)
- **Exportar**: Descarga `radreport-backup-YYYY-MM-DD.json` (borradores, prefs, token)
- **Importar**: Selecciona backup previo → restaura + recarga página
- **Limpiar caché**: Borra todo lo local (menos tema) → recarga

> 💡 Útil si cambias de navegador/PC o para respaldo manual.

---

## 9. Atajos de teclado

| Tecla | Acción |
|-------|--------|
| `Ctrl+N` | Nuevo estudio (en lista) |
| `Ctrl+S` | Guardar borrador (en editor) |
| `Ctrl+Enter` | Firmar (en editor, si válido) |
| `Escape` | Cerrar modal / Cancelar |
| `/` | Foco en búsqueda (listas) |

---

## 10. Preguntas frecuentes

### "No veo mis estudios asignados"
- Verifica toggle **🎯 Asignado a mí** en lista de Estudios
- Pide a admin que te asigne vía **Editar → Asignar radiólogo**

### "El botón Firmar está deshabilitado"
- Completa todos los campos obligatorios (marcados con *)
- Verifica que la plantilla tenga al menos una sección con contenido

### "Perdí conexión y no sincronizó"
- Badge 🟡 "Offline" + número pendientes en barra superior
- Cuando vuelva conexión, sync automático
- Si no: botón **🔄 Sincronizar** (cerebro naranja) en barra superior

### "Error al buscar en PACS"
- Verifica que estés en la red del hospital (no VPN externa)
- Pide a admin que revise: `172.16.1.10:104` (XAVIA) y `172.16.1.8:11112` (IMEDIG)

### "Quiero recuperar un estudio borrado"
- Solo admin puede via **Auditoría** (ver cambios + restaurar manual)
- Contacta a tu admin de sistema

---

## 11. Contacto y soporte

| Problema | A quién contactar |
|----------|-------------------|
| Acceso / Contraseña | Admin de sistemas del hospital |
| Error en editor / Datos | Admin de sistemas (revisa auditoría) |
| PACS no conecta | Admin de red / Daniel (Admin Red Hospital) |
| Licencia expirada | Admin de sistemas / Proveedor (Greys SURL) |
| Sugerencia / Bug | GitHub Issues / Daniel (Dev EmpreX) |

---

**Versión**: 0.1.0  
**Actualizado**: Diciembre 2026