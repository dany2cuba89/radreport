# Manual de Administración — RadReport

Guía completa para administradores de sistema del hospital.

---

## 1. Panel de Administración

**Acceso**: Menú lateral → **Configuración** → pestañas (solo rol `admin`)

### Pestañas disponibles
| Pestaña | Contenido |
|---------|-----------|
| **Perfil** | Tus datos, cambiar contraseña, tema |
| **Usuarios** | CRUD usuarios, roles, activación |
| **Licencia** | Estado, renovación, límites, módulos |
| **Servidores** | XAVIA, IMEDIG, HL7, DICOM, General |
| **Preferencias** | Tema, notificaciones, datos offline |
| **Sistema** | Versión, conectividad, mantenimiento |

---

## 2. Gestión de Usuarios

### 2.1 Crear usuario
1. Botón **`+ Nuevo usuario`**
2. Completar:
   - **Usuario** (único, min 3 chars, *no editable después*)
   - **Nombre completo**
   - **Email** (opcional, para recuperación)
   - **Rol**: `admin` / `radiologo` / `residente` / `tecnico`
   - **Contraseña** (min 8 chars) + confirmación
   - **Activo**: Sí/No
3. **Guardar**

### 2.2 Editar usuario
- Click ✏️ en fila → cambia: Nombre, Email, Rol, Activo, Contraseña (opcional)
- **No se puede cambiar username**

### 2.3 Acciones rápidas en tabla
| Acción | Icono | Detalle |
|--------|-------|---------|
| Toggle Activo/Inactivo | ☑️ | Click directo en checkbox |
| Restablecer contraseña | 🔑 | Ingresar nueva (2x) |
| Eliminar | 🗑️ | Solo si **sin estudios asignados** (protegido) |

### 2.4 Buenas prácticas
- **Un solo `admin` principal** (crea otros si needed)
- Usar emails institucionales (`@hospital.cu`)
- **Desactivar** (no borrar) usuarios que se van
- Auditar cambios: Configuración → **Auditoría** (filtro `entity_type=User`)

---

## 3. Licenciamiento

### 3.1 Estados de licencia
| Estado | Significado | Acción |
|--------|-------------|--------|
| ✅ **Válida** | Activa, días > 0 | Normal |
| ⚠️ **Próxima a vencer** | < 30 días | Contactar proveedor |
| ❌ **Expirada** | 0 días | API bloquea escrituras |
| 🚫 **Revocada** | Cancelada manualmente | Contactar proveedor |

### 3.2 Información mostrada
- Hospital nombre + código
- Fecha emisión / expiración
- Días restantes (rojo si < 30)
- Límites: usuarios máx, estudios/mes
- Módulos habilitados: `core`, `hl7`, `dicom`, `pwa`, `minseap`
- Hardware ID (si vinculado)

### 3.3 Renovación (Admin hospital)
1. Contactar proveedor (Greys SURL) con **Clave de licencia actual** (se ve en UI)
2. Proveedor emite renovación (extiende `expires_at`)
3. Admin: Botón **Actualizar Estado** para refrescar cache
4. O proveedor envía nueva licencia → importar vía **POST /api/v1/licenses** o UI futuro botón "Importar"

### 3.4 Generar licencia (Proveedor - Daniel/Greys)
```bash
# En máquina de desarrollo/proveedor (tiene clave privada)
cd /ruta/proyecto
python scripts/generate_license.py \
  --hospital "Hospital Arnaldo Milián Castro" \
  --code HAMC \
  --days 365 \
  --max-users 50 \
  --max-studies 10000 \
  --modules core,hl7,dicom,pwa \
  --hardware-auto \
  --output license_HAMC_2026.json
```
Salida: `license_key` (base64url payload) + `signature` (RSA-PSS-SHA256 base64) + `payload` (datos legibles).

### 3.5 Importar licencia (Admin hospital)
**Opción A - API** (si no hay UI):
```bash
curl -X POST https://radreport.hospital.cu/api/v1/licenses \
  -H "Authorization: Bearer <token_admin>" \
  -H "Content-Type: application/json" \
  -d @license_HAMC_2026.json
```

**Opción B - UI** (futuro): Configuración → Licencia → **Importar** → pegar JSON.

### 3.6 Claves RSA
| Clave | Dónde está | Uso |
|-------|------------|-----|
| **Privada** (`license_private.pem`) | Solo proveedor (Daniel) | Firmar licencias |
| **Pública** (`license_public.pem`) | Backend certs/ + UI "Copiar clave" | Verificar firmas |

