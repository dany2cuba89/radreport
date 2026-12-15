from fastapi import APIRouter

from app.api.v1 import auth, patients, studies, templates, signatures, hl7, stt, sync, users, dicom

api_router = APIRouter()

api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
api_router.include_router(users.router, prefix="/users", tags=["users"])
api_router.include_router(patients.router, prefix="/patients", tags=["patients"])
api_router.include_router(studies.router, prefix="/studies", tags=["studies"])
api_router.include_router(templates.router, prefix="/templates", tags=["templates"])
api_router.include_router(signatures.router, prefix="/signatures", tags=["signatures"])
api_router.include_router(hl7.router, prefix="/hl7", tags=["hl7"])
api_router.include_router(stt.router, prefix="/stt", tags=["stt"])
api_router.include_router(sync.router, prefix="/sync", tags=["sync"])
api_router.include_router(dicom.router, prefix="/dicom", tags=["dicom"])