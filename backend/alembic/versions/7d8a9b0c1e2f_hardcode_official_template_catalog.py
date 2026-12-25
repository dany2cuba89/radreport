"""Move the official radiology catalog out of SQL and into the application package.

Revision ID: 7d8a9b0c1e2f
Revises: 4fbb61f5d450
"""
from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from typing import Sequence, Union
from uuid import UUID

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision: str = "7d8a9b0c1e2f"
down_revision: Union[str, None] = "4fbb61f5d450"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def _catalog_records():
    catalog_dir = Path(__file__).resolve().parents[2] / "app" / "data" / "radiology_templates"
    records = []
    seen_ids = set()
    for path in sorted(catalog_dir.glob("*.json")):
        file_records = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(file_records, list):
            raise RuntimeError(f"Invalid catalog file: {path.name}")
        for record in file_records:
            template_id = str(UUID(record["id"]))
            if template_id in seen_ids:
                raise RuntimeError(f"Duplicate built-in template ID: {template_id}")
            if len(record.get("sections") or []) != 4:
                raise RuntimeError(f"Template {template_id} must have four report sections")
            seen_ids.add(template_id)
            records.append(record)
    if not records:
        raise RuntimeError(f"No built-in templates found in {catalog_dir}")
    return records


def upgrade() -> None:
    bind = op.get_bind()

    # A study stores a stable template UUID, not a foreign key to a SQL template row.
    # This lets official templates live entirely in the shipped application catalog.
    bind.execute(sa.text(
        "ALTER TABLE studies DROP CONSTRAINT IF EXISTS studies_template_id_fkey"
    ))

    # Delete only UUIDs present in the versioned built-in catalog. User-created
    # templates have different UUIDs and remain in the templates table.
    for record in _catalog_records():
        bind.execute(
            sa.text("DELETE FROM templates WHERE id = :template_id"),
            {"template_id": UUID(record["id"])},
        )


def downgrade() -> None:
    records = _catalog_records()
    template_table = sa.table(
        "templates",
        sa.column("id", postgresql.UUID(as_uuid=True)),
        sa.column("name", sa.String(256)),
        sa.column("modality", sa.String(8)),
        sa.column("body_part", sa.String(64)),
        sa.column("description", sa.Text()),
        sa.column("sections", sa.JSON()),
        sa.column("version", sa.String(16)),
        sa.column("is_active", sa.Boolean()),
        sa.column("created_by", postgresql.UUID(as_uuid=True)),
        sa.column("created_at", sa.DateTime()),
        sa.column("updated_at", sa.DateTime()),
    )
    rows = []
    for record in records:
        rows.append({
            "id": UUID(record["id"]),
            "name": record["name"],
            "modality": record["modality"],
            "body_part": record.get("body_part") or None,
            "description": record.get("description") or None,
            "sections": record["sections"],
            "version": record.get("version") or "1.0",
            "is_active": bool(record.get("is_active", True)),
            "created_by": None,
            "created_at": datetime.fromisoformat(record["created_at"]),
            "updated_at": datetime.fromisoformat(record["updated_at"]),
        })
    op.bulk_insert(template_table, rows)
    op.create_foreign_key(
        "studies_template_id_fkey",
        "studies",
        "templates",
        ["template_id"],
        ["id"],
    )
