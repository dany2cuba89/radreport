# Manual Técnico - RadReport

## Arquitectura General

```
┌─────────────────────────────────────────────────────────────────┐
                        CLIENTE (Navegador)                         
│  React 18 + TypeScript + Vite + Tailwind + Zustand              │
│  PWA: Service Worker (Workbox) + IndexedDB + Background Sync    │
└────────────────────────────────┬────────────────────────────────┘
                                 │ HTTPS/WSS
                                 ▼
┌─────────────────────────────────────────────────────────────────┐
                        NGINX (Reverse Proxy)                      
│  TLS Termination │ Rate Limiting │ Static Files │ WebSocket    │
└────────────────────────────────┬────────────────────────────────┘
                                 │
                    ┌────────────┼────────────┐
                    ▼            ▼            ▼
            ┌─────────────┐ ┌──────────┐ ┌─────────────┐
            │   BACKEND   │ │ POSTGRES │ │    REDIS    │
            │  FastAPI    │ │   16     │ │     7       │
            │  (Async)    │ │  (Data)  │ │ (Cache/Queue)│
            └──────┬──────┘ └──────────┘ └─────────────┘
                   │
        ┌──────────┼──────────┐
        ▼          ▼          ▼
   ┌────────┐ ┌────────┐ ┌────────┐
   │ HL7    │ │ DICOM  │ │ XAVIA  │
   │ MLLP   │ │ SCP/SCU│ │ Sync   │
   │ :2575  │ │ :104   │ │ Worker │
   └────────┘ └────────┘ └────────┘
```

---

## Backend (FastAPI)

### Estructura de Módulos
```
backend/app/
├── api/v1/           # Endpoints REST
│   ├── auth.py       # Login, JWT, refresh
│   ├── users.py      # CRUD usuarios, RBAC
│   ├── patients.py   # MPI Pacientes
│   ├── studies.py    # Estudios, workflow, PDF
│   ├── templates.py  # Plantillas RADLEX/BI-RADS
│   ├── hl7.py        # HL7 inbound/outbound
│   ├── sync.py       # Offline sync queue
│   ├── dicom.py      # DICOM C-FIND, MWL
│   ├── audit.py      # Auditoría inmutable
│   ├── licenses.py   # Licencia comercial
│   └── system_config.py # Config servidores
├── models.py         # SQLAlchemy 2.0 models
├── schemas.py        # Pydantic v2 schemas
├── database.py       # AsyncPG + SQLAlchemy async
├── auth.py           # JWT, bcrypt, dependencies
├── config.py         # Pydantic Settings
├── main.py           # FastAPI app + lifespan
└── services/         # Lógica de negocio
    ├── pdf.py        # WeasyPrint + Jinja2
    ├── mwl_scp.py    # pynetdicom MWL SCP
    ├── xavia_dicom.py# C-FIND XAVIA
    ├── imedig_dicom.py # C-FIND IMEDIG
    ├── hl7_processor.py # hl7apy parser
    ├── license.py    # RSA signatures
    └── notifications.py # WebSocket/email
```

### Modelos Principales
| Modelo | Tabla | Descripción |
|--------|-------|-------------|
| User | users | Usuarios + RBAC |
| Patient | patients | MPI (MRN, CI) |
| Study | studies | Estudios radiológicos |
| Template | templates | Plantillas versionadas |
| HL7Message | hl7_messages | Log HL7 in/out |
| AuditLog | audit_logs | Inmutable (hash chain) |
| License | licenses | Licencia comercial RSA |
| SystemConfig | system_config | Config dinámica |
| OfflineQueue | offline_queue | Sync diferida |

### Autenticación
- **JWT**: RS256 (access 30min, refresh 7d)
- **Audience**: `radreport`, **Issuer**: `radreport-auth`
- **Roles**: admin > especialista > residente > tecnico
- **Dependencies**: `get_current_user`, `require_admin`, etc.

