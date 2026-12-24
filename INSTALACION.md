# Guía de Instalación - RadReport

## Requisitos del Sistema

### Hardware Mínimo
- **CPU**: 4 vCPUs (x86_64)
- **RAM**: 8 GB (recomendado 16 GB para producción)
- **Disco**: 50 GB SSD (base de datos + logs + almacenamiento DICOM)
- **Red**: 1 Gbps, acceso a VLAN hospitalaria

### Software Base
- **OS**: Debian 12 (Bookworm) / Ubuntu 22.04 LTS / RHEL 9
- **Docker**: 24.x + Docker Compose 2.x
- **Git**: 2.x

### Puertos Requeridos
| Puerto | Protocolo | Servicio | Descripción |
|--------|-----------|----------|-------------|
| 80/443 | TCP | Nginx | Frontend + API (reverse proxy) |
| 8000 | TCP | FastAPI | API Backend (interno) |
| 2575 | TCP | HL7 MLLP | Comunicación HIS/PACS |
| 104 | TCP | DICOM MWL | Worklist SCP (modalidades) |
| 11112 | TCP | DICOM Storage | Recepción imágenes (opcional) |
| 5432 | TCP | PostgreSQL | Base de datos (interno) |
| 6379 | TCP | Redis | Cache/Sesiones (interno) |

---

## Instalación Rápida (Docker Compose)

### 1. Clonar repositorio
```bash
git clone https://github.com/tu-org/radreport.git
cd radreport
```

### 2. Configurar variables de entorno
```bash
cp .env.example .env
# Editar .env con tus valores:
# - DATABASE_URL
# - SECRET_KEY (generar con: openssl rand -hex 32)
# - HL7_API_KEY
# - XAVIA_HOST, XAVIA_PORT, XAVIA_AE_TITLE
# - IMEDIG_HOST, IMEDIG_PORT, IMEDIG_AE_TITLE
# - LICENSE_PRIVATE_KEY, LICENSE_PUBLIC_KEY (para firma de licencias)
```

### 3. Generar claves RSA para licencias
```bash
# Generar par de claves (solo primera vez)
openssl genrsa -out license_private.pem 2048
openssl rsa -in license_private.pem -pubout -out license_public.pem

# Convertir a una línea para .env
LICENSE_PRIVATE_KEY=$(cat license_private.pem | awk '{printf "%s\\n", $0}')
LICENSE_PUBLIC_KEY=$(cat license_public.pem | awk '{printf "%s\\n", $0}')
```

### 4. Levantar servicios
```bash
# Desarrollo
docker compose -f docker-compose.yml -f docker-compose.dev.yml up -d

# Producción
docker compose -f docker-compose.yml -f docker-compose.prod.yml up -d
```

### 5. Verificar instalación
```bash
# Health check
curl http://localhost/health

# Ver logs
docker compose logs -f backend
docker compose logs -f frontend

# Verificar base de datos
docker compose exec backend python -c "
from app.database import init_db
import asyncio
asyncio.run(init_db())
print('DB OK')
"
```

### 6. Inicializar licencia (primera vez)
```bash
# Via API (requiere usuario admin)
curl -X POST http://localhost/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"tu_password"}'

# Con el token JWT:
curl -X POST http://localhost/api/v1/licenses \
  -H "Authorization: Bearer TU_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "hospital_name": "Hospital Arnaldo Milián Castro",
    "hospital_code": "HAMC",
    "contact_email": "it@hamc.sld.cu",
    "expires_in_days": 365,
    "max_users": 50,
    "max_studies_per_month": 10000
  }'
```

---

## Instalación Manual (Sin Docker)

### 1. Preparar PostgreSQL
```bash
sudo apt update && sudo apt install -y postgresql-16 postgresql-client-16
sudo -u postgres psql -c "CREATE DATABASE radreport;"
sudo -u postgres psql -c "CREATE USER radreport WITH ENCRYPTED PASSWORD 'password_seguro';"
sudo -u postgres psql -c "GRANT ALL PRIVILEGES ON DATABASE radreport TO radreport;"
```

### 2. Preparar Redis
```bash
sudo apt install -y redis-server
# Configurar en /etc/redis/redis.conf:
# bind 127.0.0.1
# requirepass tu_password_redis
sudo systemctl enable --now redis-server
```

### 3. Backend (Python)
```bash
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Configurar .env
cp .env.example .env
# Editar DATABASE_URL, SECRET_KEY, etc.

# Migraciones
alembic upgrade head

# Ejecutar
uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
```

