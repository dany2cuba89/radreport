# RadReport — Remaining Implementation Plan (Post-Phase 3)

**Date:** 2026-12-15  
**Scope:** Items not yet implemented after Phases 0-3  
**Goal:** Identify all remaining gaps for production hardening, testing, deployment, and advanced features.

---

## 1. Current Context / Assumptions

- **Phases 0-3 COMPLETE:** All core features functional (CRUD, workflow, DICOM, HL7, PDF, signatures, offline, dictation, audit, dark mode)
- **Stack:** FastAPI + React + PostgreSQL + SQLAlchemy 2.0 + Tailwind + Vite
- **Deployment target:** On-premise hospital server (Debian), behind proxy 192.168.1.3:3128
- **Integration:** XAVIA PACS (DICOM), HIS (HL7), Speechmatics (STT)

---

## 2. Architecture / Proposed Approach

This plan covers **production hardening** (testing, deployment, security, monitoring) and **advanced clinical features** (export formats, template macros, multi-study views). Each task is bite-sized (2-5 min) with exact file paths and verifiable commands.

---

## 3. Step-by-Step Tasks

### Phase A: Testing & Quality Assurance (Week 1)

#### A.1 Backend Unit Tests
**Files:** `backend/tests/` (create if missing)
```bash
# Create test structure
mkdir -p backend/tests/{unit,api,integration}
```
**Tasks:**
- `tests/conftest.py` — pytest fixtures (async client, test DB, auth headers)
- `tests/unit/test_auth.py` — JWT creation, password hash, role checks
- `tests/unit/test_pdf.py` — PDF generation with mock study data
- `tests/unit/test_signatures.py` — DigitalSignature creation/verification
- `tests/api/test_studies.py` — CRUD + workflow transitions (all 5 states)
- `tests/api/test_patients.py` — CRUD + search + MRN/CI uniqueness
- `tests/api/test_templates.py` — CRUD + role-based access
- `tests/api/test_hl7.py` — Inbound parsing, ORU generation, parse endpoint
- `tests/integration/test_xavia.py` — Mock pynetdicom C-FIND responses

**Commands:**
```bash
cd backend && source venv/bin/activate && pytest tests/ -v --cov=app --cov-report=term-missing
# Expected: >80% coverage, all tests pass
```

#### A.2 Frontend Unit Tests
**Files:** `frontend/src/**/*.test.tsx`
```bash
# Install test deps
cd frontend && pnpm add -D vitest @testing-library/react @testing-library/user-event jsdom
```
**Tasks:**
- `src/components/__tests__/Layout.test.tsx` — Sidebar nav, dark toggle, offline indicator
- `src/pages/__tests__/StudiesPage.test.tsx` — Table render, filters, pagination
- `src/pages/__tests__/StudyEditorPage.test.tsx` — Form validation, dictation, tabs
- `src/hooks/__tests__/useOfflineStore.test.ts` — Queue add/sync/clear

**Commands:**
```bash
cd frontend && pnpm test --run
# Expected: All component tests pass
```

#### A.3 E2E Tests (Playwright)
**Files:** `frontend/e2e/`
```bash
cd frontend && pnpm add -D @playwright/test && pnpm playwright install
```
**Tasks:**
- `e2e/auth.spec.ts` — Login/logout, token refresh, role redirect
- `e2e/study-workflow.spec.ts` — Create→Dictate→Review→Sign→Deliver
- `e2e/offline.spec.ts` — Create study offline → reconnect → sync
- `e2e/pdf.spec.ts` — Generate PDF → print → download

**Commands:**
```bash
cd frontend && pnpm playwright test
# Expected: All E2E tests pass
```

---

### Phase B: Deployment & Operations (Week 1-2)

