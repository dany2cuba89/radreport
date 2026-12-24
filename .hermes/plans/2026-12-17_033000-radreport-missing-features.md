# Plan: RadReport - Missing Features & Improvements

**Date:** 2026-12-17
**Goal:** Document all missing features and improvements needed to make RadReport a complete, production-ready RIS/PACS reporting system.

---

## Current State Summary

**✅ Fully Working (253 tests passing):**
- Study workflow: borrador → dictado → en_revision → firmado → entregado
- Patient management (CRUD, search, MPI with MRN/CI)
- Template system (structured sections by modality)
- Auth/JWT with 4 roles (admin, especialista, residente, tecnico)
- License system (generation CLI, import UI, renewal, hardware binding)
- DICOM: XAVIA/IMEDIG C-FIND SCU, MWL SCP, unified service
- HL7: MLLP listener, inbound/outbound ORM/ORU
- Offline-first PWA (service worker, IndexedDB, sync queue)
- PDF generation (watermarked for non-signed, download only for firmado/entregado)
- Audit logging with hash chain tamper evidence
- System config management (XAVIA, IMEDIG, HL7, DICOM, general)
- Settings UI (profile, security, license, servers, users)
- Dashboard with stats cards
- Study editor with template sections

---

## Missing Features by Priority

### 🔴 HIGH PRIORITY - Critical for Production Use

#### 1. PACS/DICOM Search & Sync UI (Frontend)
**Files to create/modify:**
- `frontend/src/pages/PacsPage.tsx` (NEW)
- `frontend/src/services/api.ts` (add PACS service methods)
- `frontend/src/App.tsx` (add route)
- `frontend/src/components/Layout.tsx` (add nav link)

**Backend endpoints already exist:**
- `POST /api/v1/dicom/pacs/studies` - search all PACS
- `POST /api/v1/dicom/pacs/patients` - search all PACS
- `POST /api/v1/dicom/pacs/sync` - sync from PACS (admin)
- `GET /api/v1/dicom/mwl/status` - MWL status

**UI Requirements:**
- Search form: patient name, MRN, date range, modality, study instance UID
- Results table with: accession #, patient, modality, description, date, source PACS
- "Sync to RadReport" button per study (creates patient + study in BORRADOR)
- MWL status indicator (running/stopped)
- Admin: start/stop MWL, configure AE titles

#### 2. HL7 Monitor UI (Frontend)
**Files to create/modify:**
- `frontend/src/pages/Hl7Page.tsx` (NEW)
- `frontend/src/services/api.ts` (add HL7 service methods)
- `frontend/src/App.tsx` (add route)
- `frontend/src/components/Layout.tsx` (add nav link)

**Backend endpoints already exist:**
- `GET /api/v1/hl7` - list messages
- `POST /api/v1/hl7/parse` - parse message
- `POST /api/v1/hl7/inbound` - receive (auto-handled)

**UI Requirements:**
- Message log table: timestamp, type (ORM/ORU/ADT), status, patient, source
- Filter by date, type, status
- View raw HL7 message (modal)
- View parsed JSON (modal)
- MLLP listener status indicator
- Resend failed messages button

#### 3. Study Editor - Missing Actions
**File:** `frontend/src/pages/StudyEditorPage.tsx`

**Add to toolbar (top right):**
- **Print button** → opens `/api/v1/studies/{id}/pdf` inline
- **Download PDF** → only enabled for firmado/entregado (shows tooltip if disabled)
- **Duplicate study** → creates new study with same patient/template, clears report_text
- **Assign to me** → sets author_id = current_user
- **Request review** → POST `/api/v1/studies/{id}/request-review` (only for dictado)
- **Approve** → POST `/api/v1/studies/{id}/approve` (only for en_revision, especialista+)
- **Return to author** → POST `/api/v1/studies/{id}/return` (only for en_revision, especialista+)

#### 4. Create Study from MWL Worklist
**Files:**
- `frontend/src/pages/PacsPage.tsx` (add "Create Study" button per worklist item)
- `frontend/src/pages/StudyEditorPage.tsx` (pre-fill from MWL data)

**Flow:**
1. User searches MWL (via PACS page or dedicated MWL page)
2. Clicks "Create Study" on a worklist item
3. Opens StudyEditor pre-filled with:
   - patient (from MWL patient_id → find/create Patient)
   - accession_number (from MWL)
   - study_instance_uid (from MWL)
   - modality (from MWL)
   - study_description (from MWL)
   - referring_physician (from MWL)
   - study_date/time (from MWL)
4. User fills report, saves as BORRADOR

