"""
License management service for RadReport commercial deployment.

Handles license generation, validation, and verification using RSA signatures.
"""
import json
import base64
import hmac
from datetime import datetime, timedelta, timezone
from typing import Optional, Dict, Any
from uuid import uuid4
from functools import lru_cache

from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.hazmat.primitives.asymmetric.utils import Prehashed

from app.config import get_settings
from app.database import SessionLocal
from app.models import License, LicenseStatus, SystemConfig


# License payload structure
class LicensePayload:
    """Structured license payload that gets signed."""

    def __init__(
        self,
        hospital_name: str,
        hospital_code: str,
        issued_at: datetime,
        expires_at: datetime,
        max_users: int = 50,
        max_studies_per_month: int = 10000,
        modules_enabled: Optional[list] = None,
        hardware_id: Optional[str] = None,
    ):
        self.hospital_name = hospital_name
        self.hospital_code = hospital_code
        self.issued_at = issued_at.isoformat()
        self.expires_at = expires_at.isoformat()
        self.max_users = max_users
        self.max_studies_per_month = max_studies_per_month
        self.modules_enabled = modules_enabled or ["core", "hl7", "dicom", "pwa"]
        self.hardware_id = hardware_id
        self.version = 1

    def to_dict(self) -> Dict[str, Any]:
        def _serialize(value):
            return value.isoformat() if isinstance(value, datetime) else value

        return {
            "hospital_name": self.hospital_name,
            "hospital_code": self.hospital_code,
            "issued_at": _serialize(self.issued_at),
            "expires_at": _serialize(self.expires_at),
            "max_users": self.max_users,
            "max_studies_per_month": self.max_studies_per_month,
            "modules_enabled": self.modules_enabled,
            "hardware_id": self.hardware_id,
            "version": self.version,
        }

    def to_json(self) -> str:
        return json.dumps(self.to_dict(), separators=(",", ":"), sort_keys=True)

    @classmethod
    def from_json(cls, json_str: str) -> "LicensePayload":
        data = json.loads(json_str)
        payload = cls.__new__(cls)
        for k, v in data.items():
            setattr(payload, k, v)
        # Convert back to datetime
        payload.issued_at = datetime.fromisoformat(payload.issued_at)
        payload.expires_at = datetime.fromisoformat(payload.expires_at)
        return payload