#### B.1 Docker Configuration
**Files:** `Dockerfile.backend`, `Dockerfile.frontend`, `docker-compose.yml`, `.dockerignore`
```dockerfile
# Dockerfile.backend
FROM python:3.12-slim
WORKDIR /app
COPY backend/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY backend/ .
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```
```dockerfile
# Dockerfile.frontend
FROM node:20-alpine AS builder
WORKDIR /app
COPY frontend/package*.json ./
RUN pnpm install --frozen-lockfile
COPY frontend/ .
RUN pnpm run build

FROM nginx:alpine
COPY --from=builder /app/dist /usr/share/nginx/html
COPY frontend/nginx.conf /etc/nginx/conf.d/default.conf
EXPOSE 80
```
```yaml
# docker-compose.yml
version: '3.8'
services:
  postgres:
    image: postgres:16
    environment:
      POSTGRES_DB: radreport
      POSTGRES_USER: radreport
      POSTGRES_PASSWORD: ${DB_PASSWORD}
    volumes:
      - postgres_data:/var/lib/postgresql/data
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U radreport"]
      interval: 10s
      timeout: 5s
      retries: 5

  backend:
    build:
      context: .
      dockerfile: Dockerfile.backend
    environment:
      DATABASE_URL: postgresql+asyncpg://radreport:${DB_PASSWORD}@postgres:5432/radreport
      SECRET_KEY: ${SECRET_KEY}
      MWL_ENABLED: "true"
      XAVIA_AE_TITLE: "XAVIA"
      XAVIA_HOST: ${XAVIA_HOST}
      XAVIA_PORT: 104
    depends_on:
      postgres:
        condition: service_healthy
    ports:
      - "8000:8000"

  frontend:
    build:
      context: .
      dockerfile: Dockerfile.frontend
    ports:
      - "80:80"
    depends_on:
      - backend

volumes:
  postgres_data:
```

**Commands:**
```bash
docker-compose build && docker-compose up -d
docker-compose logs -f backend
# Expected: Backend starts, runs migrations, serves on :8000
```

#### B.2 Database Migrations (Alembic)
**Files:** `backend/alembic/` — ensure all models have migrations
```bash
cd backend && source venv/bin/activate
alembic revision --autogenerate -m "Add AuditLog, DigitalSignature updates"
alembic upgrade head
# Expected: No errors, tables created
```

#### B.3 Environment Configuration
**Files:** `.env.example`, `.env.production.example`
```bash
# .env.example
DATABASE_URL=postgresql+asyncpg://user:pass@localhost:5432/radreport
SECRET_KEY=change-me-32-chars-min
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60

MWL_ENABLED=true
MWL_AE_TITLE=RADREPORT
MWL_PORT=104
MWL_BIND_ADDRESS=0.0.0.0

XAVIA_AE_TITLE=XAVIA
XAVIA_HOST=192.168.1.10
XAVIA_PORT=104

SPEECHMATICS_API_KEY=your-key
SPEECHMATICS_LANGUAGE=es

SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=alerts@hospital.cu
SMTP_PASSWORD=app-password
SMTP_FROM=RadReport <noreply@hospital.cu>

CLOUDFLARE_AIG_TOKEN=your-token
```

#### B.4 Systemd Services (Non-Docker Deploy)
**Files:** `/etc/systemd/system/radreport-backend.service`, `radreport-frontend.service`
```ini
# radreport-backend.service
[Unit]
Description=RadReport Backend
After=network.target postgresql.service
Requires=postgresql.service

[Service]
Type=exec
User=dany
WorkingDirectory=/media/dany/SALVAS/proyectos/radreport/backend
EnvironmentFile=/media/dany/SALVAS/proyectos/radreport/.env
ExecStart=/media/dany/SALVAS/proyectos/radreport/backend/venv/bin/uvicorn app.main:app --host 0.0.0.0 --port 8000
Restart=on-failure
RestartSec=5

[Install]
WantedBy=multi-user.target
```

**Commands:**
```bash
sudo systemctl daemon-reload
sudo systemctl enable --now radreport-backend radreport-frontend
sudo systemctl status radreport-backend
```

#### B.5 Nginx Reverse Proxy
**Files:** `/etc/nginx/sites-available/radreport`
```nginx
server {
    listen 80;
    server_name radreport.hospital.cu;

    # Frontend
    location / {
        proxy_pass http://localhost:3000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }

    # Backend API
    location /api/ {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        
        # WebSocket for dictation (if needed)
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
    }

    # Health
    location /health {
        proxy_pass http://localhost:8000/health;
    }
}
```

---

### Phase C: Security Hardening (Week 2)

#### C.1 Rate Limiting
**Files:** `backend/app/main.py` — add slowapi
```bash
cd backend && source venv/bin/activate && pip install slowapi
```
```python
# In main.py
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded

limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# Apply to auth endpoints
@router.post("/login")
@limiter.limit("5/minute")
async def login(...):
```

#### C.2 Security Headers
**Files:** `backend/app/main.py` — add middleware
```python
from starlette.middleware.sessions import SessionMiddleware
from starlette.middleware.trustedhost import TrustedHostMiddleware

app.add_middleware(TrustedHostMiddleware, allowed_hosts=["radreport.hospital.cu", "localhost"])
app.add_middleware(SessionMiddleware, secret_key=settings.secret_key)
```

