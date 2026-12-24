# RadReport

Sistema de informes radiológicos para hospitales. Desarrollado para el Hospital Arnaldo Milián Castro (Villa Clara, Cuba).

## Características principales

- **Gestión de estudios**: CRUD completo, estados (borrador/firmado/archivado), asignación a radiólogos
- **Plantillas dinámicas**: Editor con variables, secciones, firmas digitales
- **Pacientes**: Búsqueda en PACS (XAVIA/IMEDIG) vía DICOM Worklist (C-FIND)
- **Dashboard en tiempo real**: Estadísticas por estado, módulo, radiólogo
- **Modo offline-first**: IndexedDB + sincronización automática al recuperar conexión
- **Licenciamiento comercial**: RSA-PSS-SHA256, módulos por hospital, hardware binding opcional
- **Auditoría completa**: Log inmutable de todas las acciones con diff JSON
- **Notificaciones SSE**: Tiempo real para asignaciones, revisiones, aprobaciones
- **Export/Import**: Backup/restore de datos locales (JSON)
- **PWA instalable**: Service Worker, manifest, icons

## Stack tecnológico

| Capa | Tecnología |
|------|------------|
| Frontend | React 18 + TypeScript + Vite + Tailwind CSS |
| Estado | TanStack Query + Zustand (persist IndexedDB) |
| UI | Lucide React + Sonner (toasts) + React Hook Form + Zod |
| Backend | FastAPI + SQLAlchemy 2.0 (async) + PostgreSQL 16 |
| Auth | JWT (access/refresh) + bcrypt |
| Temps real | Server-Sent Events (SSE) |
| Cache/Colas | Redis 7 |
| DICOM | pynetdicom (MWL SCP + C-FIND SCU) |
| HL7 | MLLP listener (ADT/ORM/OML) |
| Licencias | RSA-PSS-SHA256 (cryptography) |
| PDF | reportlab |
| Tests | pytest + httpx (257 tests) |
| Build | Vite (obfuscation JS) + Docker Compose |

## Arquitectura

```
radreport/
├── frontend/          # React SPA (puerto 3000 dev, 80/443 prod)
├── backend/           # FastAPI (puerto 8000)
├── scripts/           # Instalación, backup, licencia, sync
├── VERSION            # Single source of truth (0.1.0)
├── docker-compose.yml # Orquestación prod
└── docs/              # Documentación
```

## Requisitos

- **Servidor**: Ubuntu 22.04+/Debian 12, 4+ GB RAM, 20+ GB disco
- **Red**: Puerto 80/443 (nginx), 8000 (API interno), 5432 (PostgreSQL), 6379 (Redis), 11112 (DICOM), 2575 (HL7)
- **Dominio**: Certificado TLS válido (Let's Encrypt o propio)
- **PACS**: Acceso de red a XAVIA (172.16.1.10:104) e IMEDIG (172.16.1.8:11112)

## Instalación rápida (producción)

```bash
# 1. Clonar y configurar
git clone <repo> /opt/radreport
cd /opt/radreport
cp .env.example .env
# Editar .env con tus valores reales

# 2. Ejecutar instalador (como root)
chmod +x scripts/install.sh
sudo ./scripts/install.sh

# 3. Verificar
curl https://tu-dominio.cu/health
```

Ver [MANUAL_ADMIN.md](MANUAL_ADMIN.md) para instalación detallada, configuración de PACS, HL7, TLS, backups, etc.

## Desarrollo local

```bash
# Backend
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# Editar .env
alembic upgrade head
uvicorn app.main:app --reload --port 8000

# Frontend (otra terminal)
cd frontend
pnpm install
pnpm run dev  # http://localhost:3000 (proxy a :8000/api)

# Tests
cd backend && pytest -v
cd frontend && pnpm run build
```

## Licenciamiento

RadReport es software comercial. Cada hospital requiere una licencia válida generada por el proveedor.

```bash
# Generar licencia (proveedor)
python scripts/generate_license.py \
  --hospital "Hospital X" \
  --code HOSPX \
  --days 365 \
  --max-users 50 \
  --modules core,hl7,dicom,pwa \
  --output license.json

# Importar en hospital (admin)
# POST /api/v1/licenses con license_key + signature + datos
# O via UI: Settings → Licencia → Importar
```

Ver [MANUAL_ADMIN.md#licenciamiento](MANUAL_ADMIN.md#licenciamiento) para detalles.

## Documentación

| Archivo | Audiencia | Contenido |
|---------|-----------|-----------|
| [README.md](README.md) | Todos | Visión general, instalación rápida, links |
| [MANUAL_USUARIO.md](MANUAL_USUARIO.md) | Radiólogos, técnicos | Uso diario: estudios, plantillas, pacientes, firmas |
| [MANUAL_ADMIN.md](MANUAL_ADMIN.md) | Admins de sistema | Instalación, config, PACS/HL7, backups, monitoreo, troubleshooting |
| [API_REFERENCE.md](API_REFERENCE.md) | Desarrolladores | Endpoints, schemas, auth, códigos de error, ejemplos |
| [CHANGELOG.md](CHANGELOG.md) | Todos | Historial de versiones |

## Comandos útiles

```bash
# Estado servicios
docker compose ps

# Logs
docker compose logs -f backend
docker compose logs -f frontend

# Backup manual
/opt/radreport/scripts/backup.sh

# Diagnóstico completo
/opt/radreport/scripts/diagnostico.sh

# Sincronizar PACS (XAVIA)
python /opt/radreport/app/backend/scripts/auto_sync_xavia.py

# Sincronizar PACS (IMEDIG)
python /opt/radreport/app/backend/scripts/auto_sync_pacs.py

# Actualizar versión
echo "0.1.1" > VERSION
# Rebuild y deploy
```

## Variables de entorno críticas (.env)

| Variable | Descripción | Requerida |
|----------|-------------|-----------|
| `SECRET_KEY` | Clave JWT (64+ chars aleatorios) | ✅ |
| `DATABASE_URL` | PostgreSQL async URL | ✅ |
| `REDIS_URL` | Redis URL | ✅ |
| `LICENSE_PRIVATE_KEY` | RSA PEM privada (prod) | ✅ |
| `LICENSE_PUBLIC_KEY` | RSA PEM pública (prod) | ✅ |
| `HL7_API_KEY_HASH` | SHA256 de API key HL7 | ✅ |
| `CORS_ALLOWED_ORIGINS` | Dominios permitidos | ✅ |
| `DEBUG` | `false` en producción | ✅ |

## Puertos y servicios

| Puerto | Servicio | Protocolo |
|--------|----------|-----------|
| 80/443 | Nginx (frontend + proxy API) | HTTP/HTTPS |
| 8000 | FastAPI (interno) | HTTP |
| 5432 | PostgreSQL | TCP |
| 6379 | Redis | TCP |
| 11112 | DICOM MWL SCP (modalidades) | DICOM |
| 104 | DICOM C-FIND SCU (XAVIA) | DICOM |
| 11112 | DICOM C-FIND SCU (IMEDIG) | DICOM |
| 2575 | HL7 MLLP Listener | TCP |

## Soporte

- **Desarrollo**: Daniel (Admin Red Hospital / Dev EmpreX)
- **Comercial**: Greys SURL (café/chocolate/tabaco, La Habana)
- **Issues**: GitHub Issues del repositorio

## Licencia

Software propietario. Todos los derechos reservados.
Uso autorizado solo bajo licencia comercial válida.