"""Versioned, application-owned radiology templates.

The official catalog is shipped with the application and is never read from SQL.
Only user-created templates are persisted in the templates table.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

_CATALOG_DIR = Path(__file__).resolve().parents[1] / "data" / "radiology_templates"


def _load_catalog() -> dict[str, dict[str, Any]]:
    catalog: dict[str, dict[str, Any]] = {}
    files = sorted(_CATALOG_DIR.glob("*.json"))
    if not files:
        raise RuntimeError(f"Radiology template catalog is missing: {_CATALOG_DIR}")

    for path in files:
        records = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(records, list):
            raise RuntimeError(f"Invalid catalog file: {path.name}")
        for record in records:
            template_id = str(record["id"])
            if template_id in catalog:
                raise RuntimeError(f"Duplicate built-in template ID: {template_id}")
            if len(record.get("sections") or []) != 4:
                raise RuntimeError(f"Template {template_id} must have four report sections")
            record["is_builtin"] = True
            catalog[template_id] = record

    if len(catalog) != 416:
        raise RuntimeError(
            f"Expected 416 built-in radiology templates, found {len(catalog)}"
        )
    return catalog


BUILTIN_TEMPLATES = _load_catalog()
BUILTIN_TEMPLATE_BY_ID = BUILTIN_TEMPLATES


def get_builtin_template(template_id: str) -> dict[str, Any] | None:
    return BUILTIN_TEMPLATE_BY_ID.get(str(template_id))


def list_builtin_templates() -> list[dict[str, Any]]:
    return list(BUILTIN_TEMPLATES.values())