#### C.3 CORS Hardening
**Files:** `backend/app/main.py` — restrict origins
```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://radreport.hospital.cu"],  # No wildcard in prod
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type", "X-Requested-With"],
    max_age=3600,
)
```

#### C.4 Input Validation & Sanitization
**Files:** `backend/app/schemas.py` — add validators
```python
# In StudyCreate
study_description: Optional[str] = Field(None, max_length=256)
@field_validator('study_description')
@classmethod
def sanitize_description(cls, v):
    if v:
        import bleach
        return bleach.clean(v, tags=[], attributes={}, strip=True)
    return v
```

---

### Phase D: Monitoring & Observability (Week 2)

#### D.1 Structured Logging
**Files:** `backend/app/logging_config.py`
```python
import logging
import json
import sys
from datetime import datetime

class JSONFormatter(logging.Formatter):
    def format(self, record):
        log = {
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "module": record.module,
            "function": record.funcName,
            "line": record.lineno,
        }
        if record.exc_info:
            log["exception"] = self.formatException(record.exc_info)
        return json.dumps(log)

def setup_logging():
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(JSONFormatter())
    root = logging.getLogger()
    root.setLevel(logging.INFO)
    root.handlers = [handler]
```

#### D.2 Health Check Endpoint (Enhanced)
**Files:** `backend/app/main.py` — extend `/health`
```python
@app.get("/health")
async def health_check(db: AsyncSession = Depends(get_db)):
    checks = {}
    # DB
    try:
        await db.execute(text("SELECT 1"))
        checks["database"] = "healthy"
    except Exception as e:
        checks["database"] = f"unhealthy: {e}"
    
    # XAVIA (optional)
    try:
        client = get_xavia_client()
        client.verify_connection()
        checks["xavia"] = "healthy"
    except Exception as e:
        checks["xavia"] = f"unhealthy: {e}"
    
    # MWL
    checks["mwl"] = "enabled" if settings.mwl_enabled else "disabled"
    
    status = "healthy" if all(v == "healthy" or v == "enabled" or v == "disabled" for v in checks.values()) else "degraded"
    return {"status": status, "checks": checks, "version": settings.app_version}
```

#### D.3 Metrics (Prometheus)
**Files:** `backend/app/main.py` — add prometheus-fastapi-instrumentator
```bash
pip install prometheus-fastapi-instrumentator
```
```python
from prometheus_fastapi_instrumentator import Instrumentator

Instrumentator().instrument(app).expose(app, endpoint="/metrics", include_in_schema=False)
```

#### D.4 Log Rotation
**Files:** `/etc/logrotate.d/radreport`
```
/var/log/radreport/*.log {
    daily
    rotate 30
    compress
    delaycompress
    missingok
    notifempty
    create 640 dany dany
}
```

---

### Phase E: Advanced Clinical Features (Week 3-4)

#### E.1 DICOM Structured Report (SR) Export
**Files:** `backend/app/services/dicom_sr.py` (new)
```python
# Generate DICOM SR (TID 5000 - Radiology Report)
from pydicom import Dataset
from pydicom.sr.coding import Code
from pydicom.sr.templates import TemplateFactory

def generate_dicom_sr(study: Study, author: User) -> bytes:
    sr = Dataset()
    sr.SOPClassUID = '1.2.840.10008.5.1.4.1.1.88.11'  # Basic Text SR
    sr.SOPInstanceUID = generate_uid()
    sr.StudyInstanceUID = study.study_instance_uid
    sr.SeriesInstanceUID = generate_uid()
    sr.PatientName = f"{study.patient.last_name}^{study.patient.first_name}"
    sr.PatientID = study.patient.mrn
    # ... populate SR content tree per TID 5000
    return sr.to_bytes()
```

**API:** `GET /api/v1/studies/{id}/dicom-sr`

#### E.2 HL7 CDA Export (Clinical Document Architecture)
**Files:** `backend/app/services/cda.py` (new)
```python
# Generate CCD/CCD-R2 compatible XML
from lxml import etree

def generate_cda(study: Study) -> str:
    root = etree.Element("ClinicalDocument", xmlns="urn:hl7-org:v3")
    # ... populate per HL7 CDA R2 schema
    return etree.tostring(root, pretty_print=True, encoding='utf-8').decode()
```

**API:** `GET /api/v1/studies/{id}/cda`

#### E.3 Template Macros & Conditional Sections
**Files:** 
- `backend/app/models.py` — extend `TemplateSection`
- `backend/app/schemas.py` — extend `TemplateSection`
- `frontend/src/pages/TemplatesPage.tsx` — macro editor UI

