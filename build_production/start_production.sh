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
