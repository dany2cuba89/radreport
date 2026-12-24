from functools import lru_cache
from pydantic_settings import BaseSettings
from pydantic import Field, model_validator
from typing import List, Optional
from pathlib import Path

# Read version from root VERSION file
ROOT_DIR = Path(__file__).resolve().parents[3]  # /media/dany/SALVAS/proyectos/radreport
VERSION_FILE = ROOT_DIR / "VERSION"
APP_VERSION = VERSION_FILE.read_text().strip() if VERSION_FILE.exists() else "0.1.0"


class Settings(BaseSettings):
    app_name: str = "RadReport"
    app_version: str = APP_VERSION
    debug: bool = True

    database_url: str = Field(
        default="postgresql+asyncpg://radreport:***@localhost:5432/radreport",
        validation_alias="DATABASE_URL"
    )

    secret_key: str = Field(validation_alias="SECRET_KEY")
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    refresh_token_expire_days: int = 7

    # Open CORS: accept connections from any origin (hospital LAN).
    cors_allowed_origins: List[str] = Field(
        default=["*"],
        validation_alias="CORS_ALLOWED_ORIGINS"
    )
    cors_allow_origin_regex: str = Field(
        default=r".*",
        validation_alias="CORS_ALLOW_ORIGIN_REGEX"
    )
    cors_allow_credentials: bool = True
    cors_allowed_methods: List[str] = Field(default=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"])
    cors_allowed_headers: List[str] = Field(
        default=["Authorization", "Content-Type", "X-Requested-With", "Accept", "Origin", "Cache-Control"]
    )

    # Rate Limiting (Redis-backed)
    redis_url: str = Field(default="redis://localhost:6379/0", validation_alias="REDIS_URL")
    rate_limit_enabled: bool = True
    rate_limit_requests: int = 100
    rate_limit_period: int = 60  # seconds
    rate_limit_auth_requests: int = 10  # per period for auth endpoints
    rate_limit_auth_period: int = 60  # seconds

    # Security Headers
    hsts_max_age: int = 31536000  # 1 year
    csp_policy: str = "default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; font-src 'self'; connect-src 'self'; frame-ancestors 'none'; form-action 'self'; base-uri 'self';"

    # SQL Logging (separate from DEBUG to avoid leaking PII in production logs)
    sql_echo: bool = Field(default=False, validation_alias="SQL_ECHO")

    hl7_listen_host: str = "0.0.0.0"
    hl7_listen_port: int = 2575
    hl7_ack_timeout: int = 5
    hl7_api_key_hash: str = Field(default="", validation_alias="HL7_API_KEY_HASH")
    # Backward compatibility: allow HL7_API_KEY env var but prefer hash
    hl7_api_key: str = Field(default="", validation_alias="HL7_API_KEY")

    dicom_ae_title: str = "RADREPORT"
    dicom_port: int = 11112
    dicom_worklist_scp_ae: str = "XAVIA"
    dicom_worklist_scp_host: str = "172.16.1.10"
    dicom_worklist_scp_port: int = 104

    # IMEDIG PACS settings
    imedig_ae_title: str = "IMEDIG"
    imedig_host: str = "172.16.1.8"
    imedig_port: int = 11112

    # MWL SCP settings (our MWL server for modalities)
    mwl_enabled: bool = False
    mwl_ae_title: str = "RADREPORT_MWL"
    mwl_port: int = 104
    mwl_bind_address: str = "127.0.0.1"
    mwl_allowed_ae_titles: List[str] = Field(default=[], validation_alias="MWL_ALLOWED_AE_TITLES")

    storage_path: str = "/var/lib/radreport/storage"
    templates_path: str = "/var/lib/radreport/templates"

    vosk_model_path: str = "/opt/vosk-model-es-0.42"

    cert_path: str = "/etc/radreport/certs"
    tsa_url: str = "http://tsa.example.com"

    sync_interval_seconds: int = 300
    full_sync_on_startup: bool = Field(default=False, validation_alias="FULL_SYNC_ON_STARTUP")
    max_offline_queue: int = 10000
    # System user for background sync operations
    sync_system_username: str = "system-sync"

    # License keys (RSA) - REQUIRED in production
    license_private_key: str = Field(default="", validation_alias="LICENSE_PRIVATE_KEY")
    license_public_key: str = Field(default="", validation_alias="LICENSE_PUBLIC_KEY")

    # License cache TTL (seconds)
    license_cache_ttl: int = 300

    # DICOM TLS
    dicom_tls_enabled: bool = Field(default=False, validation_alias="DICOM_TLS_ENABLED")
    dicom_tls_cert_path: str = Field(default="", validation_alias="DICOM_TLS_CERT_PATH")
    dicom_tls_key_path: str = Field(default="", validation_alias="DICOM_TLS_KEY_PATH")
    dicom_tls_ca_path: str = Field(default="", validation_alias="DICOM_TLS_CA_PATH")

    # Startup validation
    @model_validator(mode="after")
    def validate_production_settings(self):
        """Validate critical production settings."""
        if not self.debug:
            if not self.secret_key or self.secret_key == "dev-secret-change-in-production":
                raise ValueError("SECRET_KEY must be set via environment variable in production (DEBUG=false)")
            if not self.license_private_key:
                raise ValueError("LICENSE_PRIVATE_KEY must be set via environment variable in production")
            if not self.license_public_key:
                raise ValueError("LICENSE_PUBLIC_KEY must be set via environment variable in production")
            if not self.hl7_api_key_hash:
                raise ValueError("HL7_API_KEY_HASH must be set via environment variable in production")
        return self

    class Config:
        env_file = ".env"
        case_sensitive = False


@lru_cache
def get_settings() -> Settings:
    return Settings()