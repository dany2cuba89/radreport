#!/usr/bin/env python3
"""
Generador de licencias RadReport - CLI para proveedores

Genera una licencia firmada (payload + firma) que puede ser importada
vía API POST /api/v1/licenses o ingresada manualmente en la UI admin.

Uso: 
  python generate_license.py --hospital "Hospital X" --code HOSPX --days 365
  python generate_license.py --hospital "Hospital Y" --code HOSPY --hardware-auto --output license.json
"""
import argparse
import json
import os
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

# Read version from root VERSION file
ROOT_DIR = Path(__file__).resolve().parents[1]
VERSION_FILE = ROOT_DIR / "VERSION"
GENERATOR_VERSION = VERSION_FILE.read_text().strip() if VERSION_FILE.exists() else "0.1.0"

# Set dummy env vars BEFORE importing backend modules (to avoid validation errors)
os.environ.setdefault("SECRET_KEY", "dev-secret-change-in-production")
os.environ.setdefault("DEBUG", "true")

# Asegurar que podemos importar del backend
sys.path.insert(0, str(Path(__file__).parent.parent / "backend"))

from app.services.license import LicenseManager, LicensePayload


def generate_hardware_id() -> str:
    """Genera un hardware ID basado en info del sistema (opcional)."""
    import platform
    import hashlib
    data = f"{platform.node()}{platform.processor()}{platform.machine()}".encode()
    return hashlib.sha256(data).hexdigest()[:32]


def main():
    parser = argparse.ArgumentParser(
        description="Generador de licencias comerciales RadReport",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Ejemplos:
  python generate_license.py --hospital "Hospital Arnaldo Milián Castro" --code HAMC
  python generate_license.py --hospital "Hospital X" --code HOSPX --days 730 --max-users 100 --modules core,hl7,dicom,pwa,minseap
  python generate_license.py --hospital "Hospital Y" --code HOSPY --hardware-auto --output license.json

La salida JSON contiene:
  - license_key: payload codificado en Base64URL (para campo "license_key" en API)
  - signature: firma RSA-PSS-SHA256 en Base64 (para campo "signature" en API)
  - payload: datos de la licencia (para verificación)

Para importar en el hospital:
  POST /api/v1/licenses con {license_key, signature, hospital_name, hospital_code, ...}
  O en UI: Settings → Licencia → (futuro botón "Importar")
        """
    )
    
    parser.add_argument("--hospital", "-n", required=True, help="Nombre del hospital")
    parser.add_argument("--code", "-c", required=True, help="Código corto del hospital (ej: HAMC)")
    parser.add_argument("--email", "-e", help="Email de contacto")
    parser.add_argument("--phone", "-p", help="Teléfono de contacto")
    parser.add_argument("--days", "-d", type=int, default=365, help="Días de vigencia (default: 365)")
    parser.add_argument("--max-users", "-u", type=int, default=50, help="Máximo usuarios concurrentes (default: 50)")
    parser.add_argument("--max-studies", "-s", type=int, default=10000, help="Máximo estudios/mes (default: 10000)")
    parser.add_argument("--modules", "-m", default="core,hl7,dicom,pwa", help="Módulos habilitados separados por coma (default: core,hl7,dicom,pwa)")
    parser.add_argument("--hardware", help="Hardware ID específico (opcional)")
    parser.add_argument("--hardware-auto", action="store_true", help="Generar hardware ID automáticamente")
    parser.add_argument("--private-key", "-k", help="Ruta a clave privada PEM (default: backend/certs/license_private.pem)")
    parser.add_argument("--output", "-o", help="Archivo de salida JSON (default: stdout)")
    
    args = parser.parse_args()
    
    # Resolver ruta clave privada
    if args.private_key:
        private_key_path = Path(args.private_key)
    else:
        private_key_path = Path(__file__).parent.parent / "backend" / "certs" / "license_private.pem"
    
    if not private_key_path.exists():
        print(f"❌ Error: Clave privada no encontrada en {private_key_path}", file=sys.stderr)
        print("   Genera una con: openssl genrsa -out license_private.pem 2048", file=sys.stderr)
        sys.exit(1)
    
    # Hardware ID
    hardware_id = None
    if args.hardware:
        hardware_id = args.hardware
    elif args.hardware_auto:
        hardware_id = generate_hardware_id()
        print(f"🔧 Hardware ID generado: {hardware_id}", file=sys.stderr)
    
    # Módulos
    modules = [mod.strip() for mod in args.modules.split(",") if mod.strip()]
    valid_modules = {"core", "hl7", "dicom", "pwa", "minseap"}
    invalid = set(modules) - valid_modules
    if invalid:
        print(f"⚠️  Módulos desconocidos (se ignorarán): {', '.join(invalid)}", file=sys.stderr)
        modules = [mod for mod in modules if mod in valid_modules]
    
    # Fechas
    issued_at = datetime.now(timezone.utc)
    expires_at = issued_at + timedelta(days=args.days)
    
    # Crear payload
    payload = LicensePayload(
        hospital_name=args.hospital,
        hospital_code=args.code,
        issued_at=issued_at,
        expires_at=expires_at,
        max_users=args.max_users,
        max_studies_per_month=args.max_studies,
        modules_enabled=modules,
        hardware_id=hardware_id,
    )
    
    # Firmar con LicenseManager (usa la clave privada configurada)
    # Creamos un manager temporal con la clave privada especificada
    from cryptography.hazmat.primitives import serialization
    
    with open(private_key_path, "rb") as f:
        private_key_pem = f.read()
    
    # Crear LicenseManager y reemplazar su clave privada
    mgr = LicenseManager()
    mgr._private_key = serialization.load_pem_private_key(private_key_pem, password=None)
    mgr._public_key = mgr._private_key.public_key()
    
    # Generar license_key (base64url del payload JSON)
    import base64
    payload_json = payload.to_json().encode()
    license_key = base64.urlsafe_b64encode(payload_json).decode().rstrip('=')
    
    # Firmar
    signature_b64 = mgr.sign_payload(payload)
    
    # Preparar salida
    output = {
        "license_key": license_key,
        "signature": signature_b64,
        "payload": payload.to_dict(),
        "metadata": {
            "generated_at": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
            "generator_version": GENERATOR_VERSION,
        }
    }
    
    result = json.dumps(output, indent=2, ensure_ascii=False)
    
    if args.output:
        with open(args.output, "w") as f:
            f.write(result)
        print(f"✅ Licencia guardada en: {args.output}", file=sys.stderr)
    else:
        print(result)
    
    # Resumen
    print(f"\n📋 Resumen:", file=sys.stderr)
    print(f"   Hospital: {args.hospital} ({args.code})", file=sys.stderr)
    print(f"   Válida hasta: {expires_at.strftime('%d/%m/%Y')}", file=sys.stderr)
    print(f"   Usuarios máx: {args.max_users}", file=sys.stderr)
    print(f"   Estudios/mes: {args.max_studies:,}", file=sys.stderr)
    print(f"   Módulos: {', '.join(modules)}", file=sys.stderr)
    if hardware_id:
        print(f"   Hardware ID: {hardware_id}", file=sys.stderr)
    print(f"\n💡 Para importar en el hospital:", file=sys.stderr)
    print(f"   POST /api/v1/licenses con license_key + signature + datos del hospital", file=sys.stderr)
    print(f"   O usar la UI admin cuando tenga botón 'Importar licencia'", file=sys.stderr)


if __name__ == "__main__":
    main()