### Base de Datos
- **Async**: SQLAlchemy 2.0 + asyncpg
- **Pool**: 10-20 conexiones, pre_ping=true
- **Migraciones**: Alembic (versionadas en `alembic/versions/`)
- **Índices**: study_status, accession_number, patient_mrn, hl7_control_id

---

## Frontend (React PWA)

### Estructura
```
frontend/src/
├── components/       # Layout, UI reutilizables
├── pages/           # Rutas principales
│   ├── LoginPage.tsx
│   ├── DashboardPage.tsx
│   ├── StudiesPage.tsx
│   ├── StudyEditorPage.tsx
│   ├── PatientsPage.tsx
│   ├── TemplatesPage.tsx
│   ├── SettingsPage.tsx
│   └── UsersPage.tsx
├── contexts/        # React Context
│   └── AuthContext.tsx  # User, token, theme, permissions
├── hooks/           # Custom hooks
│   ├── useOfflineStore.ts  # IndexedDB + sync queue
│   └── useAuth.ts
├── services/        # API client
│   └── api.ts       # Axios + interceptors
├── types/           # TypeScript interfaces
│   └── index.ts
├── utils/           # Helpers
└── App.tsx          # Rutas + AuthProvider
```

### Estado Global (Zustand)
- **AuthStore**: user, token, login/logout, refresh
- **OfflineStore**: pendingActions[], isOnline, sync()
- **ThemeStore**: light/dark/system

### Offline-First
1. **Service Worker** (Workbox): Cache shell + assets + API GET
2. **IndexedDB** (idb): Cola acciones offline (create_study, update_report, etc.)
3. **Background Sync**: Al recuperar conexión → POST `/api/v1/sync`
4. **Conflictos**: Server-wins (timestamp), notificar usuario

### Build & Deploy
```bash
pnpm install
pnpm run build  # tsc + vite build → dist/
# Servir dist/ con nginx
```

---

## Integraciones Hospitalarias

### HL7 v2.x (MLLP)
**Puerto**: 2575 (TCP)

**Mensajes Soportados:**

| Tipo | Dirección | Descripción |
|------|-----------|-------------|
| ORM^O01 | Inbound | Orden de estudio (Worklist) |
| ADT^A01/A08 | Inbound | Alta/Modificación paciente |
| ORU^R01 | Outbound | Informe radiológico resultado |
| MDM^T02 | Outbound | Documento clínico (PDF embed) |
| ACK | Bidireccional | Confirmación recibo |

**Procesamiento Inbound:**
1. Recibir MLLP frame (0x0B...0x1C0D)
2. Parsear con hl7apy
3. Validar MSH, PID, ORC, OBR
4. Crear/actualizar Patient + Study (BORRADOR)
5. Generar ACK (AA/AE) + enviar

**Generación Outbound (al estado ENTREGADO):**
1. Construir ORU^R01 con OBX segmentos por sección
2. Embed PDF en OBX-5 (Base64) o MDM^T02
3. Enviar MLLP a HIS configurado
4. Esperar ACK, reintentar 3x

### DICOM (pynetdicom)

#### MWL SCP (Worklist) - Puerto 104
- AE Title: `RADREPORT_MWL`
- Soporta: C-FIND (Modality, ScheduledStationAET, Date, Patient)
- Retorna: Estudios en BORRADOR/DICTADO con UIDs válidos

#### C-FIND SCU (XAVIA / IMEDIG)
- **XAVIA**: Host 172.16.1.10:104, AE: XAVIA
- **IMEDIG**: Host 172.16.1.8:11112, AE: IMEDIG
- Query: Study Date range + Patient Name filter
- Sync: Cada 60s (últimas 2h) + inicial 24h
- Filtra: `PhilipsService*` (test equipment)

#### Storage SCP (Opcional) - Puerto 11112
- AE Title: `RADREPORT_STORAGE`
- Recibe imágenes → vincula a Study via StudyInstanceUID
- **No visualiza**: Solo referencia para link

---

## Generación PDF