> ⚠️ **NUNCA** compartas la clave privada. Solo la pública va en el hospital.

---

## 4. Configuración de Servidores (Pestaña Servidores)

### 4.1 Parámetros por categoría
| Categoría | Parámetros clave | Tipo |
|-----------|------------------|------|
| **XAVIA** | `host` (172.16.1.10), `port` (104), `ae_title` (XAVIA), `calling_ae` (RADREPORT) | string/int |
| **IMEDIG** | `host` (172.16.1.8), `port` (11112), `ae_title` (IMEDIG), `calling_ae` (RADREPORT) | string/int |
| **HL7** | `host` (0.0.0.0), `port` (2575), `ack_timeout` (5), `api_key_hash` | string/int |
| **DICOM MWL** | `host` (0.0.0.0), `port` (104), `ae_title` (RADREPORT_MWL) | string/int |
| **DICOM Storage** | `host` (0.0.0.0), `port` (11112), `ae_title` (RADREPORT_STORAGE) | string/int |
| **General** | `hospital_name`, `hospital_code`, `timezone` (America/Havana) | string |

### 4.2 Editar
1. Click pestaña categoría (XAVIA, IMEDIG, HL7, DICOM, General)
2. Click ✏️ en parámetro → ingresar valor → **Guardar**
3. Validación automática por tipo (int, bool, json, string)

### 4.3 Parámetros que requieren reinicio
- `xavia.*`, `imedig.*` → reiniciar sync workers
- `hl7.port` → reiniciar HL7 listener
- `dicom.mwl.port`, `dicom.storage.port` → reiniciar DICOM services

> Reinicio: `docker compose restart backend` o `systemctl restart radreport-backend`

### 4.4 Configuración recomendada (Hospital Arnaldo Milián Castro)
```yaml
XAVIA:
  host: 172.16.1.10
  port: 104
  ae_title: XAVIA
  calling_ae: RADREPORT

IMEDIG:
  host: 172.16.1.8
  port: 11112
  ae_title: IMEDIG
  calling_ae: RADREPORT

HL7:
  host: 0.0.0.0
  port: 2575
  ack_timeout: 5

DICOM_MWL:
  host: 0.0.0.0
  port: 104
  ae_title: RADREPORT_MWL

DICOM_STORAGE:
  host: 0.0.0.0
  port: 11112
  ae_title: RADREPORT_STORAGE

General:
  hospital_name: "Hospital Arnaldo Milián Castro"
  hospital_code: "HAMC"
  timezone: "America/Havana"
```

### 4.5 Inicializar valores por defecto
Botón **Inicializar Defectos** → carga config base Cuba.
⚠️ **Advertencia**: Sobrescribe valores actuales. Úsalo en instalación limpia.

---

## 5. Mantenimiento del Sistema (Pestaña Sistema)

### 5.1 Info del sistema
- Versión (desde `VERSION` + build)
- Database: PostgreSQL 16
- Cache: Redis 7
- Puertos HL7/DICOM configurados
- PWA/Offline: habilitado

### 5.2 Estado conectividad (badges)
| Servicio | 🟢 OK | 🟡 Esperando | 🔴 Error |
|----------|-------|--------------|----------|
| Backend API | Respondiendo | - | Timeout/5xx |
| PostgreSQL | Conexión OK | - | No conecta |
| Redis | PING OK | - | No conecta |
| HL7 MLLP | Puerto escuchando | Esperando msg | Puerto cerrado |
| XAVIA Sync | Último sync < 5min | Sync en curso | Fallo/timeout |
| IMEDIG Sync | Último sync < 5min | Sync en curso | Fallo/timeout |

### 5.3 Acciones de mantenimiento
| Acción | Comando | Cuándo |
|--------|---------|--------|
| Ejecutar migraciones | `alembic upgrade head` | Tras actualización código |
| Reiniciar workers DICOM/HL7 | `docker compose restart backend` | Cambio config puertos |
| Limpiar auditoría > 1 año | Botón **Limpiar Logs** (confirmar) | Mantenimiento mensual |
| Verificar espacio disco | `df -h /opt/radreport` | Semanal |

---

## 6. Auditoría y Logs

### 6.1 Ver auditoría (UI)
- **Configuración → Auditoría** (`/audit-logs`)
- Filtros: entidad, acción, usuario, fechas
- Tabla: Fecha, Usuario, Entidad, Acción, ID, IP, 👁️ Diff
- **Exportar CSV** (registros filtrados)