```python
# Model additions
class TemplateSection(Base):
    # ... existing fields
    macro_type = Column(String(32), nullable=True)  # "text", "calculation", "conditional", "repeat"
    macro_config = Column(JSON, nullable=True)  # {"formula": "...", "condition": "...", "repeat_on": "..."}
    is_required = Column(Boolean, default=False)
    display_order = Column(Integer, default=0)
```

**Frontend:** Add macro builder in Template editor (expression builder for calculations, conditionals)

#### E.4 Study Comparison View
**Files:** `frontend/src/pages/StudyComparisonPage.tsx` (new), route in `App.tsx`
```tsx
// Side-by-side comparison of 2+ studies for same patient
// Show: images (if DICOM viewer integrated), report text diff, structured data diff, status timeline
```

#### E.5 Patient Merge / Duplicate Detection
**Files:** `backend/app/api/v1/patients.py` — add merge endpoint
```python
@router.post("/merge")
async def merge_patients(
    source_id: UUID,
    target_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(require_role(UserRole.ADMIN))
):
    # Reassign all studies, signatures, audit logs from source → target
    # Soft-delete source patient
    # Log audit trail
```

**Frontend:** `PatientsPage.tsx` — "Detect Duplicates" button + merge modal

#### E.6 Certificate Management UI
**Files:** `frontend/src/pages/SettingsPage.tsx` — "Certificados" tab
```tsx
// Upload PFX/P12, extract cert + private key
// Store PEM in user.certificate_pem, DN in certificate_dn
// Show cert info (issuer, expiry, subject)
// Test signature generation
```

---

### Phase F: User Experience Polish (Week 3)

#### F.1 Keyboard Shortcuts
**Files:** `frontend/src/hooks/useKeyboardShortcuts.ts` (new), integrate in `Layout.tsx`
```typescript
// Global shortcuts:
// Ctrl+S → Save study
// Ctrl+D → Start/stop dictation
// Ctrl+P → Print PDF
// Ctrl+Shift+T → Toggle theme
// Alt+1/2/3 → Navigate tabs
```

#### F.2 User Preferences
**Files:** `backend/app/models.py` — add `UserPreference` model
```python
class UserPreference(Base):
    __tablename__ = "user_preferences"
    user_id = Column(UUID, ForeignKey("users.id"), primary_key=True)
    theme = Column(String(16), default="system")  # light, dark, system
    dictation_language = Column(String(8), default="es")
    auto_save_interval = Column(Integer, default=30)  # seconds
    items_per_page = Column(Integer, default=20)
    default_template_id = Column(UUID, ForeignKey("templates.id"), nullable=True)
```

**API:** `GET/PATCH /api/v1/users/me/preferences`

#### F.3 Template Versioning UI
**Files:** `frontend/src/pages/TemplatesPage.tsx` — version history modal
```tsx
// Show template versions with diff
// "Revert to this version" action
// Compare current vs selected version
```

#### F.4 Accessibility (a11y)
**Files:** Audit all pages for:
- Semantic HTML (headings, landmarks, labels)
- ARIA labels on icon-only buttons
- Focus visible outlines
- Color contrast (WCAG AA)
- Screen reader announcements for toasts, status changes

---

### Phase G: Documentation (Week 4)

#### G.1 API Documentation
**Files:** Auto-generated via FastAPI → `/docs` (Swagger UI), `/redoc`
```python
# Ensure all endpoints have:
# - summary, description
# - response_model with examples
# - status codes documented
```

#### G.2 Developer README
**Files:** `README.md` (root)
```markdown
# RadReport
## Quick Start
docker-compose up -d

## Environment Variables
See .env.example

## API Docs
http://localhost:8000/docs

## Development
Backend: cd backend && source venv/bin/activate && uvicorn app.main:app --reload
Frontend: cd frontend && pnpm dev

## Testing
Backend: pytest
Frontend: pnpm test && pnpm playwright test
```

#### G.3 Admin Guide
**Files:** `docs/admin-guide.md`
- User management
- Template management
- XAVIA/HIS configuration
- Backup/restore procedures
- Log analysis

#### G.4 User Manual
**Files:** `docs/user-manual.md`
- Study creation workflow
- Dictation usage
- Template selection
- PDF generation/printing
- Offline mode

---

## 4. Tests / Validation

