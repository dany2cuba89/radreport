#!/usr/bin/env python3
"""Genera docs/templates_export.md y .txt desde la base de datos RadReport.

Uso: python3 scripts/export_templates.py
"""
import json
import sqlite3
import uuid
from datetime import date
from pathlib import Path

BACKEND = Path(__file__).resolve().parent.parent
PROJECT = BACKEND.parent
DB = BACKEND / "radreport.db"
OUT_DIR = PROJECT / "docs"

MODALITY_ORDER = ["CR", "CT", "DX", "MG", "MR", "NM", "US", "XA", "RF", "PT", "RT", "OT"]


def main():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    rows = [dict(r) for r in conn.execute("SELECT * FROM templates WHERE is_active = 1")]
    conn.close()

    order = {m: i for i, m in enumerate(MODALITY_ORDER)}
    rows.sort(key=lambda r: (order.get(r["modality"], 99), r["body_part"] or "", r["name"]))

    lines = [
        "# Plantillas RadReport - Exportación Completa",
        "",
        f"**Total:** {len(rows)} plantillas activas",
        f"**Fecha:** {date.today().isoformat()}",
        "",
    ]

    for r in rows:
        sections = json.loads(r["sections"])
        lines.append(f"## {r['name']} ({r['modality']})")
        lines.append("")
        lines.append(f"ID: {uuid.UUID(r['id'])}")
        lines.append(f"Body Part: {r['body_part'] or ''}")
        lines.append(f"Version: {r['version']}")
        lines.append(f"Descripción: {r['description'] or ''}")
        lines.append("")
        lines.append("SECCIONES:")
        for idx, s in enumerate(sections, start=1):
            lines.append(f"  {idx}. {s.get('label', '')} (req={s.get('required', False)})")
            default_text = s.get("default_text") or ""
            lines.append(f"     Default: {json.dumps(default_text, ensure_ascii=False)}")
        lines.extend(["", "---", ""])

    content = "\n".join(lines)
    OUT_DIR.mkdir(exist_ok=True)
    for name in ("templates_export.md", "templates_export.txt"):
        (OUT_DIR / name).write_text(content, encoding="utf-8")
    print(f"Exportadas {len(rows)} plantillas a {OUT_DIR / 'templates_export.md'} y .txt")


if __name__ == "__main__":
    main()
