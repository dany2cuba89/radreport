import os
import shutil
import sqlite3
import tempfile
from pathlib import Path

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from fastapi.responses import FileResponse

from app.auth import require_role
from app.config import get_settings
from app.database import engine
from app.models import UserRole

router = APIRouter()


def _sqlite_path() -> Path:
    settings = get_settings()
    url = settings.database_url
    if not url.startswith("sqlite"):
        raise HTTPException(status_code=400, detail="El respaldo solo está disponible para la base de datos SQLite")
    path = url.split("///", 1)[-1]
    if not path or path == ":memory:":
        raise HTTPException(status_code=400, detail="No se puede respaldar una base de datos en memoria")
    return Path(path).expanduser().resolve()


def _validate_sqlite(file_path: Path) -> None:
    try:
        conn = sqlite3.connect(str(file_path))
        try:
            integrity = conn.execute("PRAGMA integrity_check").fetchone()
            if not integrity or integrity[0] != "ok":
                raise ValueError("La verificación de integridad falló")
            tables = {row[0] for row in conn.execute("SELECT name FROM sqlite_master WHERE type='table'")}
            required = {"users", "patients", "studies"}
            if not required.issubset(tables):
                raise ValueError("El archivo no parece ser una base de datos de RadReport")
        finally:
            conn.close()
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Archivo de base de datos inválido: {exc}")


@router.get("/download")
async def download_database_backup(
    current_user=Depends(require_role(UserRole.ADMIN)),
):
    """Descarga una copia consistente de la base de datos SQLite."""
    db_path = _sqlite_path()
    if not db_path.exists():
        raise HTTPException(status_code=404, detail="No se encontró el archivo de base de datos")

    backup_dir = Path(tempfile.mkdtemp(prefix="radreport-backup-"))
    backup_file = backup_dir / f"radreport-backup-{__import__('datetime').datetime.utcnow().strftime('%Y%m%d-%H%M%S')}.db"

    source = sqlite3.connect(str(db_path))
    dest = sqlite3.connect(str(backup_file))
    try:
        source.backup(dest)
        dest.commit()
    finally:
        dest.close()
        source.close()

    return FileResponse(
        path=str(backup_file),
        filename=backup_file.name,
        media_type="application/x-sqlite3",
        background=__import__("starlette.background", fromlist=["BackgroundTask"]).BackgroundTask(
            lambda: shutil.rmtree(backup_dir, ignore_errors=True)
        ),
    )


@router.post("/restore")
async def restore_database_backup(
    file: UploadFile = File(...),
    current_user=Depends(require_role(UserRole.ADMIN)),
):
    """Restaura la base de datos SQLite desde un archivo subido."""
    db_path = _sqlite_path()
    if not db_path.exists():
        raise HTTPException(status_code=404, detail="No se encontró el archivo de base de datos actual")

    content = await file.read()
    if not content.startswith(b"SQLite format 3\x00"):
        raise HTTPException(status_code=400, detail="El archivo no es una base de datos SQLite válida")
    if len(content) > 500 * 1024 * 1024:
        raise HTTPException(status_code=400, detail="El archivo de respaldo es demasiado grande")

    tmp_dir = Path(tempfile.mkdtemp(prefix="radreport-restore-"))
    upload_path = tmp_dir / "upload.db"
    safety_copy = db_path.with_name(db_path.name + f".pre-restore-{__import__('datetime').datetime.utcnow().strftime('%Y%m%d-%H%M%S')}")
    try:
        upload_path.write_bytes(content)
        _validate_sqlite(upload_path)

        # Copia de seguridad del estado actual antes de sobrescribir
        source = sqlite3.connect(str(db_path))
        dest = sqlite3.connect(str(safety_copy))
        try:
            source.backup(dest)
            dest.commit()
        finally:
            dest.close()
            source.close()

        # Cerrar conexiones del pool y volcar el contenido del respaldo en la BD activa
        await engine.dispose()

        src = sqlite3.connect(str(upload_path))
        dst = sqlite3.connect(str(db_path))
        try:
            src.backup(dst)
            dst.commit()
        finally:
            dst.close()
            src.close()
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"No se pudo restaurar la base de datos: {exc}")
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)

    # Reaplicar esquema/migraciones por si el respaldo procede de una versión anterior
    from app.database import init_db
    try:
        await init_db()
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Base restaurada, pero falló la actualización del esquema: {exc}",
        )

    return {
        "detail": "Base de datos restaurada correctamente",
        "backup_anterior": str(safety_copy),
        "bytes": len(content),
    }
