# RadReport — Sistema de Reporting Radiológico

> **Offline-first · HL7/DICOM Ready · Firma Digital X.509 (ONAT) · PWA**

Sistema de reporting radiológico estructurado para hospitales, diseñado para integrarse con PACS existentes (XAVIA, Carestream, Sectra, Agfa) y reemplazar el dictado manual en Word por un flujo moderno con plantillas RADLEX/BI-RADS, dictado por voz offline, firma digital legal y exportación HL7 ORU/MDM + MINSAP.

---

## 🎯 Problema que Resuelve

| Flujo Actual (Hospital Arnaldo Milián Castro) | Con RadReport |
|-----------------------------------------------|---------------|
| 3 visores DICOM redundantes (XAVIA PACSStation, eFilm, RadiAnt) | Visor web unificado + DICOM web |
| 100+ plantillas `.doc` sueltas por anatomía (TAC/RX/RMN) | Plantillas estructuradas versionadas (RADLEX/BI-RADS) |
| Dictado manual copiando/pegando en Word | **Dictado por voz offline** (Vosk) → texto estructurado |
| Firma: imprimir → firmar papel → escanear | **Firma digital X.509** (cumple ONAT Res. 190/2019) |
| Entrega: carpeta compartida / acceso directo | **HL7 ORU^R01 / MDM^T02** + DICOM SR |
| Estadística: conteo manual en Excel | **Generador MINSAP automático** (XML/CSV/PDF) |
| Sin conexión → trabajo detenido | **PWA Offline-first** (Service Workers + IndexedDB) |

---

## 🏗️ Arquitectura

```
┌─────────────────────────────────────────────────────────────────┐
│                        RADREPORT CORE                              │
│  PostgreSQL │ FastAPI │ React PWA │ HL7/FHIR Bus │ Auditoría     │
│  Offline-first (SW + IndexedDB) │ Sync diferida                │
└────────────────────────────────┬────────────────────────────────┘
                                 │
        ┌────────────────────────┼────────────────────────┐
        ▼                        ▼                        ▼
┌───────────────┐        ┌───────────────┐        ┌───────────────┐
│ EmpreX UTI    │        │ EmpreX Lab    │        │ EmpreX RadRep │
│ (Dashboard)   │        │ (LIS Unif.)   │        │ (Reporting)   │
└───────────────┘        └───────────────┘        └───────────────┘
        │                        │                        │
        └────────────────────────┼────────────────────────┘
                                 ▼
                    ┌───────────────────────┐
                    │ Deploy: Docker Compose │
                    │ en VM Debian aislada   │
                    │ (sin internet requerida)│
                    └───────────────────────┘
```

**Cada módulo se vende INDEPENDIENTEMENTE desde mes 4.**

---

## 🚀 Stack Tecnológico