class LicenseManager:
    """Manages license generation and validation."""

    def __init__(self):
        self.settings = get_settings()
        self._private_key = None
        self._public_key = None
        self._load_keys()

    def _load_keys(self):
        """Load RSA keys from settings. REQUIRED in production."""
        private_key_pem = self.settings.license_private_key
        public_key_pem = self.settings.license_public_key

        if not private_key_pem or not public_key_pem:
            if not self.settings.debug:
                raise RuntimeError("LICENSE_PRIVATE_KEY and LICENSE_PUBLIC_KEY must be configured in production")
            # Development only: generate ephemeral keys
            import warnings
            warnings.warn("Using ephemeral RSA keys for development. Set LICENSE_PRIVATE_KEY and LICENSE_PUBLIC_KEY for production.")
            self._private_key = rsa.generate_private_key(
                public_exponent=65537,
                key_size=2048,
            )
        else:
            self._private_key = serialization.load_pem_private_key(
                private_key_pem.encode(), password=None
            )

        self._public_key = self._private_key.public_key()

    def get_public_key_pem(self) -> str:
        """Get public key in PEM format for distribution."""
        return self._public_key.public_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PublicFormat.SubjectPublicKeyInfo
        ).decode()

    def get_private_key_pem(self) -> str:
        """Get private key in PEM format (KEEP SECURE!)."""
        return self._private_key.private_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PrivateFormat.PKCS8,
            encryption_algorithm=serialization.NoEncryption()
        ).decode()

    def sign_payload(self, payload: LicensePayload) -> str:
        """Sign license payload with RSA-PSS."""
        message = payload.to_json().encode()
        signature = self._private_key.sign(
            message,
            padding.PSS(
                mgf=padding.MGF1(hashes.SHA256()),
                salt_length=padding.PSS.MAX_LENGTH
            ),
            hashes.SHA256()
        )
        return base64.b64encode(signature).decode()

    def verify_signature(self, payload: LicensePayload, signature_b64: str) -> bool:
        """Verify license signature."""
        try:
            message = payload.to_json().encode()
            signature = base64.b64decode(signature_b64)
            self._public_key.verify(
                signature,
                message,
                padding.PSS(
                    mgf=padding.MGF1(hashes.SHA256()),
                    salt_length=padding.PSS.MAX_LENGTH
                ),
                hashes.SHA256()
            )
            return True
        except Exception:
            return False

    def create_license(
        self,
        hospital_name: str,
        hospital_code: str,
        expires_in_days: int = 365,
        contact_email: Optional[str] = None,
        contact_phone: Optional[str] = None,
        max_users: int = 50,
        max_studies_per_month: int = 10000,
        modules_enabled: Optional[list] = None,
        hardware_id: Optional[str] = None,
    ) -> License:
        """Create a new license and save to database."""
        db = SessionLocal()
        try:
            issued_at = datetime.now(timezone.utc)
            expires_at = issued_at + timedelta(days=expires_in_days)

            payload = LicensePayload(
                hospital_name=hospital_name,
                hospital_code=hospital_code,
                issued_at=issued_at,
                expires_at=expires_at,
                max_users=max_users,
                max_studies_per_month=max_studies_per_month,
                modules_enabled=modules_enabled,
                hardware_id=hardware_id,
            )

            license_key = base64.urlsafe_b64encode(payload.to_json().encode()).decode().rstrip('=')
            signature = self.sign_payload(payload)

            license_obj = License(
                hospital_name=hospital_name,
                hospital_code=hospital_code,
                contact_email=contact_email,
                contact_phone=contact_phone,
                license_key=license_key,
                issued_at=issued_at,
                expires_at=expires_at,
                status=LicenseStatus.ACTIVE,
                max_users=max_users,
                max_studies_per_month=max_studies_per_month,
                modules_enabled=modules_enabled,
                signature=signature,
                hardware_id=hardware_id,
            )

            db.add(license_obj)
            db.commit()
            db.refresh(license_obj)
            return license_obj
        finally:
            db.close()

    def validate_license(self, license_key: str) -> tuple[bool, Optional[str], Optional[LicensePayload]]:
        """
        Validate a license key.
        Returns: (is_valid, error_message, payload)
        """
        try:
            # Decode license key
            padded = license_key + '=' * (-len(license_key) % 4)
            payload_json = base64.urlsafe_b64decode(padded).decode()
            payload = LicensePayload.from_json(payload_json)
        except Exception as e:
            return False, f"Clave de licencia inválida: {e}", None

        # Verify signature
        db = SessionLocal()
        try:
            license_obj = db.query(License).filter(License.license_key == license_key).first()
            if not license_obj:
                return False, "Licencia no encontrada en la base de datos", None

            if not self.verify_signature(payload, license_obj.signature or ""):
                return False, "Firma de licencia inválida", None

            # Check expiration
            now = datetime.now(timezone.utc)
            if payload.expires_at < now:
                # Update status in DB
                license_obj.status = LicenseStatus.EXPIRED
                db.commit()
                return False, f"Licencia expirada el {payload.expires_at.strftime('%d/%m/%Y')}", None

            if license_obj.status == LicenseStatus.REVOKED:
                return False, "Licencia revocada", None

            if license_obj.status == LicenseStatus.PENDING:
                license_obj.status = LicenseStatus.ACTIVE
                db.commit()

            # Check hardware binding if present
            if payload.hardware_id:
                current_hw = self._get_hardware_id()
                if current_hw != payload.hardware_id:
                    return False, "Licencia no válida para este hardware", None

            return True, None, payload
        finally:
            db.close()

    def _get_hardware_id(self) -> str:
        """Get unique hardware identifier.
        
        NOTE: This implementation uses platform info which is spoofable.
        For production hardware binding, use:
        - TPM/TPM2.0 attestation
        - Disk serial number (lsblk -o SERIAL)
        - MAC address of primary NIC (with caveats)
        - CPU ID (with caveats)
        - Cloud provider instance identity documents
        
        This method is kept for backward compatibility but should be
        replaced with a hardware-bound identity in production deployments.
        """
        import platform
        import hashlib
        info = f"{platform.node()}-{platform.processor()}-{platform.machine()}"
        return hashlib.sha256(info.encode()).hexdigest()[:32]

    def get_current_license(self) -> Optional[License]:
        """Get the currently active license from DB."""
        db = SessionLocal()
        try:
            return db.query(License).filter(
                License.status == LicenseStatus.ACTIVE
            ).order_by(License.expires_at.desc()).first()
        finally:
            db.close()

    def check_license_validity(self) -> Dict[str, Any]:
        """Check current license status for startup validation (uncached)."""
        return self._check_license_validity_uncached()

    def _check_license_validity_uncached(self) -> Dict[str, Any]:
        """Internal uncached license check."""
        license_obj = self.get_current_license()
        if not license_obj:
            return {
                "valid": False,
                "status": "no_license",
                "message": "No hay licencia configurada. Contacte al proveedor.",
                "days_remaining": 0,
            }

        is_valid, error, payload = self.validate_license(license_obj.license_key)
        if not is_valid:
            return {
                "valid": False,
                "status": license_obj.status.value,
                "message": error or "Licencia inválida",
                "days_remaining": 0,
                "id": str(license_obj.id),
                "hospital_name": license_obj.hospital_name,
                "expires_at": license_obj.expires_at.isoformat() if license_obj.expires_at else None,
            }

        days_remaining = (payload.expires_at - datetime.now(timezone.utc)).days

        return {
            "valid": True,
            "status": "active",
            "message": "Licencia válida",
            "days_remaining": days_remaining,
            "id": str(license_obj.id),
            "hospital_name": license_obj.hospital_name,
            "hospital_code": license_obj.hospital_code,
            "expires_at": license_obj.expires_at.isoformat(),
            "issued_at": license_obj.issued_at.isoformat(),
            "max_users": license_obj.max_users,
            "max_studies_per_month": license_obj.max_studies_per_month,
            "modules_enabled": license_obj.modules_enabled,
            "hardware_id": license_obj.hardware_id,
            "license_key": license_obj.license_key,
        }

    def get_cached_license_status(self) -> Dict[str, Any]:
        """Get license status with Redis caching (TTL from settings)."""
        # Import here to avoid circular imports
        try:
            import redis
            redis_client = redis.from_url(self.settings.redis_url, decode_responses=True)
            cache_key = "radreport:license:status"
            
            # Try cache first
            cached = redis_client.get(cache_key)
            if cached:
                import json
                return json.loads(cached)
        except Exception:
            # Redis unavailable, fall through to uncached
            pass

        # Uncached check
        result = self._check_license_validity_uncached()

        # Store in cache
        try:
            import redis
            import json
            redis_client = redis.from_url(self.settings.redis_url, decode_responses=True)
            redis_client.setex(
                "radreport:license:status",
                self.settings.license_cache_ttl,
                json.dumps(result)
            )
        except Exception:
            pass

        return result

    def invalidate_license_cache(self):
        """Invalidate license cache (call after renew/revoke)."""
        try:
            import redis
            redis_client = redis.from_url(self.settings.redis_url, decode_responses=True)
            redis_client.delete("radreport:license:status")
        except Exception:
            pass

    def renew_license(self, license_id: str, additional_days: int = 365) -> Optional[License]:
        """Renew an existing license."""
        db = SessionLocal()
        try:
            license_obj = db.query(License).filter(License.id == license_id).first()
            if not license_obj:
                return None

            # Extend expiration
            new_expires = license_obj.expires_at + timedelta(days=additional_days)
            license_obj.expires_at = new_expires
            license_obj.status = LicenseStatus.ACTIVE
            license_obj.updated_at = datetime.now(timezone.utc)

            # Re-sign with new expiration
            payload = LicensePayload(
                hospital_name=license_obj.hospital_name,
                hospital_code=license_obj.hospital_code,
                issued_at=license_obj.issued_at,
                expires_at=new_expires,
                max_users=license_obj.max_users,
                max_studies_per_month=license_obj.max_studies_per_month,
                modules_enabled=license_obj.modules_enabled,
                hardware_id=license_obj.hardware_id,
            )
            license_obj.signature = self.sign_payload(payload)

            db.commit()
            db.refresh(license_obj)
            
            # Invalidate cache
            self.invalidate_license_cache()
            
            return license_obj
        finally:
            db.close()


