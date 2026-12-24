#!/bin/bash
# RadReport - Script de Instalación Automatizada
# Uso: sudo ./install.sh [--dev|--prod]

set -euo pipefail

# Colores
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

MODE="${1:-prod}"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"

log() { echo -e "${GREEN}[$(date '+%H:%M:%S')]${NC} $*"; }
warn() { echo -e "${YELLOW}[$(date '+%H:%M:%S')] WARNING:${NC} $*"; }
error() { echo -e "${RED}[$(date '+%H:%M:%S')] ERROR:${NC} $*"; exit 1; }

check_root() {
    if [[ $EUID -ne 0 ]]; then
        error "Este script debe ejecutarse como root (sudo)"
    fi
}

check_os() {
    if [[ ! -f /etc/os-release ]]; then
        error "No se puede detectar el sistema operativo"
    fi
    . /etc/os-release
    log "OS detectado: $PRETTY_NAME"
    case "$ID" in
        debian|ubuntu) PKG_MGR="apt" ;;
        rhel|centos|rocky|almalinux) PKG_MGR="dnf" ;;
        *) warn "OS no probado: $ID"; PKG_MGR="apt" ;;
    esac
}

install_docker() {
    log "Instalando Docker..."
    if command -v docker &>/dev/null; then
        log "Docker ya instalado: $(docker --version)"
        return
    fi
    curl -fsSL https://get.docker.com | sh
    systemctl enable --now docker
    log "Docker instalado: $(docker --version)"
}

