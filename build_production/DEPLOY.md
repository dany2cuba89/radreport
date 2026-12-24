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