# Global license manager instance
_license_manager: Optional[LicenseManager] = None


def get_license_manager() -> LicenseManager:
    global _license_manager
    if _license_manager is None:
        _license_manager = LicenseManager()
    return _license_manager


# System Configuration Manager
class SystemConfigManager:
    """Manages system configuration for external servers."""

    DEFAULT_CONFIGS = {
        # XAVIA PACS
        "xavia.host": {"value": "172.16.1.10", "type": "string", "desc": "IP del servidor XAVIA PACS", "category": "xavia"},
        "xavia.port": {"value": "104", "type": "int", "desc": "Puerto DICOM de XAVIA (Worklist SCP)", "category": "xavia"},
        "xavia.ae_title": {"value": "XAVIA", "type": "string", "desc": "AE Title de XAVIA", "category": "xavia"},
        "xavia.calling_ae": {"value": "RADREPORT", "type": "string", "desc": "AE Title de RadReport para conectar a XAVIA", "category": "xavia"},

        # IMEDIG PACS
        "imedig.host": {"value": "172.16.1.8", "type": "string", "desc": "IP del servidor IMEDIG PACS", "category": "imedig"},
        "imedig.port": {"value": "11112", "type": "int", "desc": "Puerto DICOM de IMEDIG", "category": "imedig"},
        "imedig.ae_title": {"value": "IMEDIG", "type": "string", "desc": "AE Title de IMEDIG", "category": "imedig"},
        "imedig.calling_ae": {"value": "RADREPORT", "type": "string", "desc": "AE Title de RadReport para conectar a IMEDIG", "category": "imedig"},

        # HL7 MLLP
        "hl7.host": {"value": "0.0.0.0", "type": "string", "desc": "IP de escucha HL7 MLLP", "category": "hl7"},
        "hl7.port": {"value": "2575", "type": "int", "desc": "Puerto HL7 MLLP", "category": "hl7"},
        "hl7.ack_timeout": {"value": "5", "type": "int", "desc": "Timeout ACK HL7 (segundos)", "category": "hl7"},

        # DICOM Storage SCP (receiving images)
        "dicom.storage.host": {"value": "0.0.0.0", "type": "string", "desc": "IP de escucha DICOM Storage SCP", "category": "dicom"},
        "dicom.storage.port": {"value": "11112", "type": "int", "desc": "Puerto DICOM Storage SCP", "category": "dicom"},
        "dicom.storage.ae_title": {"value": "RADREPORT_STORAGE", "type": "string", "desc": "AE Title Storage SCP", "category": "dicom"},

        # MWL SCP (Worklist)
        "dicom.mwl.host": {"value": "0.0.0.0", "type": "string", "desc": "IP de escucha MWL SCP", "category": "dicom"},
        "dicom.mwl.port": {"value": "104", "type": "int", "desc": "Puerto MWL SCP", "category": "dicom"},
        "dicom.mwl.ae_title": {"value": "RADREPORT_MWL", "type": "string", "desc": "AE Title MWL SCP", "category": "dicom"},

        # General
        "general.timezone": {"value": "America/Havana", "type": "string", "desc": "Zona horaria del hospital", "category": "general"},
        "general.hospital_name": {"value": "Hospital", "type": "string", "desc": "Nombre del hospital", "category": "general"},
        "general.hospital_code": {"value": "HOSP", "type": "string", "desc": "Código único del hospital", "category": "general"},
    }

    @classmethod
    def init_defaults(cls):
        """Initialize default configuration values in database."""
        db = SessionLocal()
        try:
            for key, config in cls.DEFAULT_CONFIGS.items():
                existing = db.query(SystemConfig).filter(SystemConfig.key == key).first()
                if not existing:
                    db.add(SystemConfig(
                        key=key,
                        value=config["value"],
                        value_type=config["type"],
                        description=config["desc"],
                        category=config["category"],
                        editable=True,
                    ))
            db.commit()
        finally:
            db.close()

    @classmethod
    def get_config(cls, key: str, default: Any = None) -> Any:
        """Get a configuration value with type conversion."""
        db = SessionLocal()
        try:
            config = db.query(SystemConfig).filter(SystemConfig.key == key).first()
            if not config:
                return default

            value = config.value
            if value is None:
                return default

            # Type conversion
            if config.value_type == "int":
                return int(value)
            elif config.value_type == "bool":
                return value.lower() in ("true", "1", "yes", "on")
            elif config.value_type == "json":
                import json
                return json.loads(value)
            return value
        finally:
            db.close()

    @classmethod
    def get_category(cls, category: str) -> Dict[str, Any]:
        """Get all configs for a category."""
        db = SessionLocal()
        try:
            configs = db.query(SystemConfig).filter(SystemConfig.category == category).all()
            result = {}
            for c in configs:
                value = c.value
                if value is not None:
                    if c.value_type == "int":
                        value = int(value)
                    elif c.value_type == "bool":
                        value = value.lower() in ("true", "1", "yes", "on")
                    elif c.value_type == "json":
                        import json
                        value = json.loads(value)
                result[c.key] = {
                    "value": value,
                    "type": c.value_type,
                    "description": c.description,
                    "editable": c.editable,
                    "is_sensitive": c.is_sensitive,
                }
            return result
        finally:
            db.close()

    @classmethod
    def get_all(cls) -> Dict[str, Dict[str, Any]]:
        """Get all configurations grouped by category."""
        db = SessionLocal()
        try:
            configs = db.query(SystemConfig).all()
            result = {}
            for c in configs:
                if c.category not in result:
                    result[c.category] = {}
                value = c.value
                if value is not None:
                    if c.value_type == "int":
                        value = int(value)
                    elif c.value_type == "bool":
                        value = value.lower() in ("true", "1", "yes", "on")
                    elif c.value_type == "json":
                        import json
                        value = json.loads(value)
                result[c.category][c.key] = {
                    "value": value,
                    "type": c.value_type,
                    "description": c.description,
                    "editable": c.editable,
                    "is_sensitive": c.is_sensitive,
                }
            return result
        finally:
            db.close()

    @classmethod
    def set_config(cls, key: str, value: Any, user_id: Optional[str] = None) -> bool:
        """Set a configuration value."""
        db = SessionLocal()
        try:
            config = db.query(SystemConfig).filter(SystemConfig.key == key).first()
            if not config:
                return False

            if not config.editable:
                return False

            # Convert value to string for storage
            if config.value_type == "json":
                import json
                str_value = json.dumps(value)
            else:
                str_value = str(value)

            config.value = str_value
            config.updated_at = datetime.now(timezone.utc)
            if user_id:
                config.updated_by = user_id
            db.commit()
            return True
        finally:
            db.close()

    @classmethod
    def get_xavia_config(cls) -> Dict[str, Any]:
        """Get XAVIA configuration as a structured dict."""
        return {
            "host": cls.get_config("xavia.host", "172.16.1.10"),
            "port": cls.get_config("xavia.port", 104),
            "ae_title": cls.get_config("xavia.ae_title", "XAVIA"),
            "calling_ae": cls.get_config("xavia.calling_ae", "RADREPORT"),
        }

    @classmethod
    def get_imedig_config(cls) -> Dict[str, Any]:
        """Get IMEDIG configuration as a structured dict."""
        return {
            "host": cls.get_config("imedig.host", "172.16.1.8"),
            "port": cls.get_config("imedig.port", 11112),
            "ae_title": cls.get_config("imedig.ae_title", "IMEDIG"),
            "calling_ae": cls.get_config("imedig.calling_ae", "RADREPORT"),
        }

    @classmethod
    def get_hl7_config(cls) -> Dict[str, Any]:
        """Get HL7 configuration as a structured dict."""
        return {
            "host": cls.get_config("hl7.host", "0.0.0.0"),
            "port": cls.get_config("hl7.port", 2575),
            "ack_timeout": cls.get_config("hl7.ack_timeout", 5),
        }

    @classmethod
    def get_dicom_storage_config(cls) -> Dict[str, Any]:
        """Get DICOM Storage SCP configuration."""
        return {
            "host": cls.get_config("dicom.storage.host", "0.0.0.0"),
            "port": cls.get_config("dicom.storage.port", 11112),
            "ae_title": cls.get_config("dicom.storage.ae_title", "RADREPORT_STORAGE"),
        }

    @classmethod
    def get_dicom_mwl_config(cls) -> Dict[str, Any]:
        """Get DICOM MWL SCP configuration."""
        return {
            "host": cls.get_config("dicom.mwl.host", "0.0.0.0"),
            "port": cls.get_config("dicom.mwl.port", 104),
            "ae_title": cls.get_config("dicom.mwl.ae_title", "RADREPORT_MWL"),
        }


# Initialize system configs on startup
def init_system_configs():
    SystemConfigManager.init_defaults()