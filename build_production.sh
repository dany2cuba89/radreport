#!/usr/bin/env bash
# ============================================================
# RadReport - Production Build Script (Obfuscated)
# Genera una versión ofuscada lista para distribución/venta
# ============================================================
set -euo pipefail

PROJECT_ROOT="/media/dany/SALVAS/proyectos/radreport"
BUILD_DIR="$PROJECT_ROOT/build_production"
FRONTEND_DIR="$PROJECT_ROOT/frontend"
BACKEND_DIR="$PROJECT_ROOT/backend"

echo "🔨 Iniciando build de producción ofuscado..."
echo "=============================================="

# Limpiar build anterior
rm -rf "$BUILD_DIR"
mkdir -p "$BUILD_DIR"

# ============================================================
# 1. FRONTEND - Build ofuscado con Vite + javascript-obfuscator
# ============================================================
echo ""
echo "📦 [1/3] Building frontend (ofuscado)..."
cd "$FRONTEND_DIR"
pnpm run build

# Copiar frontend build a directorio de producción
mkdir -p "$BUILD_DIR/frontend"
cp -r dist/* "$BUILD_DIR/frontend/"
echo "✅ Frontend copiado a $BUILD_DIR/frontend"

# ============================================================
# 2. BACKEND - Obfuscation con PyArmor
# ============================================================
echo ""
echo "🔒 [2/3] Obfuscating backend (PyArmor)..."
cd "$BACKEND_DIR"
source venv/bin/activate

# Obfuscar todo el módulo app
pyarmor gen --output "$BUILD_DIR/backend" -r app

# Copiar archivos no-Python necesarios
cp -r certs "$BUILD_DIR/backend/" 2>/dev/null || true
cp -r alembic "$BUILD_DIR/backend/" 2>/dev/null || true
cp requirements.txt "$BUILD_DIR/backend/" 2>/dev/null || true
cp .env.example "$BUILD_DIR/backend/" 2>/dev/null || true

echo "✅ Backend ofuscado copiado a $BUILD_DIR/backend"

# ============================================================
# 3. CREAR PACKAGE DE DISTRIBUCIÓN
# ============================================================
echo ""
echo "📦 [3/3] Creando paquete de distribución..."

# Crear README de despliegue
cat > "$BUILD_DIR/DEPLOY.md" << 'EOF'
# RadReport - Despliegue en Producción (Versión Ofuscada)

## Estructura
```
radreport-prod/
├── frontend/          # Build ofuscado (Vite + javascript-obfuscator)
│   ├── index.html
│   └── assets/        # JS ofuscado (hex names, control flow flattening, dead code)
├── backend/           # Código ofuscado (PyArmor)
│   ├── app/           # Módulo completo ofuscado
│   ├── main.py        # Entry point ofuscado
│   ├── pyarmor_runtime_*/  # Runtime de PyArmor (requerido)
│   ├── certs/         # Certificados TLS
│   ├── alembic/       # Migraciones BD
│   └── requirements.txt
└── DEPLOY.md
```

## Requisitos del Servidor
- Python 3.11+ (igual que desarrollo)
- Node.js 18+ (solo para build, en prod sirve nginx + archivos estáticos)
- PostgreSQL 14+ / SQLite (según config)
- Redis (para cache de licencias y rate limiting)

## Despliegue Backend
```bash
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
# Configurar .env con variables de producción
cp .env.example .env
# Editar .env con valores reales
python -m alembic upgrade head
python main.py
```

## Despliegue Frontend
```bash
# Servir con nginx los archivos estáticos en frontend/
# Configurar proxy /api -> backend:8000
```

## Variables de Entorno Críticas (.env)
```
SECRET_KEY=           # Clave JWT única (32+ chars)
LICENSE_PRIVATE_KEY=  # Clave RSA privada (PEM) - OBLIGATORIA en prod
LICENSE_PUBLIC_KEY=   # Clave RSA pública (PEM) - OBLIGATORIA en prod
HL7_API_KEY_HASH=     # Hash bcrypt de la API key HL7
DEBUG=false
CORS_ALLOWED_ORIGINS=["https://tudominio.com"]
DATABASE_URL=postgresql://user:pass@host/db
REDIS_URL=redis://localhost:6379/0
```

## Notas de Seguridad
- El código está ofuscado (PyArmor + javascript-obfuscator)
- No hay credenciales hardcodeadas
- Las claves de licencia DEBEN configurarse en .env
- PyArmor requiere la misma arquitectura (linux.x86_64)
EOF

# Crear script de inicio rápido
cat > "$BUILD_DIR/start_production.sh" << 'EOF'
#!/usr/bin/env bash
# Quick start para producción
set -euo pipefail

cd "$(dirname "$0")/backend"

if [ ! -f ".env" ]; then
    echo "❌ Falta .env - copiar .env.example y configurar"
    exit 1
fi

source venv/bin/activate 2>/dev/null || {
    python -m venv venv
    source venv/bin/activate
    pip install -r requirements.txt
}

echo "🚀 Iniciando RadReport backend en puerto 8000..."
exec python main.py
EOF
chmod +x "$BUILD_DIR/start_production.sh"

# Verificar que el backend ofuscado funciona
echo ""
echo "🔍 Verificando backend ofuscado..."
cd "$BUILD_DIR/backend"
source "$BACKEND_DIR/venv/bin/activate"
python -c "
import sys
sys.path.insert(0, '.')
from app.main import app
print('✅ Backend ofuscado importa correctamente')
"

# Resumen final
echo ""
echo "=============================================="
echo "✅ BUILD DE PRODUCCIÓN COMPLETADO"
echo "=============================================="
echo ""
echo "📁 Directorio: $BUILD_DIR"
echo ""
echo "Estructura:"
find "$BUILD_DIR" -type f | head -30
echo ""
echo "📋 Para desplegar:"
echo "   1. Copiar $BUILD_DIR al servidor"
echo "   2. Configurar .env en backend/"
echo "   3. Ejecutar ./start_production.sh"
echo ""
echo "📄 Ver $BUILD_DIR/DEPLOY.md para detalles completos"
EOF
chmod +x /media/dany/SALVAS/proyectos/radreport/build_production.sh