install_docker_compose() {
    log "Instalando Docker Compose..."
    if docker compose version &>/dev/null; then
        log "Docker Compose ya disponible: $(docker compose version)"
        return
    fi
    COMPOSE_VERSION=$(curl -s https://api.github.com/repos/docker/compose/releases/latest | grep -oP '"tag_name": "\K[^"]+')
    curl -L "https://github.com/docker/compose/releases/download/${COMPOSE_VERSION}/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
    chmod +x /usr/local/bin/docker-compose
    ln -sf /usr/local/bin/docker-compose /usr/bin/docker-compose
    log "Docker Compose instalado: $(docker compose version)"
}

install_dependencies() {
    log "Instalando dependencias del sistema..."
    $PKG_MGR update -y
    $PKG_MGR install -y curl wget git gnupg2 ca-certificates \
        postgresql-client-16 redis-tools \
        netcat-openbsd telnet traceroute \
        htop iotop nethift jq
    log "Dependencias instaladas"
}

setup_directories() {
    log "Creando estructura de directorios..."
    mkdir -p /opt/radreport/{backups,storage,certs,logs,scripts}
    mkdir -p /var/lib/radreport/{postgres,redis}
    mkdir -p /etc/radreport
    chown -R 999:999 /var/lib/radreport/postgres 2>/dev/null || true
    chown -R 999:999 /var/lib/radreport/redis 2>/dev/null || true
    log "Directorios creados"
}

generate_secrets() {
    log "Generando secrets..."
    cd /opt/radreport
    
    # JWT Secret
    if [[ ! -f /run/secrets/jwt_secret ]]; then
        openssl rand -hex 32 > /run/secrets/jwt_secret
        chmod 600 /run/secrets/jwt_secret
    fi
    
    # DB Password
    if [[ ! -f /run/secrets/db_password ]]; then
        openssl rand -base64 24 | tr -d "=+/" | cut -c1-32 > /run/secrets/db_password
        chmod 600 /run/secrets/db_password
    fi
    
    # Redis Password
    if [[ ! -f /run/secrets/redis_password ]]; then
        openssl rand -base64 24 | tr -d "=+/" | cut -c1-32 > /run/secrets/redis_password
        chmod 600 /run/secrets/redis_password
    fi
    
    # HL7 API Key
    if [[ ! -f /run/secrets/hl7_api_key ]]; then
        openssl rand -hex 32 > /run/secrets/hl7_api_key
        chmod 600 /run/secrets/hl7_api_key
    fi
    
    # RSA Keys para licencias
    if [[ ! -f /opt/radreport/certs/license_private.pem ]]; then
        openssl genrsa -out /opt/radreport/certs/license_private.pem 2048
        openssl rsa -in /opt/radreport/certs/license_private.pem -pubout -out /opt/radreport/certs/license_public.pem
        chmod 600 /opt/radreport/certs/license_private.pem
        chmod 644 /opt/radreport/certs/license_public.pem
    fi
    
    log "Secrets generados"
}

create_env_file() {
    log "Creando archivo .env..."
    cd /opt/radreport
    
    DB_PASS=$(cat /run/secrets/db_password)
    REDIS_PASS=$(cat /run/secrets/redis_password)
    JWT_SECRET=$(cat /run/secrets/jwt_secret)
    HL7_KEY=$(cat /run/secrets/hl7_api_key)
    LIC_PRIV=$(cat /opt/radreport/certs/license_private.pem | awk '{printf "%s\\n", $0}')
    LIC_PUB=$(cat /opt/radreport/certs/license_public.pem | awk '{printf "%s\\n", $0}')
    
    cat > .env <<EOF
# RadReport Production Environment
# Generado automáticamente - $(date)

# Database
DATABASE_URL=postgresql+asyncpg://radreport:${DB_PASS}@postgres:5432/radreport
DATABASE_URL_SYNC=postgresql://radreport:${DB_PASS}@postgres:5432/radreport

# Redis
REDIS_URL=redis://:${REDIS_PASS}@redis:6379/0

# Auth
SECRET_KEY=${JWT_SECRET}
ALGORITHM=RS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7

# CORS
CORS_ALLOWED_ORIGINS=["https://radreport.hospital.local"]
CORS_ALLOW_CREDENTIALS=true

# Rate Limiting
RATE_LIMIT_ENABLED=true
RATE_LIMIT_REQUESTS=100
RATE_LIMIT_PERIOD=60

# Security Headers
HSTS_MAX_AGE=31536000
CSP_POLICY="default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; font-src 'self'; connect-src 'self'; frame-ancestors 'none'; form-action 'self'; base-uri 'self';"

# HL7
HL7_LISTEN_HOST=0.0.0.0
HL7_LISTEN_PORT=2575
HL7_ACK_TIMEOUT=5
HL7_API_KEY=${HL7_KEY}

# DICOM
DICOM_AE_TITLE=RADREPORT
DICOM_PORT=11112
DICOM_WORKLIST_SCP_AE=XAVIA
DICOM_WORKLIST_SCP_HOST=172.16.1.10
DICOM_WORKLIST_SCP_PORT=104
IMEDIG_AE_TITLE=IMEDIG
IMEDIG_HOST=172.16.1.8
IMEDIG_PORT=11112

# MWL SCP
MWL_ENABLED=true
MWL_AE_TITLE=RADREPORT_MWL
MWL_PORT=104
MWL_BIND_ADDRESS=0.0.0.0
MWL_ALLOWED_AE_TITLES=["XAVIA","IMEDIG","CT01","MR01","US01"]

# Storage
STORAGE_PATH=/var/lib/radreport/storage
TEMPLATES_PATH=/var/lib/radreport/templates

# License
LICENSE_PRIVATE_KEY="${LIC_PRIV}"
LICENSE_PUBLIC_KEY="${LIC_PUB}"

# Sync
SYNC_INTERVAL_SECONDS=300
MAX_OFFLINE_QUEUE=10000
SYNC_SYSTEM_USERNAME=system-sync

# App
APP_NAME=RadReport
APP_VERSION=0.1.0
DEBUG=false
SQL_ECHO=false

# Timezone
TZ=America/Havana
EOF
    chmod 600 .env
    log "Archivo .env creado"
}

copy_project_files() {
    log "Copiando archivos del proyecto..."
    rsync -av --exclude='.git' --exclude='venv' --exclude='__pycache__' --exclude='node_modules' --exclude='dist' --exclude='.env' \
        "$PROJECT_ROOT/" /opt/radreport/app/
    log "Archivos copiados"
}

create_docker_compose() {
    log "Creando docker-compose.yml..."
    cd /opt/radreport
    
    cat > docker-compose.yml <<'EOF'
version: '3.8'

services:
  postgres:
    image: postgres:16-alpine
    container_name: radreport-postgres
    environment:
      POSTGRES_DB: radreport
      POSTGRES_USER: radreport
      POSTGRES_PASSWORD_FILE: /run/secrets/db_password
    volumes:
      - postgres_data:/var/lib/postgresql/data
      - ./init-db:/docker-entrypoint-initdb.d:ro
    secrets:
      - db_password
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U radreport -d radreport"]
      interval: 10s
      timeout: 5s
      retries: 5
    networks:
      - radreport-net
    deploy:
      resources:
        limits:
          memory: 2G
        reservations:
          memory: 512M

  redis:
    image: redis:7-alpine
    container_name: radreport-redis
    command: redis-server --requirepass ${REDIS_PASSWORD} --maxmemory 512mb --maxmemory-policy allkeys-lru
    environment:
      - REDIS_PASSWORD_FILE=/run/secrets/redis_password
    volumes:
      - redis_data:/data
    secrets:
      - redis_password
    healthcheck:
      test: ["CMD", "redis-cli", "-a", "${REDIS_PASSWORD}", "ping"]
      interval: 10s
      timeout: 5s
      retries: 5
    networks:
      - radreport-net
    deploy:
      resources:
        limits:
          memory: 1G
        reservations:
          memory: 256M

  backend:
    build:
      context: ./app/backend
      dockerfile: Dockerfile
    container_name: radreport-backend
    environment:
      - DATABASE_URL=postgresql+asyncpg://radreport:${DB_PASSWORD}@postgres:5432/radreport
      - REDIS_URL=redis://:${REDIS_PASSWORD}@redis:6379/0
    env_file:
      - .env
    secrets:
      - db_password
      - redis_password
      - jwt_secret
      - hl7_api_key
    depends_on:
      postgres:
        condition: service_healthy
      redis:
        condition: service_healthy
    volumes:
      - storage_data:/var/lib/radreport/storage
      - ./app/backend:/app:ro
    networks:
      - radreport-net
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/health"]
      interval: 30s
      timeout: 10s
      retries: 3
      start_period: 40s
    deploy:
      resources:
        limits:
          memory: 2G
        reservations:
          memory: 512M

  frontend:
    build:
      context: ./app/frontend
      dockerfile: Dockerfile
    container_name: radreport-frontend
    environment:
      - VITE_API_URL=http://backend:8000/api/v1
    depends_on:
      - backend
    networks:
      - radreport-net
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost/"]
      interval: 30s
      timeout: 10s
      retries: 3
    deploy:
      resources:
        limits:
          memory: 512M
        reservations:
          memory: 128M

  nginx:
    image: nginx:alpine
    container_name: radreport-nginx
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf:ro
      - ./certs:/etc/ssl/certs:ro
      - ./app/frontend/dist:/usr/share/nginx/html:ro
    depends_on:
      - frontend
      - backend
    networks:
      - radreport-net
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost/health"]
      interval: 30s
      timeout: 10s
      retries: 3
    deploy:
      resources:
        limits:
          memory: 256M
        reservations:
          memory: 64M

volumes:
  postgres_data:
  redis_data:
  storage_data:

secrets:
  db_password:
    file: /run/secrets/db_password
  redis_password:
    file: /run/secrets/redis_password
  jwt_secret:
    file: /run/secrets/jwt_secret
  hl7_api_key:
    file: /run/secrets/hl7_api_key

networks:
  radreport-net:
    driver: bridge
EOF
    log "docker-compose.yml creado"
}

create_nginx_conf() {
    log "Creando nginx.conf..."
    cd /opt/radreport
    
    cat > nginx.conf <<'EOF'
user nginx;
worker_processes auto;
error_log /var/log/nginx/error.log warn;
pid /var/run/nginx.pid;

events {
    worker_connections 1024;
    use epoll;
    multi_accept on;
}

http {
    include /etc/nginx/mime.types;
    default_type application/octet-stream;
    
    log_format main '$remote_addr - $remote_user [$time_local] "$request" '
                    '$status $body_bytes_sent "$http_referer" '
                    '"$http_user_agent" "$http_x_forwarded_for"';
    access_log /var/log/nginx/access.log main;
    
    sendfile on;
    tcp_nopush on;
    tcp_nodelay on;
    keepalive_timeout 65;
    types_hash_max_size 2048;
    client_max_body_size 50M;
    
    # Gzip
    gzip on;
    gzip_vary on;
    gzip_min_length 1024;
    gzip_proxied any;
    gzip_comp_level 6;
    gzip_types text/plain text/css text/xml text/javascript application/json application/javascript application/xml+rss application/atom+xml;
    
    # Rate limiting
    limit_req_zone $binary_remote_addr zone=login:10m rate=5r/m;
    limit_req_zone $binary_remote_addr zone=api:10m rate=100r/m;
    
    upstream backend {
        server backend:8000;
        keepalive 32;
    }
    
    upstream frontend {
        server frontend:80;
        keepalive 32;
    }
    
    # HTTP -> HTTPS redirect
    server {
        listen 80;
        server_name radreport.hospital.local;
        return 301 https://$server_name$request_uri;
    }
    
    # HTTPS
    server {
        listen 443 ssl http2;
        server_name radreport.hospital.local;
        
        ssl_certificate /etc/ssl/certs/radreport.crt;
        ssl_certificate_key /etc/ssl/certs/radreport.key;
        ssl_protocols TLSv1.2 TLSv1.3;
        ssl_ciphers ECDHE-RSA-AES256-GCM-SHA512:DHE-RSA-AES256-GCM-SHA512:ECDHE-RSA-AES256-GCM-SHA384:DHE-RSA-AES256-GCM-SHA384;
        ssl_prefer_server_ciphers off;
        ssl_session_cache shared:SSL:10m;
        ssl_session_timeout 10m;
        
        # Security headers
        add_header X-Frame-Options "DENY" always;
        add_header X-Content-Type-Options "nosniff" always;
        add_header X-XSS-Protection "1; mode=block" always;
        add_header Referrer-Policy "strict-origin-when-cross-origin" always;
        add_header Content-Security-Policy "default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; font-src 'self'; connect-src 'self'; frame-ancestors 'none'; form-action 'self'; base-uri 'self';" always;
        add_header Strict-Transport-Security "max-age=31536000; includeSubDomains" always;
        
        # Frontend
        location / {
            proxy_pass http://frontend;
            proxy_http_version 1.1;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto $scheme;
            proxy_cache_bypass $http_upgrade;
        }
        
        # Backend API
        location /api/ {
            limit_req zone=api burst=20 nodelay;
            proxy_pass http://backend;
            proxy_http_version 1.1;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto $scheme;
            proxy_read_timeout 300s;
            proxy_send_timeout 300s;
        }
        
        # Auth endpoints - stricter rate limit
        location /api/v1/auth/login {
            limit_req zone=login burst=3 nodelay;
            proxy_pass http://backend;
            proxy_http_version 1.1;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto $scheme;
        }
        
        # WebSocket for notifications
        location /ws {
            proxy_pass http://backend;
            proxy_http_version 1.1;
            proxy_set_header Upgrade $http_upgrade;
            proxy_set_header Connection "upgrade";
            proxy_set_header Host $host;
            proxy_read_timeout 86400;
        }
        
        # Health check (no rate limit)
        location /health {
            proxy_pass http://backend;
            access_log off;
        }
        
        # Static assets caching
        location ~* \.(js|css|png|jpg|jpeg|gif|ico|svg|woff|woff2)$ {
            proxy_pass http://frontend;
            expires 1y;
            add_header Cache-Control "public, immutable";
        }
    }
}
EOF
    log "nginx.conf creado"
}

create_ssl_certs() {
    log "Generando certificados SSL auto-firmados (desarrollo)..."
    cd /opt/radreport/certs
    if [[ ! -f radreport.crt ]]; then
        openssl req -x509 -nodes -days 365 -newkey rsa:2048 \
            -keyout radreport.key -out radreport.crt \
            -subj "/C=CU/ST=Villa Clara/L=Santa Clara/O=Hospital/OU=IT/CN=radreport.hospital.local" \
            -addext "subjectAltName=DNS:radreport.hospital.local,DNS:localhost,IP:127.0.0.1"
        chmod 600 radreport.key
        chmod 644 radreport.crt
        log "Certificados SSL generados (auto-firmados)"
        warn "Para producción, reemplazar con certificados válidos (Let's Encrypt o CA institucional)"
    fi
}

create_systemd_services() {
    log "Creando servicios systemd para DICOM/HL7..."
    mkdir -p /etc/systemd/system
    
    # MWL SCP
    cat > /etc/systemd/system/radreport-mwl.service <<'EOF'
[Unit]
Description=RadReport MWL SCP
After=network.target docker.service
Requires=docker.service

[Service]
Type=simple
WorkingDirectory=/opt/radreport
ExecStart=/usr/bin/docker compose exec -T backend python -m app.services.mwl_scp
Restart=on-failure
RestartSec=10
User=root

[Install]
WantedBy=multi-user.target
EOF
    
    # HL7 Listener
    cat > /etc/systemd/system/radreport-hl7.service <<'EOF'
[Unit]
Description=RadReport HL7 MLLP Listener
After=network.target docker.service
Requires=docker.service

[Service]
Type=simple
WorkingDirectory=/opt/radreport
ExecStart=/usr/bin/docker compose exec -T backend python -m app.services.hl7_listener
Restart=on-failure
RestartSec=10
User=root

[Install]
WantedBy=multi-user.target
EOF
    
    # XAVIA Sync
    cat > /etc/systemd/system/radreport-xavia-sync.service <<'EOF'
[Unit]
Description=RadReport XAVIA Real-time Sync
After=network.target docker.service
Requires=docker.service

[Service]
Type=simple
WorkingDirectory=/opt/radreport
ExecStart=/usr/bin/docker compose exec -T backend python -c "
from app.services.xavia_dicom import get_xavia_client
from app.database import SessionLocal
from app.models import Study, Patient, StudyStatus, Modality
from uuid import uuid4
from datetime import datetime, timedelta
import logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger('xavia_sync')

client = get_xavia_client()
end_date = datetime.now().strftime('%Y%m%d')
start_date = (datetime.now() - timedelta(hours=24)).strftime('%Y%m%d')

while True:
    try:
        studies = client.find_studies_by_date_range(
            study_date_from=start_date,
            study_date_to=end_date,
            max_results=5000,
        )
        real_studies = [s for s in studies if not s['patient_name'].startswith('PhilipsService')]
        logger.info(f'XAVIA sync: {len(real_studies)} studies found')
        
        db = SessionLocal()
        try:
            for xavia_study in real_studies:
                # ... lógica de sync (ver app/main.py)
                pass
            db.commit()
        finally:
            db.close()
    except Exception as e:
        logger.error(f'XAVIA sync error: {e}')
    
    import time
    time.sleep(60)
"
Restart=on-failure
RestartSec=30
User=root

[Install]
WantedBy=multi-user.target
EOF
    
    systemctl daemon-reload
    log "Servicios systemd creados"
}

setup_cron() {
    log "Configurando cron jobs..."
    cat > /etc/cron.d/radreport <<'EOF'
# RadReport automated tasks
SHELL=/bin/bash
PATH=/usr/local/sbin:/usr/local/bin:/sbin:/bin:/usr/sbin:/usr/bin
MAILTO=root

# Backup diario a las 02:00
0 2 * * * root /opt/radreport/scripts/backup.sh >> /var/log/radreport/backup.log 2>&1

# Limpieza logs semanal (domingos 03:00)
0 3 * * 0 root find /var/log/radreport -name "*.log" -mtime +30 -delete

# Verificación licencia cada 6 horas
0 */6 * * * root /opt/radreport/scripts/check_license.sh >> /var/log/radreport/license.log 2>&1

# Rotación logs Docker (diario 04:00)
0 4 * * * root docker system prune -f --volumes --filter "until=168h" >> /var/log/radreport/docker-prune.log 2>&1
EOF
    log "Cron jobs configurados"
}

create_backup_script() {
    log "Creando script de backup..."
    mkdir -p /opt/radreport/scripts
    cat > /opt/radreport/scripts/backup.sh <<'EOF'
#!/bin/bash
# RadReport Backup Script
set -euo pipefail

BACKUP_DIR="/opt/radreport/backups"
DATE=$(date '+%Y%m%d_%H%M%S')
BACKUP_NAME="radreport_${DATE}"
BACKUP_PATH="${BACKUP_DIR}/${BACKUP_NAME}"
RETENTION_DAYS=30

mkdir -p "${BACKUP_PATH}"

log() { echo "[$(date '+%H:%M:%S')] $*"; }

log "Iniciando backup: ${BACKUP_NAME}"

# 1. Database dump
log "Dumping PostgreSQL..."
docker compose exec -T postgres pg_dump -U radreport -d radreport --no-owner --no-acl | gzip > "${BACKUP_PATH}/db_dump.sql.gz"

# 2. Storage volume (PDFs, templates, etc.)
log "Backing up storage volume..."
docker run --rm -v radreport_storage_data:/data -v "${BACKUP_PATH}:/backup" alpine tar czf /backup/storage.tar.gz -C /data .

# 3. Licenses & configs
log "Backing up licenses and configs..."
docker compose exec -T backend python -c "
import json
from app.database import SessionLocal
from app.models import License, SystemConfig
db = SessionLocal()
try:
    licenses = db.query(License).all()
    configs = db.query(SystemConfig).all()
    data = {
        'licenses': [{'id': str(l.id), 'hospital_name': l.hospital_name, 'hospital_code': l.hospital_code, 'license_key': l.license_key, 'issued_at': l.issued_at.isoformat(), 'expires_at': l.expires_at.isoformat(), 'status': l.status.value, 'max_users': l.max_users, 'max_studies_per_month': l.max_studies_per_month, 'modules_enabled': l.modules_enabled, 'hardware_id': l.hardware_id, 'signature': l.signature} for l in licenses],
        'configs': [{'key': c.key, 'value': c.value, 'value_type': c.value_type, 'description': c.description, 'category': c.category, 'is_sensitive': c.is_sensitive, 'editable': c.editable} for c in configs]
    }
    print(json.dumps(data))
finally:
    db.close()
" > "${BACKUP_PATH}/licenses_configs.json"

# 4. Environment (sin secrets)
log "Backing up environment (sanitized)..."
grep -v -E '(PASSWORD|SECRET|KEY|PRIVATE)' /opt/radreport/.env > "${BACKUP_PATH}/env.sanitized" || true

# 5. Create manifest
cat > "${BACKUP_PATH}/MANIFEST.txt" <<MANIFEST
RadReport Backup
Date: $(date '+%Y-%m-%d %H:%M:%S')
Version: $(cat /opt/radreport/app/VERSION 2>/dev/null || cat /opt/radreport/app/backend/version.txt 2>/dev/null || echo "unknown")
Host: $(hostname)
Contents:
- db_dump.sql.gz (PostgreSQL dump)
- storage.tar.gz (Storage volume)
- licenses_configs.json (Licenses & SystemConfig)
- env.sanitized (Environment variables without secrets)
MANIFEST

# 6. Compress all
log "Compressing backup..."
cd "${BACKUP_DIR}"
tar czf "${BACKUP_NAME}.tar.gz" "${BACKUP_NAME}"
rm -rf "${BACKUP_PATH}"

# 7. Cleanup old backups
log "Cleaning up backups older than ${RETENTION_DAYS} days..."
find "${BACKUP_DIR}" -name "radreport_*.tar.gz" -mtime +${RETENTION_DAYS} -delete

log "Backup completado: ${BACKUP_DIR}/${BACKUP_NAME}.tar.gz"
log "Tamaño: $(du -h ${BACKUP_DIR}/${BACKUP_NAME}.tar.gz | cut -f1)"
EOF
    chmod +x /opt/radreport/scripts/backup.sh
    log "Script backup.sh creado"
}

create_restore_script() {
    log "Creando script de restore..."
    cat > /opt/radreport/scripts/restore.sh <<'EOF'
#!/bin/bash
# RadReport Restore Script
set -euo pipefail

BACKUP_DIR="/opt/radreport/backups"

if [[ $# -ne 1 ]]; then
    echo "Uso: $0 <backup_file.tar.gz>"
    echo "Backups disponibles:"
    ls -lh "${BACKUP_DIR}"/radreport_*.tar.gz 2>/dev/null || echo "No hay backups"
    exit 1
fi

BACKUP_FILE="$1"
if [[ ! -f "${BACKUP_FILE}" ]]; then
    echo "Archivo no encontrado: ${BACKUP_FILE}"
    exit 1
fi

log() { echo "[$(date '+%H:%M:%S')] $*"; }
confirm() { read -p "$1 (y/N): " -n 1 -r; echo; [[ \$REPLY =~ ^[Yy]$ ]]; }

log "Restaurando desde: ${BACKUP_FILE}"

if ! confirm "¿Esta operación detendrá los servicios y sobrescribirá la base de datos. Continuar?"; then
    log "Cancelado por usuario"
    exit 1
fi

# 1. Stop services
log "Deteniendo servicios..."
cd /opt/radreport
docker compose stop backend frontend nginx

# 2. Extract backup
TEMP_DIR=$(mktemp -d)
log "Extrayendo backup en ${TEMP_DIR}..."
tar xzf "${BACKUP_FILE}" -C "${TEMP_DIR}"
BACKUP_NAME=$(basename "${BACKUP_FILE}" .tar.gz)
EXTRACT_DIR="${TEMP_DIR}/${BACKUP_NAME}"

# 3. Restore database
log "Restaurando base de datos..."
if [[ -f "${EXTRACT_DIR}/db_dump.sql.gz" ]]; then
    gunzip -c "${EXTRACT_DIR}/db_dump.sql.gz" | docker compose exec -T postgres psql -U radreport -d radreport
else
    log "ERROR: No se encontró db_dump.sql.gz"
    exit 1
fi

# 4. Restore storage volume
log "Restaurando storage volume..."
if [[ -f "${EXTRACT_DIR}/storage.tar.gz" ]]; then
    docker run --rm -v radreport_storage_data:/data -v "${EXTRACT_DIR}:/backup" alpine tar xzf /backup/storage.tar.gz -C /data
else
    log "WARNING: No se encontró storage.tar.gz"
fi

# 5. Restore licenses & configs
log "Restaurando licencias y configuraciones..."
if [[ -f "${EXTRACT_DIR}/licenses_configs.json" ]]; then
    docker compose exec -T backend python -c "
import json
from app.database import SessionLocal
from app.models import License, SystemConfig, LicenseStatus
from datetime import datetime
from uuid import UUID

db = SessionLocal()
try:
    with open('/backup/licenses_configs.json') as f:
        data = json.load(f)
    
    # Licenses
    for l in data.get('licenses', []):
        existing = db.query(License).filter(License.id == UUID(l['id'])).first()
        if existing:
            for k, v in l.items():
                if k == 'issued_at' or k == 'expires_at':
                    v = datetime.fromisoformat(v)
                elif k == 'status':
                    v = LicenseStatus(v)
                setattr(existing, k, v)
        else:
            license_obj = License(
                id=UUID(l['id']),
                hospital_name=l['hospital_name'],
                hospital_code=l['hospital_code'],
                license_key=l['license_key'],
                issued_at=datetime.fromisoformat(l['issued_at']),
                expires_at=datetime.fromisoformat(l['expires_at']),
                status=LicenseStatus(l['status']),
                max_users=l['max_users'],
                max_studies_per_month=l['max_studies_per_month'],
                modules_enabled=l['modules_enabled'],
                hardware_id=l['hardware_id'],
                signature=l['signature']
            )
            db.add(license_obj)
    
    # Configs
    for c in data.get('configs', []):
        existing = db.query(SystemConfig).filter(SystemConfig.key == c['key']).first()
        if existing:
            existing.value = c['value']
            existing.value_type = c['value_type']
            existing.description = c['description']
            existing.category = c['category']
            existing.is_sensitive = c['is_sensitive']
            existing.editable = c['editable']
        else:
            config_obj = SystemConfig(**c)
            db.add(config_obj)
    
    db.commit()
    print('Licencias y configs restaurados')
finally:
    db.close()
" -v "${EXTRACT_DIR}:/backup"
fi

# 6. Cleanup
rm -rf "${TEMP_DIR}"

# 7. Restart services
log "Reiniciando servicios..."
docker compose up -d

log "Restauración completada. Verificar health check:"
log "  curl https://radreport.hospital.local/health"
EOF
    chmod +x /opt/radreport/scripts/restore.sh
    log "Script restore.sh creado"
}

create_update_script() {
    log "Creando script de actualización..."
    cat > /opt/radreport/scripts/update.sh <<'EOF'
#!/bin/bash
# RadReport Update Script
set -euo pipefail

cd /opt/radreport

log() { echo "[$(date '+%H:%M:%S')] $*"; }

log "=== RadReport Update ==="

# 1. Backup previo
log "Paso 1: Backup previo..."
./scripts/backup.sh

# 2. Pull imágenes nuevas
log "Paso 2: Descargando imágenes actualizadas..."
docker compose pull

# 3. Verificar migraciones pendientes
log "Paso 3: Verificando migraciones de base de datos..."
CURRENT=$(docker compose exec -T backend alembic current 2>/dev/null | head -1)
HEAD=$(docker compose exec -T backend alembic heads 2>/dev/null | head -1)
log "Migración actual: ${CURRENT}"
log "Migración head: ${HEAD}"

if [[ "${CURRENT}" != "${HEAD}" ]]; then
    log "Paso 4: Aplicando migraciones..."
    docker compose exec -T backend alembic upgrade head
else
    log "Paso 4: Base de datos actualizada, sin migraciones pendientes"
fi

# 5. Reiniciar servicios
log "Paso 5: Reiniciando servicios..."
docker compose up -d --remove-orphans --force-recreate

# 6. Verificar health
log "Paso 6: Verificando health check..."
sleep 10
for i in {1..6}; do
    if curl -sf http://localhost/health >/dev/null; then
        log "Health check OK"
        break
    fi
    log "Esperando salud... (intento $i/6)"
    sleep 10
done

if ! curl -sf http://localhost/health >/dev/null; then
    log "ERROR: Health check falló tras actualización"
    log "Revisar logs: docker compose logs backend"
    exit 1
fi

log "=== Actualización completada con éxito ==="
log "Versión actual: $(curl -s http://localhost/health | jq -r .version 2>/dev/null || echo 'unknown')"
EOF
    chmod +x /opt/radreport/scripts/update.sh
    log "Script update.sh creado"
}

create_diagnostico_script() {
    log "Creando script de diagnóstico..."
    cat > /opt/radreport/scripts/diagnostico.sh <<'EOF'
#!/bin/bash
# RadReport Diagnostic Script
set -euo pipefail

cd /opt/radreport

log() { echo "[$(date '+%H:%M:%S')] $*"; }
section() { echo -e "\n=== $* ==="; }

section "SISTEMA"
echo "Hostname: $(hostname)"
echo "OS: $(cat /etc/os-release | grep PRETTY_NAME | cut -d= -f2 | tr -d '\"')"
echo "Kernel: $(uname -r)"
echo "Uptime: $(uptime -p)"
echo "Fecha/Hora: $(date)"
echo "Timezone: $(cat /etc/timezone 2>/dev/null || timedatectl | grep 'Time zone')"

section "RECURSOS"
echo "CPU: $(nproc) cores"
echo "Memoria: $(free -h | grep Mem | awk '{print $3 "/" $2}')"
echo "Disco /: $(df -h / | tail -1 | awk '{print $3 "/" $2 " (" $5 ")"}')"
echo "Disco /opt/radreport: $(df -h /opt/radreport | tail -1 | awk '{print $3 "/" $2 " (" $5 ")"}')"
echo "Disco /var/lib/radreport: $(df -h /var/lib/radreport 2>/dev/null | tail -1 | awk '{print $3 "/" $2 " (" $5 ")"}' || echo 'N/A')"

section "DOCKER"
docker version --format '{{.Server.Version}}' 2>/dev/null || echo "Docker no disponible"
docker compose version 2>/dev/null || echo "Docker Compose no disponible"
echo "Contenedores:"
docker ps --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}" 2>/dev/null || echo "No se pueden listar contenedores"

section "SERVICIOS SYSTEMCTL"
for svc in radreport-mwl radreport-hl7 radreport-xavia-sync; do
    systemctl is-active "$svc" 2>/dev/null && echo "$svc: ACTIVO" || echo "$svc: INACTIVO"
done

section "HEALTH CHECKS"
echo "Backend API:"
curl -sf http://localhost:8000/health | jq . 2>/dev/null || curl -sf http://localhost:8000/health 2>/dev/null || echo "  FALLO: No responde"
echo "Frontend:"
curl -sf http://localhost/health 2>/dev/null | head -1 || echo "  FALLO: No responde"
echo "Nginx:"
curl -sf http://localhost/health 2>/dev/null | head -1 || echo "  FALLO: No responde"

section "BASE DE DATOS"
if docker compose exec -T postgres pg_isready -U radreport -d radreport 2>/dev/null; then
    echo "PostgreSQL: ACEPTANDO CONEXIONES"
    docker compose exec -T postgres psql -U radreport -d radreport -t -c "SELECT count(*) FROM studies;" 2>/dev/null | xargs -I{} echo "  Estudios totales: {}"
    docker compose exec -T postgres psql -U radreport -d radreport -t -c "SELECT count(*) FROM users;" 2>/dev/null | xargs -I{} echo "  Usuarios: {}"
    docker compose exec -T postgres psql -U radreport -d radreport -t -c "SELECT count(*) FROM patients;" 2>/dev/null | xargs -I{} echo "  Pacientes: {}"
else
    echo "PostgreSQL: NO DISPONIBLE"
fi

section "REDIS"
if docker compose exec -T redis redis-cli -a "${REDIS_PASSWORD}" ping 2>/dev/null | grep -q PONG; then
    echo "Redis: PONG"
    docker compose exec -T redis redis-cli -a "${REDIS_PASSWORD}" info memory 2>/dev/null | grep used_memory_human | xargs -I{} echo "  Memoria: {}"
else
    echo "Redis: NO DISPONIBLE"
fi

section "LICENCIA"
docker compose exec -T backend python -c "
from app.services.license import get_license_manager
mgr = get_license_manager()
status = mgr.check_license_validity()
import json
print(json.dumps(status, indent=2, default=str))
" 2>/dev/null || echo "  Error consultando licencia"

section "CONFIGURACIÓN SERVIDORES"
docker compose exec -T backend python -c "
from app.services.license import SystemConfigManager
configs = SystemConfigManager.get_all()
for cat, vals in configs.items():
    print(f'  {cat.upper()}:')
    for k, v in vals.items():
        val = v['value']
        if v['is_sensitive']:
            val = '***'
        print(f'    {k} = {val} ({v[\"type\"]})')
" 2>/dev/null || echo "  Error consultando configs"

section "CONECTIVIDAD EXTERNA"
for host_port in "172.16.1.10:104 XAVIA" "172.16.1.8:11112 IMEDIG"; do
    hp=($host_port)
    if timeout 3 bash -c "cat < /dev/null > /dev/tcp/${hp[0]}/${hp[1]}" 2>/dev/null; then
        echo "  ${hp[1]} (${hp[0]}:${hp[1]}): ALCANZABLE"
    else
        echo "  ${hp[1]} (${hp[0]}:${hp[1]}): NO ALCANZABLE"
    fi
done

section "PUERTOS ESCUCHANDO"
ss -tlnp 2>/dev/null | grep -E '(80|443|8000|2575|104|11112|5432|6379)' | while read line; do
    echo "  $line"
done

section "LOGS RECIENTES (últimas 20 líneas)"
for svc in backend frontend nginx postgres redis; do
    echo "--- $svc ---"
    docker compose logs --tail=5 "$svc" 2>/dev/null | tail -5 || echo "  (sin logs)"
done

section "ESPACIO EN BACKUPS"
ls -lh /opt/radreport/backups/radreport_*.tar.gz 2>/dev/null | tail -5 || echo "  Sin backups"

section "VERSION"
if [[ -f /opt/radreport/app/VERSION ]]; then
    cat /opt/radreport/app/VERSION
elif [[ -f /opt/radreport/app/backend/version.txt ]]; then
    cat /opt/radreport/app/backend/version.txt
else
    echo "Desconocida"
fi

echo -e "\n=== DIAGNÓSTICO COMPLETADO ==="
EOF
    chmod +x /opt/radreport/scripts/diagnostico.sh
    log "Script diagnostico.sh creado"
}

create_license_check_script() {
    log "Creando script de verificación de licencia..."
    cat > /opt/radreport/scripts/check_license.sh <<'EOF'
#!/bin/bash
# License check - runs via cron
cd /opt/radreport
docker compose exec -T backend python -c "
from app.services.license import get_license_manager
mgr = get_license_manager()
status = mgr.check_license_validity()
if not status['valid']:
    print(f'ALERTA LICENCIA: {status[\"message\"]}')
    print(f'Días restantes: {status[\"days_remaining\"]}')
    exit(1)
else:
    if status['days_remaining'] < 30:
        print(f'ADVERTENCIA: Licencia expira en {status[\"days_remaining\"]} días')
    print('Licencia OK')
"
EOF
    chmod +x /opt/radreport/scripts/check_license.sh
    log "Script check_license.sh creado"
}

main() {
    log "=== RadReport Installer v0.1.0 ==="
    log "Modo: $MODE"
    
    check_root
    check_os
    install_dependencies
    install_docker
    install_docker_compose
    setup_directories
    generate_secrets
    create_env_file
    copy_project_files
    create_docker_compose
    create_nginx_conf
    create_ssl_certs
    create_systemd_services
    setup_cron
    create_backup_script
    create_restore_script
    create_update_script
    create_diagnostico_script
    create_license_check_script
    
    log "=== Instalación base completada ==="
    log ""
    log "PRÓXIMOS PASOS:"
    log "1. Editar /opt/radreport/.env con IPs reales de XAVIA/IMEDIG"
    log "2. Reemplazar certificados SSL en /opt/radreport/certs/ por válidos"
    log "3. Levantar servicios: cd /opt/radreport && docker compose up -d"
    log "4. Verificar: curl http://localhost/health"
    log "5. Inicializar licencia vía API (ver INSTALACION.md)"
    log "6. Habilitar servicios systemd: systemctl enable --now radreport-mwl radreport-hl7"
    log ""
    log "Scripts disponibles en /opt/radreport/scripts/:"
    log "  ./backup.sh      - Backup completo"
    log "  ./restore.sh     - Restaurar backup"
    log "  ./update.sh      - Actualizar versión"
    log "  ./diagnostico.sh - Diagnóstico completo"
    log "  ./check_license.sh - Verificar licencia"
}

main "$@"