#### 5. Audit Log Viewer (Frontend)
**Files to create/modify:**
- `frontend/src/pages/AuditPage.tsx` (NEW)
- `frontend/src/services/api.ts` (add audit service methods)
- `frontend/src/App.tsx` (add route)
- `frontend/src/components/Layout.tsx` (add nav link - admin only)

**Backend endpoints already exist:**
- `GET /api/v1/audit` - list with filters
- `GET /api/v1/audit/stats` - statistics
- `GET /api/v1/audit/entity/{type}/{id}` - entity-specific logs

**UI Requirements:**
- Filter panel: date range, entity type, entity ID, action, user
- Table: timestamp, user, entity, action, IP
- "View details" modal: old_values vs new_values diff
- Export to CSV button

---

### 🟡 MEDIUM PRIORITY - Important for Usability

#### 6. Dark Mode Implementation
**Files:**
- `frontend/src/contexts/ThemeContext.tsx` (NEW)
- `frontend/src/main.tsx` (wrap with ThemeProvider)
- `frontend/src/pages/SettingsPage.tsx` (connect radio buttons to context)
- `frontend/tailwind.config.js` (add `darkMode: 'class'`)

**Implementation:**
```typescript
// ThemeContext.tsx
createContext<{ theme: 'light' | 'dark' | 'system'; toggleTheme: () => void }>
// Persist to localStorage, apply 'dark' class to <html>
```

#### 7. Study Assignment / Worklist per User
**Backend:** Add `assignee_id` to Study model (optional, separate from author/reviewer)
**Frontend:** 
- Dashboard: "Mis estudios asignados" filter
- Study list: assign dropdown (especialista/residente)
- Notifications when assigned

#### 8. Batch Operations (Study List)
**File:** `frontend/src/pages/StudiesPage.tsx`

**Add to toolbar:**
- Checkbox column (select multiple)
- Bulk actions dropdown:
  - "Cambiar estado a..." (with validation)
  - "Asignar a usuario..."
  - "Exportar seleccionados" (CSV)
  - "Eliminar seleccionados" (admin only)

#### 9. Notification System (Real Implementation)
**Backend:** Add WebSocket/SSE endpoint for real-time notifications
**Frontend:** 
- `frontend/src/hooks/useNotifications.ts` (NEW)
- Bell icon in header with badge count
- Dropdown with: study assigned, review requested, sync completed, license expiring
- Settings: enable/disable per type (already has UI checkboxes)

#### 10. Export/Import Offline Data (Real Implementation)
**File:** `frontend/src/pages/SettingsPage.tsx` (preferences tab)

**Implement:**
- `exportLocalData()` → downloads JSON of IndexedDB (studies, patients, templates, queue)
- `importLocalData(file)` → restores IndexedDB, triggers re-sync
- `clearLocalData()` → clears IndexedDB, shows confirmation

---

### 🟢 LOW PRIORITY - Nice to Have

#### 11. Session Management UI
**Backend:** Add token blacklist / refresh token rotation tracking
**Frontend:** Settings → Security → "Sesiones Activas" table with: device, IP, last activity, "Revoke" button

#### 12. Study Cloning / Follow-up Creation
**File:** `frontend/src/pages/StudyEditorPage.tsx`
- "Crear seguimiento" button → new study with same patient, pre-fills "Estudio de seguimiento de [accession]"

#### 13. Report Templates by Modality (Sample Data)
**Backend:** Seed default templates on first run (CT chest, MR brain, US abdomen, etc.)
**File:** `backend/app/services/license.py` → add `seed_default_templates()` called from `init_system_configs()`

#### 14. Printing from Study Editor
**File:** `frontend/src/pages/StudyEditorPage.tsx`
- Print button → `window.open('/api/v1/studies/{id}/pdf', '_blank')` → `window.print()`

#### 15. Keyboard Shortcuts
**File:** `frontend/src/hooks/useKeyboardShortcuts.ts` (NEW)
- `Ctrl+S` → save study
- `Ctrl+Enter` → save and request review
- `Escape` → close modals
- `Alt+1/2/3/4` → switch tabs (profile, security, preferences, system)

#### 16. Study Search in Editor (Patient Lookup)
**File:** `frontend/src/pages/StudyEditorPage.tsx`
- When creating new study: patient search modal with MRN/CI/name search
- Shows patient's recent studies to avoid duplicates

#### 17. Dashboard Enhancements
**File:** `frontend/src/pages/DashboardPage.tsx`
- Date range filter for stats cards
- "Estudios por modalidad" chart (simple bar chart)
- "Carga de trabajo" (studies per user)
- Quick actions: "Nuevo estudio", "Buscar en PACS", "Ver cola offline"

