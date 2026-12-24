# Changelog — RadReport

Todas las versiones notables documentadas aquí. Formato basado en [Keep a Changelog](https://keepachangelog.com/es-ES/1.0.0/).

---

## [0.1.0] - 2026-12-17

### ✨ Added - Nuevas características

#### Core & UI
- **Dashboard real** (`/inicio`) con stats en vivo: total estudios, por firmar, en revisión, archivados, actividad reciente
- **Modo oscuro real** con ThemeContext + localStorage + system preference (Claro/Oscuro/Sistema)
- **PWA instalable** con Service Worker, manifest, icons, offline-first (IndexedDB + Background Sync)

#### Estudios (Worklist)
- **Botones en editor**: Imprimir, Descargar PDF, Duplicar, Asignarme, Solicitar revisión, Aprobar, Devolver
- **Filtros avanzados**: Texto libre, Estado, Modalidad, Fechas, Asignado a mí (toggle), Paginación 20/50/100
- **Badges visuales** por estado: Borrador (gris), Firmado (verde), Archivado (azul)
- **Acciones en lote** (checkboxes): Asignar a radiólogo, Cambiar estado, Exportar CSV, Eliminar (solo borradores)
- **Mis estudios asignados**: Filtro `assignee_id=me` + endpoint `POST /studies/{id}/assign`

#### Pacientes
- **Búsqueda en PACS** (XAVIA/IMEDIG) vía DICOM C-FIND desde UI
- **Importar paciente** desde resultados PACS con un click
- **MPI cubano**: CI (11 dígitos), MRN hospitalario, validación únicos

#### Plantillas
- Editor con tabs de secciones, variables `{{patient_name}}`, `{{study_date}}`, etc.
- Arrastre para reordenar secciones
- Versionado y activación/desactivación

#### Notificaciones Tiempo Real (SSE)
- **Campanita** en barra superior con badge contador
- Dropdown con últimas 20 notificaciones + acciones (leer, eliminar, marcar todas)
- **Notificaciones nativas** de escritorio (permiso opcional)
- **Tipos**: Asignación, Revisión, Aprobación, Devolución, Licencia expirando
- Navegación contextual: click → va al estudio relacionado

#### Auditoría Completa
- **Página admin** (`/audit-logs`) con filtros: entidad, acción, usuario, fechas
- **Tabla paginada** con exportación CSV
- **Diff visual** lado a lado (rojo/verde) con JSON formateado
- **Tipos de cambio**: ➕ Agregado, 🗑️ Eliminado, 🔄 Modificado
- **Stats**: Total, Hoy, Por acción, Por entidad

#### Licenciamiento Comercial
- **RSA-PSS-SHA256** para firma/verificación de licencias
- **Módulos**: `core`, `hl7`, `dicom`, `pwa`, `minseap`
- **Límites**: usuarios máx, estudios/mes, hardware binding opcional
- **CLI generador** (`scripts/generate_license.py`) para proveedor
- **Importación** vía API `POST /licenses` o UI (futuro)
- **Notificación automática** 7 días antes de expirar (cron)

#### Export/Import Offline
- **Backup local** (IndexedDB + localStorage) → JSON con timestamp
- **Restore** valida estructura + recarga página
- **Limpiar caché** (mantiene tema)
- **Info almacenamiento** en tiempo real (IndexedDB + localStorage)

#### Versionado Single Source
- Archivo **`VERSION`** en raíz como única fuente de verdad
- Inyección automática en build:
  - Frontend: `import.meta.env.VITE_APP_VERSION`
  - Backend: `settings.app_version` (lee `VERSION` en config.py)
  - License generator: `metadata.generator_version`
  - Instalador: copia `VERSION` a `/opt/radreport/app/`

#### Documentación
- **README.md** actualizado (visión general, instalación, links)
- **MANUAL_USUARIO.md** (radiólogos, residentes, técnicos)
- **MANUAL_ADMIN.md** (instalación, PACS/HL7, backups, troubleshooting)
- **API_REFERENCE.md** (endpoints, schemas, auth, códigos error)
- **CHANGELOG.md** (este archivo)

### 🔧 Changed - Cambios

- **Login**: Quitado usuario/contraseña hardcodeados de la pantalla
- **Frontend build**: JS obfuscado (javascript-obfuscator) + minified (terser)
- **Backend config**: `app_version` leído dinámicamente desde `VERSION`
- **SettingsPage**: Versión y build dinámicos (`VITE_APP_VERSION` + `import.meta.env.PROD`)
- **Install.sh**: Copia `VERSION` via rsync, lo usa en diagnóstico/backup

### 🐛 Fixed - Correcciones

- **Offline sync**: Cola IndexedDB persistente, sync automático al recuperar conexión
- **Theme persistence**: localStorage + apply inmediato sin parpadeo
- **Date filters**: Comparación correcta UTC vs local (substr ISO)
- **Bulk actions**: Confirmación para delete, validación de permisos
- **SSE reconnection**: EventSource nativo maneja reconexión automática

### 🔒 Security

- **Rate limiting**: Login 5/min/IP, API 100/min/user (Redis-backed)
- **Headers HTTP**: CSP, X-Frame-Options, HSTS, etc. (nginx)
- **JWT**: Access 30min + Refresh 7d, rotation en refresh
- **SECRET_KEY**: Rotación documentada, invalida tokens
- **Licencias**: Clave privada SOLO en proveedor, pública en hospital
- **Audit log**: Hash chain para integridad, inmutable

---

## [0.0.1] - 2026-12-01 (Pre-release interno)

### Added
- Estructura base: FastAPI + React + PostgreSQL + Redis
- Auth JWT + RBAC (admin/radiologo/residente/tecnico)
- CRUD Estudios, Pacientes, Plantillas, Usuarios
- DICOM MWL SCP (puerto 104) + C-FIND SCU (XAVIA/IMEDIG)
- HL7 MLLP Listener (puerto 2575) + ORU^R01/MDM^T02
- PDF generation (reportlab)
- Docker Compose orquestación
- Tests pytest (257 passing)

---

## Roadmap Próximas Versiones

### [0.2.0] - Q1 2027
- [ ] HL7 ORU^R01/MDM^T02 salida completa (entrega a HIS)
- [ ] DICOM SR (Structured Report) export
- [ ] Plantillas BI-RADS/Lung-RADS/LI-RADS pre-cargadas
- [ ] Dictado por voz (Vosk offline STT)
- [ ] Worklist unificada (MWL + manual + HL7 ORM)

### [0.3.0] - Q2 2027
- [ ] Módulo MINSEAP (estadísticas Cuba) - XML/CSV/PDF
- [ ] Integración EmpreX ERP (facturación, inventario)
- [ ] Multi-hospital (tenant) con licencia compartida
- [ ] App móvil nativa (Capacitor) para técnicos

### [1.0.0] - Q3 2027
- [ ] Certificación MINSAP
- [ ] Alta disponibilidad (HA) PostgreSQL + Redis
- [ ] Monitoreo Prometheus/Grafana integrado
- [ ] Documentación completa en español/cubano

---

## Convenciones de Versionado

**SemVer**: `MAJOR.MINOR.PATCH`

| Tipo | Cuándo | Ejemplo |
|------|--------|---------|
| **MAJOR** | Cambios breaking API/DB | 1.0.0 → 2.0.0 |
| **MINOR** | Features nuevas compatibles | 0.1.0 → 0.2.0 |
| **PATCH** | Bugfixes, docs, chore | 0.1.0 → 0.1.1 |

**Actualizar versión**:
```bash
echo "0.1.1" > VERSION
# Build automático inyecta en todo
```

---

## Notas de Migración

### 0.0.1 → 0.1.0
- **Nueva tabla**: `notifications` (SSE)
- **Nueva tabla**: `audit_logs` (existente, extendida)
- **Campo nuevo**: `Study.assignee_id` (FK a users)
- **Config nueva**: `license_*` en system_config
- **Ejecutar**: `alembic upgrade head` tras deploy

---

**Última actualización**: 2026-12-17  
**Versión actual**: 0.1.0  
**Mantenido por**: Daniel (Admin Red Hospital / Dev EmpreX / CM Greys SURL)