### 4. Frontend (Node.js)
```bash
cd frontend
npm install -g pnpm
pnpm install
pnpm run build

# Servir con nginx o similar
# Ver nginx.conf.example
```

### 5. Servicios DICOM/HL7 (systemd)
```bash
# Copiar archivos de servicio
sudo cp deploy/systemd/*.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now radreport-mwl radreport-hl7 radreport-xavia-sync
```

---

## Configuración Post-Instalación

### 1. Configurar Servidores Externos (UI Admin)
Acceder a **Configuración → Servidores** y configurar:

**XAVIA PACS:**
- IP: `172.16.1.10` (ejemplo)
- Puerto: `104`
- AE Title: `XAVIA`
- Calling AE: `RADREPORT`

**IMEDIG PACS:**
- IP: `172.16.1.8`
- Puerto: `11112`
- AE Title: `IMEDIG`
- Calling AE: `RADREPORT`

**HL7 MLLP:**
- IP escucha: `0.0.0.0`
- Puerto: `2575`
- Timeout ACK: `5s`

### 2. Configurar Nginx (Producción)
```nginx
# /etc/nginx/sites-available/radreport
server {
    listen 80;
    server_name radreport.hospital.local;

    location / {
        proxy_pass http://localhost:3000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }

    location /api/ {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_read_timeout 300s;
    }

    # WebSocket para notificaciones
    location /ws {
        proxy_pass http://localhost:8000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
    }
}
```

### 3. Certificados SSL (Let's Encrypt)
```bash
sudo apt install certbot python3-certbot-nginx
sudo certbot --nginx -d radreport.hospital.local
```

---

## Verificación de Funcionamiento

### Checklist Post-Instalación
- [ ] Health check: `GET /health` → `{"status":"ok"}`
- [ ] Login funciona con usuario admin
- [ ] Licencia válida: `GET /api/v1/licenses/status` → `valid: true`
- [ ] XAVIA C-FIND: Probar desde modalidad o `GET /api/v1/dicom/xavia/test`
- [ ] IMEDIG C-FIND: Probar `GET /api/v1/dicom/imedig/test`
- [ ] HL7 MLLP: Enviar ORM^O01 de prueba a puerto 2575
- [ ] MWL SCP: Consultar worklist desde modalidad (puerto 104)
- [ ] PDF generation: Crear estudio → Descargar PDF
- [ ] Offline: Desconectar red → Editar estudio → Reconectar → Sync

### Logs Importantes
```bash
# Backend
docker compose logs -f backend | grep -E "(ERROR|WARNING|license|xavia|hl7)"

# Frontend
docker compose logs -f frontend

# Sistema
journalctl -u radreport-mwl -u radreport-hl7 -f
```

---

## Resolución de Problemas Comunes

### Error: "Licencia inválida o expirada"
```bash
# Verificar estado
curl -H "Authorization: Bearer $TOKEN" http://localhost/api/v1/licenses/status

# Renovar (admin)
curl -X POST -H "Authorization: Bearer $TOKEN" \
  http://localhost/api/v1/licenses/UUID_LICENCIA/renew \
  -d '{"additional_days": 365}'
```

### Error: "No se puede conectar a XAVIA"
```bash
# Verificar conectividad
telnet 172.16.1.10 104

# Ver configuración
curl -H "Authorization: Bearer $TOKEN" http://localhost/api/v1/system-config/xavia/config

# Ver logs MWL
journalctl -u radreport-mwl -f
```

### Error: "HL7 MLLP no recibe mensajes"
```bash
# Verificar puerto
netstat -tlnp | grep 2575

# Test manual
echo -e '\x0bMSH|^~\&|TEST|HIS|||20260101||ORM^O01|123|P|2.3\r\x1c\x0d' | nc localhost 2575
```

---

## Actualizaciones

```bash
# Backup previo
./scripts/backup.sh

# Pull imágenes nuevas
docker compose pull

# Migraciones (si hay cambios de schema)
docker compose exec backend alembic upgrade head

# Reiniciar
docker compose up -d --remove-orphans
```

---

## Soporte

Para soporte técnico contactar a: **soporte@radreport.local**
Incluir en el ticket:
1. Salida de `./scripts/diagnostico.sh`
2. Logs relevantes (`docker compose logs backend`)
3. Pasos para reproducir el problema