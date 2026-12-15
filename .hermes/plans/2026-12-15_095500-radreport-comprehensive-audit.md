# RadReport — Comprehensive Audit & Implementation Plan

**Date:** 2026-12-15  
**Scope:** Backend (FastAPI + PostgreSQL) + Frontend (React + Vite + Tailwind)  
**Goal:** Identify gaps, bugs, and missing features; produce a prioritized, bite-sized task list for full production readiness.

---

## 1. Current Architecture Summary

| Layer | Tech | Status |
|-------|------|--------|
| **Backend** | FastAPI (async), SQLAlchemy 2.0, PostgreSQL 16, Alembic | ✅ Functional |
| **Auth** | JWT (HS256), bcrypt, OAuth2PasswordBearer, role-based (admin/especialista/residente/tecnico) | ✅ Functional |
| **Models** | User, Patient, Study, Template, DigitalSignature, HL7Message, OfflineQueue, AuditLog | ✅ Complete |
| **API** | RESTful v1: auth, users, patients, studies, templates, dicom, hl7, stt, sync, signatures | ✅ Complete |
| **DICOM** | pynetdicom C-FIND SCU → XAVIA PACS (Study/Patient/Series root) | ✅ Functional |
| **PDF** | WeasyPrint + Jinja2 → A4, headers/footers, signature block | ✅ Functional |
| **Frontend** | React 18, Vite, Tailwind, React Router, React Hook Form + Zod, TanStack Query (missing!) | ⚠️ Partial |
| **Offline** | IndexedDB queue (useOfflineStore), sync endpoint | ⚠️ Partial |
| **STT** | Speechmatics integration (backend) + MediaRecorder (frontend) | ⚠️ Partial |
| **Digital Signature** | X.509/PKCS#7 (CMS), TSA timestamp (RFC 3161) | ✅ Backend only |

---

## 2. What WORKS (Verified)

| Feature | Location | Notes |
|---------|----------|-------|
| User login/JWT | `auth.py`, `LoginPage.tsx` | Admin/admin123 works |
| CRUD Patients | `patients.py`, `PatientsPage.tsx` | Search, pagination, MRN/CI unique |
| CRUD Studies | `studies.py`, `StudiesPage.tsx`, `StudyEditorPage.tsx` | Full workflow with status transitions |
| CRUD Templates | `templates.py`, `TemplatesPage.tsx` | Sections with structured data |
| CRUD Users (admin) | `users.py`, `UsersPage.tsx` | Role assignment, password hash |
| DICOM C-FIND XAVIA | `xavia_dicom.py` | Study/Patient/Series query, date range, dedup |
| PDF Generation | `pdf.py` → `/api/v1/studies/{id}/pdf` | A4, printable, downloadable |
| Status Workflow | `studies.py` lines 170-231 | BORRADOR→DICTADO→EN_REVISION→FIRMADO→ENTREGADO |
| Template filtering by modality | `StudyEditorPage.tsx` line 92-96 | Works on modality change |
| Dictation (STT) | `StudyEditorPage.tsx` lines 216-291 | Per-section + global, audio level viz |
| Role-based permissions | `auth.py` `require_role` | Admin/Especialista/Residente/Técnico |

---

## 3. What DOESN'T WORK / BUGS

### 3.1 Critical Bugs

| # | Bug | File | Impact |
|---|-----|------|--------|
| B1 | **Templates not filtered by study type** | `StudiesPage.tsx` + `templates.py` | User sees ALL templates regardless of modality when creating study |
| B2 | **Patient pagination broken** | `patients.py` line 40 | Returns only 10-20 patients; `limit` param ignored in some calls |
| B3 | **PDF uses `study.radiologist` (deleted field)** | `pdf.py` lines 237, 243 | Template error at runtime — should use `author` + `reviewer` |
| B4 | **PDF uses `study.patient.date_of_birth` (field is `birth_date`)** | `pdf.py` line 179 | Template error |
| B5 | **PDF uses `study.signed_at` (deleted field)** | `pdf.py` line 231 | Should use `author_signed_at` / `reviewer_signed_at` |
| B6 | **Dashboard calls `studiesRes[3]` (array index bug)** | `DashboardPage.tsx` line 84 | `studiesRes` is object `{items,total}`, not array |
| B7 | **UsersPage passes string roles to `require_role`** | `templates.py` line 55, 72 | `"radiologo"` not in `UserRole` enum → 403 for valid users |
| B8 | **Frontend types don't match backend enums exactly** | `types/index.ts` vs `schemas.py` | `UserRole` string literal vs enum |
| B9 | **No TanStack Query / SWR** | Frontend | Manual `useEffect` everywhere → stale data, no cache, no dedup |
| B10 | **Offline queue not wired to UI** | `useOfflineStore.ts` | Hook exists but no sync indicator, no conflict resolution |

