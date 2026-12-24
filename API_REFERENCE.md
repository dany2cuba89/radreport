# Referencia de API — RadReport

**Base URL**: `https://radreport.hospital.cu/api/v1`  
**Content-Type**: `application/json`  
**Auth**: Bearer JWT (Access Token)

---

## Autenticación

### Login
```http
POST /auth/login
Content-Type: application/x-www-form-urlencoded

username=radilogo1&password=secret123
```

**Response 200**:
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIs...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIs...",
  "token_type": "bearer",
  "expires_in": 1800,
  "user": {
    "id": "uuid",
    "username": "radiologo1",
    "full_name": "Dr. Juan Pérez",
    "role": "radiologo",
    "is_active": true
  }
}
```

### Refresh Token
```http
POST /auth/refresh
Content-Type: application/x-www-form-urlencoded

refresh_token=eyJhbGciOiJIUzI1NiIs...
```

### Cambiar contraseña
```http
POST /auth/change-password
Authorization: Bearer <access_token>

{
  "current_password": "old123",
  "new_password": "new456",
  "confirm_password": "new456"
}
```

---

## Usuarios (Solo Admin)

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| GET | `/users` | Lista paginada (skip, limit, search, role, is_active) |
| POST | `/users` | Crear usuario |
| GET | `/users/{id}` | Detalle usuario |
| PATCH | `/users/{id}` | Actualizar (nombre, email, role, is_active, password opcional) |
| DELETE | `/users/{id}` | Eliminar (solo si sin estudios asignados) |
| POST | `/users/{id}/reset-password` | Admin resetea contraseña |

**Crear usuario**:
```json
POST /users
{
  "username": "nuevo_radio",
  "full_name": "Dra. Ana García",
  "email": "ana@hospital.cu",
  "role": "radiologo",
  "password": "SecurePass123",
  "is_active": true
}
```

---

## Pacientes

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| GET | `/patients` | Lista (skip, limit, search, ci, mrn) |
| POST | `/patients` | Crear paciente |
| GET | `/patients/{id}` | Detalle |
| PATCH | `/patients/{id}` | Actualizar |
| DELETE | `/patients/{id}` | Eliminar (solo si sin estudios) |
| POST | `/patients/search-pacs` | Buscar en PACS (XAVIA/IMEDIG) |

**Buscar en PACS**:
```json
POST /patients/search-pacs
{
  "query": "Pérez",
  "source": "xavia",  // o "imedig"
  "accession_number": null,
  "patient_id": null,
  "study_date_from": null,
  "study_date_to": null
}
```

**Response**: Array de pacientes DICOM con `patient_name`, `patient_id`, `accession_number`, `study_date`, `modality`, `study_description`.

**Importar de PACS**: Usa datos del resultado → `POST /patients` con `source: "pacs"`, `pacs_id`, `pacs_source`.

---

## Estudios

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| GET | `/studies` | Lista con filtros |
| POST | `/studies` | Crear estudio |
| GET | `/studies/{id}` | Detalle completo |
| PATCH | `/studies/{id}` | Actualizar (solo borrador) |
| DELETE | `/studies/{id}` | Eliminar (solo borrador propio) |
| POST | `/studies/{id}/assign` | Asignar radiólogo |
| POST | `/studies/{id}/request-review` | Solicitar revisión |
| POST | `/studies/{id}/approve` | Aprobar (solo senior) |
| POST | `/studies/{id}/return` | Devolver con observaciones |
| POST | `/studies/bulk` | Acciones en lote |
| GET | `/studies/export/csv` | Exportar filtrados a CSV |

### Filtros GET /studies
```
skip=0&limit=50&search=&status=borrador&modality=CT&
assignee_id=me&date_from=2026-01-01&date_to=2026-12-31&
sort_by=created_at&sort_order=desc
```

**Estados**: `borrador`, `firmado`, `archivado`

### Crear estudio
```json
POST /studies
{
  "patient_id": "uuid",
  "accession_number": "ACC-2026-001234",
  "modality": "CT",
  "description": "Tórax con contraste",
  "body_part": "CHEST",
  "template_id": "uuid",
  "study_date": "2026-12-17T10:00:00Z"
}
```

### Acciones en lote
```json
POST /studies/bulk
{
  "action": "assign",  // assign | status | delete | export_csv
  "study_ids": ["uuid1", "uuid2"],
  "assignee_id": "uuid",  // para assign
  "status": "firmado"     // para status
}
```

---

## Plantillas

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| GET | `/templates` | Lista (skip, limit, modality, region, is_active) |
| POST | `/templates` | Crear (Admin) |
| GET | `/templates/{id}` | Detalle con secciones |
| PATCH | `/templates/{id}` | Actualizar (Admin) |
| DELETE | `/templates/{id}` | Eliminar (Admin, solo si no usada) |
| POST | `/templates/{id}/duplicate` | Duplicar |

### Crear plantilla
```json
POST /templates
{
  "name": "TAC Tórax Estándar v2",
  "modality": "CT",
  "body_region": "CHEST",
  "description": "Plantilla BI-RADS para tórax",
  "sections": [
    {"id": "technique", "label": "Técnica", "required": true, "default_text": "Se realizó TAC...", "order": 1},
    {"id": "findings", "label": "Hallazgos", "required": true, "default_text": "", "order": 2},
    {"id": "conclusion", "label": "Conclusión", "required": true, "default_text": "", "order": 3}
  ],
  "is_active": true
}
```

---

## Editor / Informe (Contenido del estudio)

El contenido se guarda en `Study.report_data` (JSON).

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| GET | `/studies/{id}/report` | Obtener datos del informe |
| PATCH | `/studies/{id}/report` | Guardar borrador (auto-save) |
| POST | `/studies/{id}/compile` | Compilar secciones a texto plano |
| GET | `/studies/{id}/pdf` | Generar/descargar PDF |

**Estructura report_data**:
```json
{
  "sections": [
    {"id": "technique", "label": "Técnica", "content": "Se realizó TAC...", "order": 1},
    {"id": "findings", "label": "Hallazgos", "content": "Se observan...", "order": 2}
  ],
  "template_id": "uuid",
  "compiled_text": "Técnica: Se realizó...\n\nHallazgos: Se observan..."
}
```

---

## Notificaciones (SSE + REST)

### REST
| Método | Endpoint | Descripción |
|--------|----------|-------------|
| GET | `/notifications` | Lista (skip, limit, unread_only) |
| GET | `/notifications/unread-count` | Contador no leídas |
| PATCH | `/notifications/{id}/read` | Marcar leída |
| PATCH | `/notifications/read-all` | Marcar todas leídas |
| DELETE | `/notifications/{id}` | Eliminar |

### Server-Sent Events (Tiempo real)
```http
GET /notifications/stream
Authorization: Bearer <access_token>
Accept: text/event-stream
```

**Eventos**:
```text
event: notification
data: {"type":"notification","notification":{"id":"uuid","type":"study_assigned","title":"Nuevo estudio asignado","message":"TAC Tórax asignado a usted","related_entity_type":"Study","related_entity_id":"uuid","read":false,"created_at":"2026-12-17T10:00:00Z"}}