### 6.2 Diff de cambios
Click 👁️ en fila → Modal con diff lado a lado:
- 🔴 Rojo (izquierda): Valor anterior
- 🟢 Verde (derecha): Valor nuevo
- Tipos: ➕ Agregado, 🗑️ Eliminado, 🔄 Modificado

### 6.3 Logs del sistema
```bash
# Docker (producción)
docker compose logs -f backend --tail=100
docker compose logs -f frontend --tail=50

# Systemd (si no Docker)
journalctl -u radreport-backend -u radreport-mwl -u radreport-hl7 -f

# Archivos (configurados en .env)
/var/log/radreport/
  ├── backend.log
  ├── mwl_scp.log
  ├── hl7_listener.log
  ├── xavia_sync.log
  └── backup.log
```

### 6.4 Niveles de log
| Nivel | Qué incluye |
|-------|-------------|
| **ERROR** | Fallos críticos (DB, red, licencia, auth) |
| **WARNING** | Reintentos, configs deprecated, licencia < 30 días |
| **INFO** | Inicio servicios, sync XAVIA/IMEDIG, HL7 recibido, auth success |
| **DEBUG** | Payloads HL7/DICOM completos (solo troubleshooting) |

---

## 7. Backup y Restore

### 7.1 Backup automático (Cron root)
```bash
# /etc/cron.d/radreport-backup
0 2 * * * root /opt/radreport/scripts/backup.sh >> /var/log/radreport/backup.log 2>&1
```
Genera: `/opt/radreport/backups/radreport_YYYYMMDD_HHMMSS.tar.gz`

### 7.2 Backup manual
```bash
cd /opt/radreport
./scripts/backup.sh
# Output: /opt/radreport/backups/radreport_20261217_020000.tar.gz
```

### 7.3 Qué incluye el backup
| Componente | Archivo en backup |
|------------|-------------------|
| PostgreSQL | `db_dump.sql.gz` (pg_dump --clean --if-exists) |
| Storage volume | `storage.tar.gz` (PDFs, plantillas, temp) |
| Licencias + SystemConfig | `licenses_configs.json` |
| Env sanitizado | `env.sanitized` (sin PASSWORD/SECRET/KEY/PRIVATE) |
| Manifiesto | `MANIFEST.txt` (fecha, versión, host, contenidos) |

### 7.4 Restore
```bash
cd /opt/radreport
./scripts/restore.sh /opt/radreport/backups/radreport_20261217_020000.tar.gz
# Requiere confirmación SÍ/NO
# Detiene servicios, restaura BD + volúmenes, reinicia
```

### 7.5 Verificar backup
```bash
# Listar backups
ls -lh /opt/radreport/backups/radreport_*.tar.gz

# Ver manifiesto sin extraer
tar -xzf backup.tar.gz MANIFEST.txt -O

# Test restore en entorno staging (no producción)
```

---

## 8. Actualizaciones

### 8.1 Procedimiento seguro (producción)
```bash
cd /opt/radreport

# 1. Backup previo OBLIGATORIO
./scripts/backup.sh

# 2. Verificar espacio disco (> 2GB libre)
df -h /opt/radreport

# 3. Pull imágenes nuevas
docker compose pull

# 4. Verificar migraciones pendientes
docker compose exec backend alembic current
docker compose exec backend alembic history

# 5. Aplicar migraciones
docker compose exec backend alembic upgrade head

# 6. Reiniciar servicios (zero-downtime si posible)
docker compose up -d --remove-orphans

# 7. Verificar health
curl -f https://radreport.hospital.cu/health
curl -f https://radreport.hospital.cu/api/v1/health
```

### 8.2 Rollback rápido
```bash
# Si hay problema tras actualización
docker compose down
docker compose up -d --force-recreate  # usa imágenes previas

# O restore backup anterior
./scripts/restore.sh /opt/radreport/backups/radreport_YYYYMMDD_HHMMSS.tar.gz
```

---

## 9. Seguridad

### 9.1 Headers HTTP (nginx - ya configurado en install.sh)
```nginx
add_header X-Frame-Options "DENY";
add_header X-Content-Type-Options "nosniff";
add_header X-XSS-Protection "1; mode=block";
add_header Referrer-Policy "strict-origin-when-cross-origin";
add_header Content-Security-Policy "default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline';";
```

### 9.2 Rate Limiting (Redis-backed)
| Endpoint | Límite |
|----------|--------|
| `/auth/login` | 5 req/min por IP |
| `/auth/refresh` | 10 req/min por IP |
| API general | 100 req/min por usuario |
| HL7 MLLP | Solo API key válida (sin rate limit) |