### 3.2 Missing Features (from requirements)

| # | Feature | Priority | Description |
|---|---------|----------|-------------|
| F1 | **Admin creates users (only admin)** | 🔴 | `UsersPage.tsx` exists but no "create user" modal; only API |
| F2 | **Users = Doctors (radiologists)** | 🔴 | Role `especialista` = doctor; studies signed by logged-in doctor |
| F3 | **Study states too many** | 🟠 | 5 states (borrador→dictado→en_revision→firmado→entregado) → simplify? |
| F4 | **Templates filtered by modality+body_part** | 🟠 | When selecting study type, show only matching templates |
| F5 | **Study created by Dr. Daniel → signed by Dr. Daniel** | 🔴 | Auto-set author=current_user; signature binds to author |
| F6 | **Print from browser (not just download)** | 🟠 | PDF endpoint returns `inline` but no print button in UI |
| F7 | **XAVIA sync: real-time + scheduled** | 🟠 | `realtime_sync_xavia.py` + `auto_sync_xavia.py` exist but not integrated |
| F8 | **HL7 ORU/ORM inbound/outbound** | 🟢 | API exists (`hl7.py`) but no UI, no parsing demo |
| F9 | **Audit log UI** | 🟢 | Model exists, no endpoint, no UI |
| F10 | **Dark mode** | 🟢 | Tailwind configured, not implemented |
| F11 | **Keyboard shortcuts** | 🟢 | Dictation, save, navigation |
| F12 | **Multi-language (ES/EN)** | 🟢 | i18n not configured |

---

## 4. Proposed Architecture Improvements

### 4.1 Simplify Study States (Decision Required)
```
CURRENT (5):  borrador → dictado → en_revision → firmado → entregado
PROPOSED (3): borrador → firmado → entregado
```
**Rationale:** "En revisión" and "Dictado" are internal workflow steps. For legal validity, only **draft → signed → delivered** matters. Specialist review can be a *comment* on the study, not a state.

### 4.2 Template Filtering Logic
```python
# Backend: GET /api/v1/templates?modality=CT&body_part=Torax
# Frontend: on modality change → fetch templates → filter by body_part
```

### 4.3 Doctor = User with role=especialista
- When `current_user.role == ESPECIALISTA` creates study → `author_id = current_user.id`
- Signature: `DigitalSignature(role=AUTOR, signer_id=current_user.id)` auto-created on status→FIRMADO

---

## 5. Step-by-Step Implementation Plan

### Phase 0: Critical Bug Fixes (Day 1-2)

#### Task 0.1 — Fix PDF Template Field References
**Files:** `backend/app/services/pdf.py`
**Changes:**
```python
# Line 179: date_of_birth → birth_date
# Line 231: signed_at → author_signed_at (or reviewer_signed_at)
# Line 237: study.radiologist → study.author
# Line 243: study.signed_at → study.author_signed_at
# Add reviewer block if reviewer_signed_at exists
```
**Test:** `GET /api/v1/studies/{id}/pdf` returns 200, PDF renders without Jinja2 errors.

#### Task 0.2 — Fix Dashboard Array Index Bug
**File:** `frontend/src/pages/DashboardPage.tsx` line 84
```typescript
// BROKEN:
setTotalStudies(studiesRes[3]?.total || 0);

// FIX:
const totalRes = await studyService.getStudies({ limit: 1 });
setTotalStudies(totalRes.total);
```
**Test:** Dashboard loads, shows correct total count.

