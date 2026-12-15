from functools import lru_cache
from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    app_name: str = "RadReport"
    app_version: str = "0.1.0"
    debug: bool = True

    database_url: str = Field(
        default="postgresql+asyncpg://radreport:radreport@localhost:5432/radreport",
        validation_alias="DATABASE_URL"
    )

    secret_key: str = Field(default="dev-secret-change-in-production", validation_alias="SECRET_KEY")
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 480

    hl7_listen_host: str = "0.0.0.0"
    hl7_listen_port: int = 2575
    hl7_ack_timeout: int = 5

    dicom_ae_title: str = "RADREPORT"
    dicom_port: int = 11112
    dicom_worklist_scp_ae: str = "XAVIA"
    dicom_worklist_scp_host: str = "172.16.1.10"
    dicom_worklist_scp_port: int = 104

    # MWL SCP settings (our MWL server for modalities)
    mwl_enabled: bool = False
    mwl_ae_title: str = "RADREPORT_MWL"
    mwl_port: int = 104
    mwl_bind_address: str = "0.0.0.0"

    storage_path: str = "/var/lib/radreport/storage"
    templates_path: str = "/var/lib/radreport/templates"

    vosk_model_path: str = "/opt/vosk-model-es-0.42"

    cert_path: str = "/etc/radreport/certs"
    tsa_url: str = "http://tsa.example.com"

    sync_interval_seconds: int = 300
    max_offline_queue: int = 10000

    class Config:
        env_file = ".env"
        case_sensitive = False


@lru_cache
def get_settings() -> Settings:
    return Settings()