### 9.3 Rotación de SECRET_KEY
```bash
# 1. Generar nueva (64 hex chars = 32 bytes)
openssl rand -hex 32

# 2. Actualizar .env
SECRET_KEY="nueva_clave_generada"

# 3. Reiniciar backend
docker compose restart backend

# 4. Todos los usuarios deben re-loguearse (tokens invalidados)
```

### 9.4 Certificados TLS
- **Producción**: Let's Encrypt vía certbot (renovación auto)
- **Verificar**: `certbot certificates`
- **Renovar manual**: `certbot renew --force-renewal`

---

## 10. Troubleshooting Admin

### 10.1 "Usuario no puede loguearse"
1. Verificar `is_active = true` en BD (tabla `users`)
2. Verificar rol correcto (`radiologo`, `residente`, `tecnico`, `admin`)
3. Reset password: Panel Usuarios → 🔑 Restablecer
4. Logs: `docker compose logs backend | grep -i auth`

### 10.2 "Licencia muestra expirada pero es válida"
1. Verificar hora servidor: `date` (debe ser **UTC-4 / America/Havana**)
2. Test directo:
   ```bash
   docker compose exec backend python -c "
   from app.services.license import get_license_manager
   mgr = get_license_manager()
   print(mgr.check_license_validity())
   "
   ```
3. Sincronizar NTP: `chronyc makestep` o `ntpdate -s pool.ntp.org`

### 10.3 "XAVIA/IMEDIG no sincroniza"
1. `ping 172.16.1.10` y `ping 172.16.1.8`
2. Verificar AE Titles coinciden **exactamente** en ambos lados
3. Puertos abiertos: `telnet 172.16.1.10 104` / `telnet 172.16.1.8 11112`
4. Logs: `journalctl -u radreport-mwl -f` o `docker compose logs backend | grep -i xavia`

### 10.4 "HL7 no recibe mensajes"
1. `netstat -tlnp | grep 2575` → debe escuchar en `0.0.0.0:2575`
2. Firewall: `iptables -L -n | grep 2575` (debe permitir)
3. Test manual:
   ```bash
   echo -e '\x0bMSH|^~\&|TEST|||20260101||ORM^O01|1|P|2.3\r\x1c\x0d' | nc localhost 2575
   # Debe responder ACK
   ```
4. Verificar `hl7_api_key_hash` coincide con emisor

### 10.5 "Frontend no carga / muestra versión vieja"
1. `docker compose restart frontend`
2. Verificar `VERSION` en `/opt/radreport/VERSION`
3. Limpiar cache navegador (Ctrl+Shift+R)
4. Verificar build: `docker compose exec frontend cat /usr/share/nginx/html/index.html | grep version`

### 10.6 "Disco lleno"
```bash
# Ver qué ocupa espacio
du -h /opt/radreport --max-depth=1 | sort -hr

# Limpiar logs antiguos
find /var/log/radreport -name "*.log" -mtime +30 -delete
docker system prune -f  # limpia imágenes Docker no usadas

# Backup antiguo
ls -lh /opt/radreport/backups/ | head -20
# Borrar backups > 30 días si hay espacio crítico
```

---

## 11. Comandos de referencia rápida

```bash
# Estado general
/opt/radreport/scripts/diagnostico.sh

# Backup manual
/opt/radreport/scripts/backup.sh

# Ver versión actual
cat /opt/radreport/VERSION

# Ver logs en vivo
docker compose logs -f backend

# Reiniciar todo
docker compose restart

# Migraciones
docker compose exec backend alembic upgrade head

# Ver licencia actual (JSON)
docker compose exec backend python -c "
from app.services.license import get_license_manager
import json
mgr = get_license_manager()
print(json.dumps(mgr.get_license_info(), indent=2, default=str))
"
```

---

## 12. Contacto Soporte Técnico

| Canal | Detalle |
|-------|---------|
| **Proveedor (Greys SURL)** | `soporte@greys.cu` / +53 7 xxx xxxx |
| **Desarrollador (Daniel)** | Admin Red Hospital / Dev EmpreX |
| **Horario** | Lun-Vie 8:00-17:00 (GMT-4, Cuba) |
| **Escalación** | Incluir **siempre** output de `./scripts/diagnostico.sh` |

---

**Versión**: 0.1.0  
**Actualizado**: Diciembre 2026