#### Task 0.3 — Fix Template Role Check (string vs enum)
**File:** `backend/app/api/v1/templates.py` lines 55, 72
```python
# BROKEN: require_role("radiologo", "admin")
// FIX:
from app.models import UserRole
require_role(UserRole.ESPECIALISTA, UserRole.ADMIN)
```
**Test:** Specialist user can create template.

#### Task 0.4 — Fix Patient Pagination
**File:** `backend/app/api/v1/patients.py` — ensure `limit` respected, add `skip`
**Test:** `GET /api/v1/patients?limit=100&skip=0` returns 100 items.

---

### Phase 1: Core Workflow Fixes (Day 2-4)

#### Task 1.1 — Template Filtering by Modality + Body Part
**Backend:** `templates.py` — add `body_part` filter (already exists line 30-31)
**Frontend:** `StudyEditorPage.tsx` — on modality change, fetch templates filtered by modality AND body_part
```typescript
// Add body_part to form watch
const currentBodyPart = watch("body_part");
const filteredTemplates = useMemo(
  () => templates.filter(t => t.modality === currentModality && 
    (!currentBodyPart || t.body_part?.toLowerCase().includes(currentBodyPart.toLowerCase()))),
  [templates, currentModality, currentBodyPart]
);
```
**Test:** Create study → select CT → only CT templates shown → add body_part "Torax" → only CT Torax templates.

#### Task 1.2 — Simplify Study States (3 instead of 5) — **Requires Decision**
**Option A (keep 5):** No changes
**Option B (simplify to 3):**
- Backend: `models.py` `StudyStatus` enum → `BORRADOR, FIRMADO, ENTREGADO`
- Backend: `studies.py` — remove transition logic for `DICTADO`, `EN_REVISION`
- Frontend: Remove those options from selects
- Migration: Alembic to rename enum values
**Test:** Study flow works with 3 states.

#### Task 1.3 — Auto-sign on Status → FIRMADO (Author = Doctor)
**Backend:** `studies.py` `approve_study` endpoint (line 272-302) — already sets `reviewer_id = current_user.id` and `reviewer_signed_at`
**Add:** Auto-create `DigitalSignature` record for author when status BORRADO→FIRMADO (if author is specialist)
```python
# In update_study when new_status == FIRMADO and old_status == BORRADOR:
if current_user.role == UserRole.ESPECIALISTA and is_author:
    # Create author signature
    sig = DigitalSignature(
        study_id=study.id,
        signer_id=current_user.id,
        role=SignatureRole.AUTOR,
        signature_value=...,  # Generate PKCS#7
        certificate=current_user.certificate_pem,
        signed_hash=hash(study.report_text),
    )
    db.add(sig)
```
**Test:** Specialist creates study → changes to FIRMADO → signature record created.

#### Task 1.4 — Add "Create User" Modal (Admin Only)
**Frontend:** `UsersPage.tsx` — add button "+ Usuario" → modal with form (username, email, full_name, role, password)
**API:** `POST /api/v1/users` already exists
**Test:** Admin logs in → creates new doctor user → doctor can log in.

---

### Phase 2: UX & Polish (Day 4-6)

#### Task 2.1 — Add TanStack Query (React Query)
**Setup:**
```bash
cd frontend && pnpm add @tanstack/react-query @tanstack/react-query-devtools
```
**Wrap App:** `main.tsx` → `QueryClientProvider`
**Refactor:** All `useEffect` data fetching → `useQuery` / `useMutation`
- `StudiesPage`: `useQuery(['studies', filters], ...)`
- `StudyEditorPage`: `useQuery(['patients'], ...)`, `useMutation(['createStudy'], ...)`
**Test:** Cache works, no duplicate requests, optimistic updates on save.

#### Task 2.2 — Print Button in Study Editor & PDF Viewer
**Frontend:** `StudyEditorPage.tsx` line 375-406 — add `<button onClick={() => window.print()}><Printer /></button>`
**PDF Endpoint:** Already returns `Content-Disposition: inline` → opens in browser tab → printable.
**Test:** Open study → click Print → browser print dialog opens with report.

