from fastapi import APIRouter

from app.api.v1 import (
    auth, patients, studies, templates,
    hl7, sync, users, dicom, audit,
    licenses, system_config, search, backup
)

api_router = APIRouter()

api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
api_router.include_router(users.router, prefix="/users", tags=["users"])
api_router.include_router(patients.router, prefix="/patients", tags=["patients"])
api_router.include_router(studies.router, prefix="/studies", tags=["studies"])
api_router.include_router(templates.router, prefix="/templates", tags=["templates"])
api_router.include_router(hl7.router, prefix="/hl7", tags=["hl7"])
api_router.include_router(sync.router, prefix="/sync", tags=["sync"])
api_router.include_router(dicom.router, prefix="/dicom", tags=["dicom"])
api_router.include_router(audit.router, prefix="/audit", tags=["audit"])
api_router.include_router(licenses.router, prefix="/licenses", tags=["licenses"])
api_router.include_router(system_config.router, prefix="/system-config", tags=["system-config"])
api_router.include_router(search.router, prefix="/search", tags=["search"])
api_router.include_router(backup.router, prefix="/backup", tags=["backup"])