### Pipeline
```
Study (structured_data + report_text)
    │
    ▼
Jinja2 Template (HTML + CSS)
    │
    ▼
WeasyPrint (HTML → PDF)
    │
    ▼
Bytes → Download / HL7 Embed / Storage
```

### Template Features
- **Fuentes**: DejaVu Sans (Unicode, cubano)
- **Layout**: @page margins, headers/footers
- **Secciones**: Dinámicas desde structured_data
- **Firmas**: Timestamp + usuario (no PKCS#7)
- **Validez**: Texto legal MINSAP/ONAT opcional

### Personalización
Editar `backend/app/services/pdf.py` → `HTML_TEMPLATE` string
Variables disponibles: `study`, `patient`, `author`, `reviewer`, `template`, `hospital_name`, `now`

---

## Licencia Comercial

### Esquema RSA-PSS
```
Licencia = Base64URL(JSON_Payload) + "." + Base64URL(RSA_PSS_Signature)

Payload:
{
  "hospital_name": "Hospital X",
  "hospital_code": "HOSPX",
  "issued_at": "2026-01-15T10:00:00",
  "expires_at": "2027-01-15T10:00:00",
  "max_users": 50,
  "max_studies_per_month": 10000,
  "modules_enabled": ["core","hl7","dicom","pwa"],
  "hardware_id": "sha256(hostname+cpu+disk)[:32]",
  "version": 1
}
```

### Validación (Startup + Middleware)
1. Leer licencia activa de BD
2. Decodificar payload
3. Verificar firma RSA-PSS-SHA256 con clave pública
4. Verificar expiración > now
5. Verificar hardware_id (si presente)
6. Middleware bloquea `/api/v1/*` si inválida (excepto /licenses, /auth)

### Claves RSA
- **2048 bits**, PSS-SHA256, salt=MAX_LENGTH
- Privada: Solo proveedor (firma licencias)
- Pública: Distribuida en app (verificación)

---

## Seguridad

### Contraseñas
- **bcrypt** (cost=12) via passlib
- Mínimo 8 caracteres
- No almacenamiento en texto plano

### Tokens JWT
```python
# Access token (30 min)
{
  "sub": "username",
  "role": "especialista",
  "exp": timestamp,
  "aud": "radreport",
  "iss": "radreport-auth",
  "type": "access"
}

# Refresh token (7 días)
{ ... "type": "refresh" }
```

### Headers Seguridad (nginx)
```nginx
X-Frame-Options: DENY
X-Content-Type-Options: nosniff
X-XSS-Protection: 1; mode=block
Referrer-Policy: strict-origin-when-cross-origin
Content-Security-Policy: default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline';
HSTS: max-age=31536000 (solo HTTPS)
```

### Rate Limiting (slowapi)
- Login: 5 req/min/IP
- API general: 100 req/min/user
- HL7 inbound: Sin límite (API key)

### Auditoría Inmutable
- Hash chain: SHA256(prev_hash + current_data)
- Tabla: `audit_logs` (append-only)
- Acciones: create, update, delete, sign, view, login, export
- Entidades: Study, Patient, Template, User, License

---

## Testing

### Backend (pytest)
```bash
cd backend
source venv/bin/activate
pytest -v --cov=app
# Unit: tests/unit/
# API: tests/api/
# Services: tests/services/
# Fixtures: tests/conftest.py (async, BD test)
```

### Frontend (vitest)
```bash
cd frontend
pnpm test
# Componentes: src/**/*.test.tsx
# Hooks: src/hooks/__tests__/
```

### E2E (Playwright - opcional)
```bash
pnpm playwright install
pnpm test:e2e
```

---

## Despliegue Producción

### Docker Compose (Recomendado)
```yaml
# docker-compose.prod.yml
services:
  postgres:
    image: postgres:16
    volumes: [pgdata:/var/lib/postgresql/data]
    environment: [POSTGRES_PASSWORD_FILE=/run/secrets/db_pass]
    secrets: [db_pass]

  redis:
    image: redis:7-alpine
    command: redis-server --requirepass ${REDIS_PASSWORD}

  backend:
    build: ./backend
    environment: [DATABASE_URL, SECRET_KEY, ...]
    depends_on: [postgres, redis]
    deploy:
      resources:
        limits: {cpus: '2', memory: '2G'}

  frontend:
    build: ./frontend
    depends_on: [backend]

  nginx:
    image: nginx:alpine
    ports: ["80:80", "443:443"]
    volumes: [./nginx.conf:/etc/nginx/nginx.conf, certs:/etc/ssl]
    depends_on: [frontend, backend]
```

### Secrets Management
- **Docker Secrets**: DB password, Redis password, JWT secret
- **Archivos .env**: Solo desarrollo
- **Rotación**: Re-deploy con nuevos secrets

### Monitoring
- **Health**: `GET /health` → `{status, version, license}`
- **Métricas**: Prometheus `/metrics` (opcional)
- **Logs**: JSON structured (structlog) → Loki/ELK

---

## Escalabilidad y Límites

### Capacidad Estimada
| Recurso | Límite Suave | Límite Duro |
|---------|-------------|-------------|
| Estudios/mes | 10,000 | 50,000 |
| Usuarios concurrentes | 50 | 200 |
| HL7 msg/min | 100 | 500 |
| DICOM C-FIND/sec | 10 | 50 |
| Tamaño PDF | 5 MB | 20 MB |

### Optimizaciones
- **DB**: Índices compuestos, particionado mensual (studies)
- **Cache**: Redis para plantillas, usuarios, config
- **Async**: FastAPI async endpoints, background tasks
- **CDN**: Assets estáticos via nginx/CDN

---

## API Reference (Resumen)

### Auth
- `POST /api/v1/auth/login` - Login → tokens
- `POST /api/v1/auth/refresh` - Refresh access token
- `GET /api/v1/auth/me` - Usuario actual

### Estudios
- `GET /api/v1/studies` - Lista paginada + filtros
- `POST /api/v1/studies` - Crear
- `GET /api/v1/studies/{id}` - Detalle
- `PATCH /api/v1/studies/{id}` - Actualizar (incluye status)
- `DELETE /api/v1/studies/{id}` - Borrar (admin)
- `GET /api/v1/studies/{id}/pdf` - Descargar PDF

### Pacientes
- `GET /api/v1/patients` - Lista + búsqueda
- `POST /api/v1/patients` - Crear
- `GET /api/v1/patients/mrn/{mrn}` - Por MRN

### Plantillas
- `GET /api/v1/templates` - Lista + filtros
- `POST /api/v1/templates` - Crear
- `PATCH /api/v1/templates/{id}` - Actualizar

### HL7
- `POST /api/v1/hl7/inbound` - Recibir MLLP (API key)
- `GET /api/v1/hl7` - Log mensajes

### Sync
- `POST /api/v1/sync` - Sincronizar cola offline
- `GET /api/v1/sync/pending` - Pendientes

### Licencia
- `GET /api/v1/licenses/status` - Estado actual
- `GET /api/v1/licenses` - Lista (admin)
- `POST /api/v1/licenses` - Crear (admin)
- `POST /api/v1/licenses/{id}/renew` - Renovar

### Config Sistema
- `GET /api/v1/system-config` - Todas (admin)
- `GET /api/v1/system-config/category/{cat}` - Por categoría
- `PUT /api/v1/system-config/{key}` - Actualizar
- `GET /api/v1/system-config/xavia/config` - Runtime
- `GET /api/v1/system-config/imedig/config` - Runtime

---

## Versionado y Changelog

### SemVer
- **MAJOR**: Breaking API, schema DB
- **MINOR**: Nuevas features, endpoints
- **PATCH**: Bugfixes, docs

### Ramas Git
- `main`: Producción (tags vX.Y.Z)
- `develop`: Integración continua
- `feature/*`: Features
- `hotfix/*`: Parches producción

### Migraciones BD
```bash
# Nueva migración
alembic revision --autogenerate -m "descripcion"

# Aplicar
alembic upgrade head

# Verificar
alembic current
alembic history
```