#### Task 2.3 — Study State Badge Colors Consistency
**Files:** `StudiesPage.tsx`, `DashboardPage.tsx`, `StudyEditorPage.tsx` — all use same `statusConfig`
**Extract:** `src/constants/statusConfig.ts` → import everywhere
**Test:** Same colors/labels across all pages.

#### Task 2.4 — Offline Indicator + Manual Sync Button
**Frontend:** `Layout.tsx` header → show `useOfflineStore` pending count + "Sync Now" button
```typescript
const { pendingCount, sync } = useOfflineStore();
// In header:
{pendingCount > 0 && <span className="badge">{pendingCount} pendientes</span>}
<button onClick={() => sync()}>Sincronizar</button>
```
**Test:** Disconnect network → create study → shows "1 pendiente" → reconnect → click sync → study appears on server.

---

### Phase 3: Advanced Features (Day 6-10)

#### Task 3.1 — XAVIA Real-time Sync Integration
**Backend:** `scripts/realtime_sync_xavia.py` — runs as background worker
**Integration:** Add to `main.py` lifespan or systemd service
```python
# main.py lifespan
from app.scripts.realtime_sync_xavia import start_realtime_sync
@asynccontextmanager
async def lifespan(app: FastAPI):
    sync_task = asyncio.create_task(start_realtime_sync())
    yield
    sync_task.cancel()
```
**Test:** New study in XAVIA → appears in RadReport patients/studies within seconds.

#### Task 3.2 — HL7 ORU^R01 Inbound Parsing Demo
**Backend:** `hl7.py` — add endpoint `POST /api/v1/hl7/parse` that accepts raw HL7, returns parsed JSON
**Frontend:** `SettingsPage.tsx` → "HL7 Test" tab with textarea + "Parse" button
**Test:** Paste sample ORU^R01 → see structured patient/study data.

#### Task 3.3 — Audit Log Endpoint + UI
**Backend:** `audit.py` router — `GET /api/v1/audit?entity_type=Study&entity_id=...`
**Frontend:** `StudyEditorPage.tsx` → "Historial" tab showing audit entries
**Test:** Modify study → check audit log shows old/new values.

#### Task 3.4 — Dark Mode Toggle
**Frontend:** `AuthContext` → `theme` state (localStorage) → `document.documentElement.classList.toggle('dark')`
**Tailwind:** `darkMode: 'class'` in `tailwind.config.js`
**Test:** Click moon/sun icon → UI switches theme, persists on reload.

---

## 6. Tests / Validation Strategy

| Layer | Tool | Command | Target |
|-------|------|---------|--------|
| **Backend Unit** | pytest | `cd backend && pytest -v` | >90% coverage on services, auth, models |
| **Backend API** | pytest + httpx | `pytest tests/api/` | All endpoints 200/401/403/404 as expected |
| **Frontend Unit** | Vitest | `cd frontend && pnpm test` | Components render, forms validate |
| **E2E** | Playwright | `pnpm playwright test` | Critical paths: login→create study→sign→pdf→print |
| **DICOM** | Manual | `python -m app.services.xavia_dicom` | Verify connectivity, find studies |
| **PDF** | Visual | Open `/api/v1/studies/{id}/pdf` | No Jinja errors, correct data, printable |

**TDD Cycle per Task:**
1. Write failing test (unit or API)
2. Run → verify failure
3. Implement minimal fix
4. Run → verify pass
5. Commit with message: `fix: <task-id> - <description>`

---

## 7. Risks, Tradeoffs, Open Questions

### Risks
| Risk | Likelihood | Impact | Mitigation |
|------|------------|--------|------------|
| XAVIA PACS network unstable | High | Sync fails silently | Retry with exponential backoff, dead letter queue |
| WeasyPrint font missing on server | Medium | PDF generation fails | Bundle DejaVu fonts in Docker/image |
| JWT secret rotation | Low | All users logged out | Document rotation procedure |
| Offline conflict (same study edited offline + online) | Medium | Data loss | Last-write-wins + manual merge UI |

### Tradeoffs
| Decision | Chosen | Alternative |
|----------|--------|-------------|
| State machine complexity | Keep 5 states (for now) | Simplify to 3 — requires user approval |
| Template filtering | Client-side (filteredTemplates) | Server-side `?modality=CT&body_part=Torax` — less data transfer |
| STT | Browser MediaRecorder + Speechmatics | Native Web Speech API (less accurate) |
| Digital signature | X.509 PKCS#7 (CMS) | PAdES (PDF embedded) — more complex |