#### 18. Mobile/Responsive Improvements
- Study list: horizontal scroll with sticky first column
- Editor: collapsible sidebar for template sections
- Touch-friendly buttons (min 44px)

---

## Technical Debt / Code Quality

#### 19. Replace `datetime.utcnow()` with `datetime.now(timezone.utc)`
**Files (already partially done):**
- `backend/app/services/license.py` ✅
- `backend/app/auth.py` ✅
- `backend/scripts/generate_license.py` ✅
- **Still need:** Check all model defaults, alembic migrations

#### 20. Add Database Indexes for Common Queries
**File:** `backend/alembic/versions/new_migration.py` (NEW)
- `studies(author_id, status)` - dashboard my_studies
- `studies(patient_id, study_date)` - patient view
- `hl7_messages(received_at, direction)` - HL7 log
- `offline_queue(user_id, status, created_at)` - sync

#### 21. Structured Logging with Correlation IDs
**File:** `backend/app/observability/logging.py`
- Add request ID middleware
- Include user_id, study_id in log context

#### 22. API Versioning Strategy
- Current: `/api/v1/`
- Plan: Add `/api/v2/` for breaking changes, deprecate v1 after 6 months

#### 23. OpenAPI/Swagger Documentation
**File:** `backend/app/main.py`
- Add tags, descriptions, examples to all endpoints
- Enable `/docs` and `/redoc` in production (behind auth)

---

## Testing Gaps

#### 24. E2E Tests (Playwright)
**Files:** `frontend/e2e/` (NEW)
- Login → create patient → create study → dictate → request review → approve → download PDF
- Offline: create study offline → go online → verify sync
- PACS sync: mock PACS → search → sync → verify study created
- License: import valid/invalid/expired license

#### 25. Load Testing
- Concurrent users (target: 50+)
- PACS sync with 5000 studies
- HL7 message burst (100 msg/sec)

#### 26. Security Testing
- SQL injection attempts on search endpoints
- JWT tampering
- Path traversal on file uploads (if any)
- CORS misconfiguration

---

## Deployment / DevOps

#### 27. Docker Compose for Production
**File:** `docker-compose.prod.yml` (NEW)
```yaml
services:
  postgres: ...
  redis: ...
  backend: ...
  frontend: nginx serving static files
  mwl-scp: separate container (port 104)
  hl7-mllp: separate container (port 2575)
```

#### 28. Health Checks for All Services
- Backend: `/health` (already exists)
- MWL SCP: C-ECHO verification
- HL7 MLLP: TCP port check
- DICOM: C-ECHO to PACS

#### 29. Backup/Restore Scripts
- `scripts/backup_db.sh` (pg_dump)
- `scripts/restore_db.sh`
- `scripts/backup_uploads.sh` (if DICOM storage added)

#### 30. Monitoring/Alerting
- Prometheus metrics endpoint (`/metrics`)
- Grafana dashboards: studies/day, sync latency, license expiry, error rate

---

## Validation Checklist

For each feature implemented:
- [ ] Unit test written (pytest for backend, vitest for frontend)
- [ ] Integration test written
- [ ] Manual test verified
- [ ] Added to OpenAPI docs
- [ ] Migration created (if DB change)
- [ ] Updated CHANGELOG.md
- [ ] Code reviewed

---

## Open Questions

1. **DICOM Storage SCP** - Should RadReport receive/store DICOM images? (Currently only MWL SCP)
2. **MINSAP Reports** - Cuba-specific statistical reports? (Module `minseap` in license)
3. **Voice Dictation** - Integrate Vosk/Whisper for speech-to-text in editor?
4. **AI-assisted Reporting** - Auto-generate findings from structured data?
5. **Multi-hospital/tenant** - Single install serving multiple hospitals?
6. **FHIR Support** - Export studies as FHIR DiagnosticReport?

---

## Estimated Effort

| Priority | Features | Est. Days |
|----------|----------|-----------|
| 🔴 High | 1-5 | 15-20 |
| 🟡 Medium | 6-10 | 10-15 |
| 🟢 Low | 11-18 | 15-25 |
| Tech Debt | 19-23 | 5-10 |
| Testing | 24-26 | 10-15 |
| DevOps | 27-30 | 5-10 |
| **Total** | **30** | **60-95 days** |

---

## Next Steps

1. **Immediate:** Implement PACS Search UI (#1) and HL7 Monitor UI (#2) - highest clinical value
2. **Week 1:** Study Editor actions (#3) and MWL → Study creation (#4)
3. **Week 2:** Audit Log Viewer (#5) and Dark Mode (#6)
4. **Ongoing:** Technical debt, testing, DevOps in parallel