| Phase | Validation Command | Success Criteria |
|-------|-------------------|------------------|
| A.1 | `cd backend && pytest --cov=app --cov-fail-under=80` | >80% coverage, 0 failures |
| A.2 | `cd frontend && pnpm test --run` | 0 failures |
| A.3 | `cd frontend && pnpm playwright test` | 0 failures |
| B.1 | `docker-compose up -d && curl localhost:8000/health` | `{"status":"healthy",...}` |
| B.4 | `systemctl status radreport-backend` | `active (running)` |
| C.1 | `curl -i -X POST localhost:8000/api/v1/auth/login -d '{}'` (x6) | 429 on 6th request |
| D.2 | `curl localhost:8000/health` | All checks "healthy" |
| D.3 | `curl localhost:8000/metrics` | Prometheus metrics exposed |
| E.1 | `curl localhost:8000/api/v1/studies/{id}/dicom-sr` | Valid DICOM SR bytes |
| E.2 | `curl localhost:8000/api/v1/studies/{id}/cda` | Valid CDA XML |

---

## 5. Risks, Tradeoffs, Open Questions

### Risks
| Risk | Likelihood | Impact | Mitigation |
|------|------------|--------|------------|
| XAVIA network changes break C-FIND | Medium | Sync fails | Alert on sync failure, fallback to manual trigger |
| Speechmatics API quota exceeded | Low | Dictation down | Cache audio locally, retry with backoff |
| Certificate expiry breaks signatures | Medium | Legal validity | Monitor cert expiry, notify 30 days prior |
| Database growth → slow queries | High | Performance | Add indexes, partition audit_logs by month |

### Tradeoffs
| Decision | Chosen | Alternative |
|----------|--------|-------------|
| Docker vs Systemd | Both documented | Choose one for prod |
| DICOM SR vs CDA vs PDF | All three | Start with PDF + DICOM SR |
| Template macros complexity | Expression builder | Full scripting (too complex) |
| Patient merge | Admin-only soft delete | Hard delete (lose audit trail) |

### Open Questions
1. **Multi-hospital:** Single DB with `hospital_id` column, or separate schemas?
2. **Image viewer:** Integrate OHIF/Orthanc for DICOM images, or link to XAVIA?
3. **Mobile PWA:** Service worker for offline app shell (not just data)?
4. **Report approval workflow:** Add "QA" state between firmado/entregado?
5. **Audit log retention:** Auto-archive >1 year to cold storage?

---

## 6. Priority Matrix

| Priority | Tasks | Est. Effort |
|----------|-------|-------------|
| **P0 (Blocker for prod)** | A.1, A.2, B.1, B.2, C.1, C.2, D.1, D.2 | 40h |
| **P1 (Prod hardening)** | B.3, B.4, B.5, C.3, C.4, D.3, D.4, G.1, G.2 | 24h |
| **P2 (Clinical value)** | E.1, E.2, E.5, F.1, F.2 | 32h |
| **P3 (Nice to have)** | E.3, E.4, E.6, F.3, F.4, G.3, G.4 | 24h |

**Total remaining: ~120h (3-4 weeks)**

---

## 7. File Map for Implementer

```
radreport/
├── backend/
│   ├── tests/                    # NEW: Unit/API/Integration tests
│   ├── app/
│   │   ├── logging_config.py     # NEW: Structured JSON logging
│   │   ├── services/
│   │   │   ├── dicom_sr.py       # NEW: DICOM SR export
│   │   │   ├── cda.py            # NEW: HL7 CDA export
│   │   ├── api/v1/
│   │   │   ├── audit.py          # DONE
│   │   │   ├── patients.py       # ADD: merge endpoint
│   │   │   ├── users.py          # ADD: preferences endpoint
│   │   └── models.py             # ADD: UserPreference, TemplateSection.macro_*
├── frontend/
│   ├── src/
│   │   ├── hooks/
│   │   │   ├── useKeyboardShortcuts.ts  # NEW
│   │   ├── pages/
│   │   │   ├── StudyComparisonPage.tsx  # NEW
│   │   │   ├── SettingsPage.tsx         # ADD: Certificados, Preferencias tabs
│   │   │   ├── TemplatesPage.tsx        # ADD: Version history, macro builder
│   │   ├── e2e/                   # NEW: Playwright tests
│   │   └── components/            # ADD: a11y improvements
├── docker-compose.yml             # NEW
├── Dockerfile.backend             # NEW
├── Dockerfile.frontend            # NEW
├── .env.example                   # NEW
├── nginx.conf                     # NEW
├── radreport-backend.service      # NEW
├── radreport-frontend.service     # NEW
└── docs/                          # NEW
    ├── admin-guide.md
    └── user-manual.md
```

---

**Next Step:** Confirm priority (P0 first), then execute via subagent-driven development starting with Phase A (Testing).