| Capa | Tecnología |
|------|------------|
| **Backend** | FastAPI 0.115 + SQLAlchemy 2.0 + PostgreSQL 16 + AsyncPG |
| **Frontend** | React 18 + TypeScript + Vite + Tailwind CSS + Zustand |
| **Offline** | Service Workers (Workbox) + IndexedDB + Background Sync |
| **HL7** | hl7apy (parser/generador) + MLLP listener puerto 2575 |
| **DICOM** | pynetdicom (SCP/SCU) + pydicom — Worklist SCP puerto 104 |
| **STT** | Vosk (modelo español offline) — sin nube |
| **Firma** | cryptography (X.509 PKCS#7) + TSA timestamp |
| **PDF/Doc** | python-docx + reportlab + weasyprint |
| **Auth** | JWT + bcrypt + RBAC (radiologo/residente/tecnico/admin) |
| **Deploy** | Docker Compose (backend + frontend + postgres + redis) |

---

## 📦 Estructura del Proyecto

```
radreport/
├── backend/                    # FastAPI API
│   ├── app/
│   │   ├── api/v1/            # Endpoints REST
│   │   │   ├── auth.py        # Login/JWT
│   │   │   ├── users.py       # Usuarios/RBAC
│   │   │   ├── patients.py    # MPI Pacientes
│   │   │   ├── studies.py     # Estudios/Worklist
│   │   │   ├── templates.py   # Plantillas RADLEX/BI-RADS
│   │   │   ├── signatures.py  # Firma digital X.509
│   │   │   ├── hl7.py         # MLLP listener + ORU/MDM
│   │   │   ├── stt.py         # Vosk STT offline
│   │   │   └── sync.py        # Offline sync queue
│   │   ├── models.py          # SQLAlchemy models
│   │   ├── schemas.py         # Pydantic schemas
│   │   ├── database.py        # Async engine/session
│   │   ├── auth.py            # JWT/bcrypt
│   │   ├── config.py          # Settings (pydantic-settings)
│   │   └── main.py            # FastAPI app + lifespan
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/                   # React PWA
│   ├── src/
│   │   ├── components/        # Layout, UI components
│   │   ├── pages/             # Login, Dashboard, Studies, Editor, Patients, Templates, Settings
│   │   ├── contexts/          # AuthContext
│   │   ├── hooks/             # useOfflineStore
│   │   ├── services/          # API client (axios)
│   │   ├── types/             # TypeScript interfaces
│   │   ├── App.tsx            # Routes + AuthProvider
│   │   └── main.tsx           # Entry point
│   ├── package.json
│   ├── vite.config.ts
│   ├── tailwind.config.js
│   └── Dockerfile
├── docker-compose.yml          # Orquestación completa
└── README.md
```

---

## 🛠️ Instalación y Desarrollo

### Requisitos
- Node.js 20+ / pnpm
- Python 3.12+
- PostgreSQL 16 + Redis 7 (o Docker)
- Modelo Vosk español: `vosk-model-es-0.42` en `/opt/vosk-model-es-0.42`

### Backend
```bash
cd backend
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env  # Editar DATABASE_URL, SECRET_KEY, etc.
alembic upgrade head
uvicorn app.main:app --reload --port 8000
```

### Frontend
```bash
cd frontend
pnpm install
pnpm dev  # http://localhost:3000 (proxy a :8000/api/v1)
```

### Docker (Producción)
```bash
docker compose up -d --build
# Backend: http://localhost:8000
# Frontend: http://localhost:3000
# HL7 MLLP: localhost:2575
# DICOM: localhost:11112
```

---

## 🔌 Integraciones Hospitalarias

### 1. HL7 Worklist (XAVIA / HIS)
```bash
# Captura real en IMGSERVER (172.16.1.10)
tcpdump -i eth0 -w /tmp/hl7_xavia.pcap port 2575 or port 5000 -s 0 -c 5000
```
RadReport expone **MLLP listener en puerto 2575** y genera ACK automático.
- Inbound: ORM^O01 (worklist), ADT^A01/A08 (pacientes), ORU^R01 (resultados)
- Outbound: ORU^R01 (informe firmado), MDM^T02 (documento clínico)

### 2. DICOM Worklist / Storage
- **Worklist SCP** (puerto 104): RadReport responde consultas C-FIND de modalidades (CT/MR/US)
- **Storage SCP** (puerto 11112): Recibe imágenes DICOM si se requiere
- Config: `DICOM_WORKLIST_SCP_AE=XAVIA`, `DICOM_WORKLIST_SCP_HOST=172.16.1.10`

### 3. Base de Datos Legada
Conexión directa a BD de HIS/LIS/PACS para sincronizar MPI (pacientes) y worklist (estudios).

---

## 🎙️ Dictado por Voz (Offline)

```bash
# Descargar modelo Vosk español (~1.2 GB)
wget https://alphacephei.com/vosk/models/vosk-model-es-0.42.zip
unzip vosk-model-es-0.42.zip -d /opt/
```

- Requiere audio **WAV 16kHz mono 16-bit**
- Frontend graba desde micrófono → Web Audio API → base64 → `/api/v1/stt/transcribe`
- Backend usa `vosk.Model` + `KaldiRecognizer` (sin GPU, CPU only)
- Precisión ~90% en terminología radiológica española

---

## ✍️ Firma Digital (ONAT Res. 190/2019)

1. Usuario sube certificado `.pfx/.p12` + contraseña en **Configuración > Firma Digital**
2. Al firmar informe:
   - Cliente calcula SHA-256 del reporte final
   - Envía hash + certificado al backend
   - Backend firma con clave privada → PKCS#7 detached signature
   - Opcional: **Timestamp Authority (TSA)** para no repudio temporal
3. Verificación: cualquier tercero valida certificado + hash + timestamp

---

## 📱 PWA Offline-First

- **Service Worker** (Workbox) cachea: shell, assets, API GET críticas
- **IndexedDB** (idb) cola: `create_study`, `update_report`, `sign`, `create_patient`
- **Background Sync** al recuperar conexión → `/api/v1/sync`
- Indicador visual: 🟢 Online / 🟡 Offline + badge pendientes

---

## 🧪 Testing

```bash
# Backend
cd backend
pytest -v --cov=app

# Frontend
cd frontend
pnpm test  # vitest + react-testing-library
```

---

## 📋 Roadmap MVP (6-8 semanas)

| Semana | Entregable |
|--------|------------|
| 1-2 | Auth + MPI Pacientes + CRUD Estudios + Plantillas básicas |
| 3-4 | Editor estructurado (secciones arrastrables) + Compilación a texto |
| 5 | Dictado Vosk STT + Integración en editor por sección |
| 6 | Firma digital X.509 + TSA + Validación |
| 7 | HL7 ORU^R01 out + MLLP listener in + DICOM Worklist SCP |
| 8 | PWA Offline (SW + IndexedDB + Sync) + Tests E2E + Deploy Docker |

---

## 📄 Licencia

MIT — Uso libre, comercial, modificación, distribución.

---

## 🤝 Contacto

**Daniel (Dany)** — Admin Red Hospital Arnaldo Milián Castro / Dev EmpreX ERP / CM Greys SURL
- Cuba, GMT-4
- Proxy: 192.168.1.3:3128 | DNS AD: 192.168.1.5

> *"No propongas monolito — arquitectura Kernel + módulos plugin. Cada módulo se vende independientemente desde mes 4."*