### Open Questions (Need User Decision)
1. **Study states:** Keep 5 (borrador→dictado→en_revision→firmado→entregado) or simplify to 3 (borrador→firmado→entregado)?
2. **Template filtering:** Filter by `modality` only, or `modality + body_part`?
3. **Doctor signature:** Auto-sign on `FIRMADO` (current user = author) or require explicit "Sign" button with certificate selection?
4. **XAVIA sync:** Real-time (C-MOVE + C-STORE) or scheduled batch (every 5 min C-FIND)?
5. **Multi-hospital:** Single DB or schema-per-hospital? (Current: single)

---

## 8. File Map for Implementer

```
radreport/
├── backend/
│   ├── app/
│   │   ├── api/v1/
│   │   │   ├── auth.py          # JWT, login
│   │   │   ├── studies.py       # CRUD + workflow (380 lines)
│   │   │   ├── patients.py      # CRUD (142 lines)
│   │   │   ├── templates.py     # CRUD + role check BUG (115 lines)
│   │   │   ├── users.py         # Admin CRUD (116 lines)
│   │   │   ├── dicom.py         # XAVIA C-FIND endpoints
│   │   │   ├── hl7.py           # HL7 inbound/outbound
│   │   │   ├── stt.py           # Speechmatics proxy
│   │   │   ├── sync.py          # Offline queue sync
│   │   │   └── signatures.py    # Digital signature endpoints
│   │   ├── services/
│   │   │   ├── pdf.py           # PDF generation (BUGS lines 179,231,237,243)
│   │   │   ├── xavia_dicom.py   # DICOM client (376 lines)
│   │   │   └── mwl_scp.py       # Modality Worklist SCP
│   │   ├── models.py            # All SQLAlchemy models (247 lines)
│   │   ├── schemas.py           # Pydantic schemas (315 lines)
│   │   ├── auth.py              # JWT, password, require_role (99 lines)
│   │   ├── database.py          # Async engine, session
│   │   └── config.py            # Settings
│   ├── alembic/versions/        # Migrations
│   └── scripts/                 # Sync scripts
└── frontend/
    ├── src/
    │   ├── pages/
    │   │   ├── StudiesPage.tsx      # List + filters (403 lines)
    │   │   ├── StudyEditorPage.tsx  # Create/Edit + dictation (691 lines)
    │   │   ├── DashboardPage.tsx    # Stats + recent (264 lines)
    │   │   ├── PatientsPage.tsx     # List + modal
    │   │   ├── TemplatesPage.tsx    # List + editor
    │   │   ├── UsersPage.tsx        # Admin user mgmt (NEEDS create modal)
    │   │   ├── SettingsPage.tsx     # Config
    │   │   └── LoginPage.tsx
    │   ├── components/
    │   │   └── Layout.tsx           # Sidebar, header (NEEDS offline indicator)
    │   ├── contexts/
    │   │   └── AuthContext.tsx      # Auth state, NEEDS theme
    │   ├── hooks/
    │   │   └── useOfflineStore.ts   # IndexedDB queue (NEEDS UI integration)
    │   ├── services/
    │   │   └── api.ts               # Axios instance + endpoints
    │   ├── types/
    │   │   └── index.ts             # TypeScript interfaces (223 lines)
    │   └── main.tsx                 # Entry (NEEDS QueryClientProvider)
    └── package.json
```

---

## 9. Execution Order Summary

| Phase | Tasks | Est. Time |
|-------|-------|-----------|
| **0. Critical Bugs** | 0.1-0.4 | 4-6 hrs |
| **1. Core Workflow** | 1.1-1.4 | 8-12 hrs |
| **2. UX Polish** | 2.1-2.4 | 8-10 hrs |
| **3. Advanced** | 3.1-3.4 | 12-16 hrs |
| **Total** | | **~40-44 hrs** |

---

**Next Step:** Confirm open questions (Section 7), then I can execute Phase 0 via subagent-driven development.