event: unread_count
data: {"type":"unread_count","count":5}

: heartbeat (cada 30s)
```

**Tipos de notificación**:
- `study_assigned` - Estudio asignado a ti
- `review_requested` - Te pidieron revisar
- `study_approved` - Tu estudio fue aprobado
- `study_returned` - Tu estudio fue devuelto
- `license_expiring` - Licencia < 30 días (solo admin)

---

## Auditoría (Solo Admin)

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| GET | `/audit` | Lista paginada con filtros |
| GET | `/audit/entity/{type}/{id}` | Logs de una entidad |
| GET | `/audit/stats` | Estadísticas |

### Filtros GET /audit
```
skip=0&limit=50&entity_type=Study&entity_id=uuid&
action=update&user_id=uuid&date_from=2026-01-01&date_to=2026-12-31
```

**Acciones**: `create`, `update`, `delete`, `sign`, `assign`, `review`, `approve`, `return`, `view`

### Response item
```json
{
  "id": "uuid",
  "user_id": "uuid",
  "entity_type": "Study",
  "entity_id": "uuid",
  "action": "update",
  "old_values": {"status": "borrador", "report_data": {...}},
  "new_values": {"status": "firmado", "report_data": {...}},
  "ip_address": "172.16.1.50",
  "user_agent": "Mozilla/5.0...",
  "created_at": "2026-12-17T10:00:00Z",
  "user": {"id": "uuid", "username": "radio1", "full_name": "Dr. Pérez", "role": "radiologo"}
}
```

---

## Licencias (Admin)

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| GET | `/licenses` | Info licencia actual |
| POST | `/licenses` | Importar licencia (proveedor) |
| GET | `/licenses/public-key` | Clave pública RSA (PEM) |
| POST | `/licenses/validate` | Validar licencia offline |

### Importar licencia
```json
POST /licenses
{
  "license_key": "eyJleH...",     // base64url payload
  "signature": "LxsV16lJPIe...",  // base64 RSA-PSS-SHA256
  "hospital_name": "Hospital X",
  "hospital_code": "HOSPX",
  "issued_at": "2026-01-01T00:00:00Z",
  "expires_at": "2027-01-01T00:00:00Z",
  "max_users": 50,
  "max_studies_per_month": 10000,
  "modules_enabled": ["core", "hl7", "dicom", "pwa"],
  "hardware_id": "abc123..."  // opcional
}
```

### Response licencia actual
```json
{
  "is_valid": true,
  "hospital_name": "Hospital Arnaldo Milián Castro",
  "hospital_code": "HAMC",
  "issued_at": "2026-01-01T00:00:00Z",
  "expires_at": "2027-01-01T00:00:00Z",
  "days_remaining": 15,
  "max_users": 50,
  "current_users": 12,
  "max_studies_per_month": 10000,
  "current_studies_month": 1234,
  "modules_enabled": ["core", "hl7", "dicom", "pwa"],
  "hardware_id": "abc123...",
  "status": "valid"  // valid | expiring | expired | revoked
}
```

---

## Configuración del Sistema (Admin)

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| GET | `/system-config` | Todas las configs (categorizadas) |
| GET | `/system-config/{category}` | Configs de una categoría |
| PATCH | `/system-config/{category}/{key}` | Actualizar valor |
| POST | `/system-config/reset-defaults` | Inicializar defaults Cuba |

**Categorías**: `xavia`, `imedig`, `hl7`, `dicom_mwl`, `dicom_storage`, `general`

### Ejemplo actualizar
```json
PATCH /system-config/xavia/host
{
  "value": "172.16.1.10"
}
```

---

## Sincronización / Offline

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| POST | `/sync` | Push cambios offline + pull server |
| GET | `/sync/status` | Estado cola sync |

### Push offline (desde cliente)
```json
POST /sync
{
  "actions": [
    {"type": "create_study", "data": {...}, "timestamp": "2026-12-17T10:00:00Z", "client_id": "uuid"},
    {"type": "update_report", "study_id": "uuid", "data": {...}, "timestamp": "..."}
  ]
}
```

### Response
```json
{
  "synced": 2,
  "failed": 0,
  "server_changes": [
    {"type": "study_assigned", "study_id": "uuid", "assignee_id": "uuid"}
  ]
}
```

---

## Health Checks

| Endpoint | Descripción |
|----------|-------------|
| `GET /health` | Básico (nginx/frontend) |
| `GET /api/v1/health` | Completo (DB, Redis, Licencia, Workers) |

**Response /api/v1/health**:
```json
{
  "status": "healthy",
  "version": "0.1.0",
  "database": "connected",
  "redis": "connected",
  "license": "valid",
  "workers": {
    "mwl_scp": "running",
    "hl7_listener": "running",
    "xavia_sync": "idle",
    "imedig_sync": "running"
  },
  "timestamp": "2026-12-17T10:00:00Z"
}
```

---

## Códigos de Error

| HTTP | Code | Descripción |
|------|------|-------------|
| 400 | `VALIDATION_ERROR` | Body inválido (detalles en `detail`) |
| 401 | `UNAUTHORIZED` | Token faltante/expirado/inválido |
| 403 | `FORBIDDEN` | Sin permiso (rol insuficiente) |
| 404 | `NOT_FOUND` | Recurso no existe |
| 409 | `CONFLICT` | Duplicado (username, CI, MRN, accession) |
| 422 | `LICENSE_EXPIRED` | Licencia vencida → bloquea escrituras |
| 422 | `LICENSE_LIMIT` | Límite usuarios/estudios alcanzado |
| 429 | `RATE_LIMITED` | Demasiadas requests |
| 500 | `INTERNAL_ERROR` | Error servidor (ver logs) |
| 503 | `SERVICE_UNAVAILABLE` | DB/Redis caído |

**Formato error**:
```json
{
  "error": "VALIDATION_ERROR",
  "message": "Datos de entrada inválidos",
  "detail": [
    {"field": "email", "message": "Email inválido"},
    {"field": "password", "message": "Mínimo 8 caracteres"}
  ]
}
```

---

## Paginación Estándar

**Request**: `skip=0&limit=50` (max 100)

**Response**:
```json
{
  "items": [...],
  "total": 1234,
  "skip": 0,
  "limit": 50,
  "has_more": true
}
```

---

## Rate Limiting Headers

```
X-RateLimit-Limit: 100
X-RateLimit-Remaining: 87
X-RateLimit-Reset: 1702815600  # Unix timestamp
```

---

## Webhooks (Futuro)

Sistema preparado para webhooks salientes:
- `study.created`
- `study.signed`
- `study.approved`
- `license.expiring`

Configurable en `SystemConfig` → `webhook_urls` (JSON array).

---

**Versión API**: 1.0 (v1)  
**Versión RadReport**: 0.1.0  
**Actualizado**: Diciembre 2026