#!/usr/bin/env python3
"""Reescribe las 410 plantillas con contenido clínico específico por estudio.

- Carga los textos por id desde scripts/template_content_v2/*.json
  (technique, findings, impression, recommendations).
- Valida cobertura exacta de las 410 filas, ausencia de vacíos y unicidad.
- Actualiza sections, description (con 3 fuentes de referencia) y updated_at.
- Guarda respaldo de la BD antes de modificar.

Uso: python3 scripts/rewrite_all_templates.py
"""
import json
import shutil
import sqlite3
import sys
from datetime import datetime
from difflib import SequenceMatcher
from pathlib import Path

BACKEND = Path(__file__).resolve().parent.parent
DB = BACKEND / "radreport.db"
CONTENT_DIR = Path(__file__).resolve().parent / "template_content_v2"

SECTION_DEFS = [
    ("technique", "Técnica"),
    ("findings", "Hallazgos"),
    ("impression", "Impresión Diagnóstica"),
    ("recommendations", "Recomendaciones"),
]

PLACEHOLDERS = {
    "technique": "Proyecciones, equipo, contraste, fases y parámetros técnicos...",
    "findings": "Descripción sistemática por anatomía, medidas y hallazgos...",
    "impression": "Diagnóstico principal, hallazgos secundarios y clasificación...",
    "recommendations": "Seguimiento, conducta y correlación clínica...",
}

# Fuentes reales y verificables (instituciones y sistemas de informes).
SOURCES = {
    "radiologyinfo_xray": ("RadiologyInfo - X-ray", "https://www.radiologyinfo.org/en/info/x-ray"),
    "radiologyinfo_chest": ("RadiologyInfo - Chest X-ray", "https://www.radiologyinfo.org/en/info/chest-xray"),
    "radiologyinfo_ct": ("RadiologyInfo - CT", "https://www.radiologyinfo.org/en/info/ct"),
    "radiologyinfo_mri": ("RadiologyInfo - MRI", "https://www.radiologyinfo.org/"),
    "radiologyinfo_mri_brain": ("RadiologyInfo - Brain MRI", "https://www.radiologyinfo.org/en/info/mri-brain"),
    "radiologyinfo_us": ("RadiologyInfo - Ultrasound", "https://www.radiologyinfo.org/en/info/ultrasound"),
    "radiologyinfo_mammo": ("RadiologyInfo - Mammography", "https://www.radiologyinfo.org/en/info/mammo"),
    "radiologyinfo_dexa": ("RadiologyInfo - DEXA", "https://www.radiologyinfo.org/en/info/dexa"),
    "radiologyinfo_nm": ("RadiologyInfo - Nuclear Medicine", "https://www.radiologyinfo.org/en/info/nuclear-medicine"),
    "acr_pp": ("ACR Practice Parameters and Technical Standards", "https://www.acr.org/Clinical-Resources/Practice-Parameters-and-Technical-Standards"),
    "acr_ac": ("ACR Appropriateness Criteria", "https://www.acr.org/Clinical-Resources/Clinical-Tools-and-Reference/Appropriateness-Criteria"),
    "birads": ("ACR BI-RADS", "https://www.acr.org/Clinical-Resources/Clinical-Tools-and-Reference/Reporting-and-Data-Systems/BI-RADS"),
    "lirads": ("ACR LI-RADS", "https://www.acr.org/Clinical-Resources/Clinical-Tools-and-Reference/Reporting-and-Data-Systems/LI-RADS"),
    "pirads": ("ACR PI-RADS", "https://www.acr.org/Clinical-Resources/Clinical-Tools-and-Reference/Reporting-and-Data-Systems/PI-RADS"),
    "tirads": ("ACR TI-RADS", "https://www.acr.org/Clinical-Resources/Clinical-Tools-and-Reference/Reporting-and-Data-Systems/TI-RADS"),
    "orads": ("ACR O-RADS", "https://www.acr.org/Clinical-Resources/Clinical-Tools-and-Reference/Reporting-and-Data-Systems/O-RADS"),
    "fleischner": ("Fleischner Society - Pulmonary Nodule Guidelines", "https://www.fleischner.org/"),
    "isuog": ("ISUOG Practice Guidelines", "https://www.isuog.org/clinical-resources/isuog-guidelines.html"),
    "ase": ("American Society of Echocardiography", "https://www.asecho.org/"),
    "aium": ("AIUM Ultrasound Practice Guidelines", "https://www.aium.org/"),
    "sru": ("Society of Radiologists in Ultrasound", "https://www.sru.org/"),
    "eanm": ("EANM - European Association of Nuclear Medicine", "https://eanm.org/"),
    "snmmi": ("SNMMI - Society of Nuclear Medicine and Molecular Imaging", "https://snmmi.org/"),
    "sir": ("Society of Interventional Radiology", "https://www.sirweb.org/"),
    "iscd": ("International Society for Clinical Densitometry", "https://www.iscd.org/"),
    "radiopaedia": ("Radiopaedia", "https://radiopaedia.org/"),
    "radiographics": ("RadioGraphics (RSNA)", "https://pubs.rsna.org/journal/radiographics"),
    "myesr": ("European Society of Radiology", "https://www.myesr.org/"),
    "ada": ("American Dental Association - Dental Radiography", "https://www.ada.org/"),
    "mss": ("McDonald Criteria 2017 (Thompson et al., Lancet Neurology)", "https://pubmed.ncbi.nlm.nih.gov/29275977/"),
}

MODALITY_SOURCES = {
    "CR": ["radiologyinfo_xray", "acr_pp", "radiopaedia"],
    "CT": ["radiologyinfo_ct", "acr_pp", "radiopaedia"],
    "MR": ["radiologyinfo_mri", "acr_pp", "radiopaedia"],
    "US": ["aium", "radiologyinfo_us", "acr_pp"],
    "NM": ["eanm", "snmmi", "radiologyinfo_nm"],
    "MG": ["radiologyinfo_mammo", "birads", "acr_pp"],
    "DX": ["ada", "acr_pp", "radiopaedia"],
}


def pick_sources(name: str, body_part: str, modality: str):
    n = f"{name} {body_part}".lower()
    specific = []
    if any(k in n for k in ("tórax", "torax", "pulmonar", "pulmón", "pulmon", "nódulo", "nodulo", "tep", "pleura", "mediastino")):
        specific += ["fleischner", "radiologyinfo_chest"]
    if any(k in n for k in ("mama", "mamaria", "mamografía", "mamografia", "galactografía", "ductografía", "bi-rads", "birads")):
        specific += ["birads", "acr_pp"]
    if any(k in n for k in ("próstata", "prostata", "pi-rads", "pirads", "mpmri")):
        specific += ["pirads", "acr_pp"]
    if any(k in n for k in ("hígado", "higado", "hepátic", "hepatic", "li-rads", "lirads")):
        specific += ["lirads"]
    if any(k in n for k in ("tiroides", "tiroidea", "paratiroides", "ti-rads", "tirads")):
        specific += ["tirads"]
    if any(k in n for k in ("ováric", "ovar", "pélvic", "pelvic", "ginecol", "transvaginal", "endometri")):
        specific += ["orads", "isuog"]
    if any(k in n for k in ("obstétric", "obstetric", "embarazo", "fetal", "gestación", "gestacion", "cervicometría", "gemelar", "prenatal")):
        specific += ["isuog", "aium"]
    if any(k in n for k in ("ecocardiograma", "cardíaca", "cardiaca", "cardíaco", "cardiaco", "ventriculografía", "perfusión miocárdica", "perfusion miocardica")):
        specific += ["ase", "snmmi"]
    if any(k in n for k in ("carótida", "carotida", "vertebral", "doppler", "vascular", "venoso", "arterial", "vena cava", "porta", "aorta", "aórtic", "aortica", "runoff", "angiografía", "angiografia", "angio-")):
        specific += ["sru", "acr_pp"]
    if any(k in n for k in ("esclerosis múltiple", "esclerosis multiple", "mcdonald")):
        specific += ["mss"]
    if any(k in n for k in ("dexa", "densitometría", "densitometria", "osteoporosis")):
        specific += ["iscd", "radiologyinfo_dexa"]
    if any(k in n for k in ("biopsia", "drenaje", "embolización", "embolizacion", "tace", "tare", "ablación", "ablacion", "vertebroplastia", "cifoplastia", "tips", "angioplastia", "stent")):
        specific += ["sir"]
    if any(k in n for k in ("pet-ct", "pet/ct", "spect", "gammagrafía", "gammagrafia", "renograma", "linfática", "linfatica", "radiofármaco", "radiofarmaco")):
        specific += ["eanm", "snmmi"]
    if modality == "MR" and any(k in n for k in ("cerebral", "cerebro", "cráneo", "craneo", "silla turca", "hipófisis", "hipofisis")):
        specific += ["radiologyinfo_mri_brain"]
    if modality in ("CR", "CT") and any(k in n for k in ("columna", "extremidad", "rodilla", "hombro", "cadera", "tobillo", "muñeca", "muneca", "codo", "mano", "pie", "fémur", "femur", "tibia", "húmero", "humero", "clavícula", "clavicula", "escapula", "escápula", "articul", "fractura", "trauma")):
        specific += ["acr_ac", "myesr"]
    if modality == "MG":
        specific += ["birads"]
    if modality == "DX":
        specific += ["ada"]
    keys = []
    for k in specific + MODALITY_SOURCES.get(modality, []) + ["radiopaedia", "acr_pp"]:
        if k in SOURCES and k not in keys:
            keys.append(k)
        if len(keys) == 3:
            break
    return [f"{SOURCES[k][0]} — {SOURCES[k][1]}" for k in keys]


def norm(text: str) -> str:
    return " ".join(text.lower().split())


def main():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    rows = [dict(r) for r in conn.execute(
        "SELECT id, name, modality, body_part, description FROM templates"
    )]
    print(f"Plantillas en BD: {len(rows)}")
    if len(rows) != 410:
        sys.exit(f"ERROR: se esperaban 410 plantillas y hay {len(rows)}")

    content = {}
    for f in sorted(CONTENT_DIR.glob("*.json")):
        data = json.loads(f.read_text(encoding="utf-8"))
        for k, v in data.items():
            if k in content:
                sys.exit(f"ERROR: id duplicado en fuentes de contenido: {k}")
            content[k] = v

    ids = {r["id"] for r in rows}
    missing = ids - set(content)
    extra = set(content) - ids
    if missing or extra:
        sys.exit(f"ERROR: faltan {len(missing)} ids, sobran {len(extra)} ids. Missing: {list(missing)[:5]}")

    errors = []
    for r in rows:
        c = content[r["id"]]
        for key, _ in SECTION_DEFS:
            val = (c.get(key) or "").strip()
            if not val:
                errors.append(f"{r['name']}: campo vacío {key}")
            elif len(val) < 40:
                errors.append(f"{r['name']}: campo demasiado corto {key} ({len(val)})")
        if len((c.get("findings") or "").strip()) < 180:
            errors.append(f"{r['name']}: hallazgos cortos ({len(c.get('findings',''))})")
    if errors:
        sys.exit("ERRORES DE CONTENIDO:\n" + "\n".join(errors[:40]))

    # Unicidad exacta y similitud alta entre hallazgos/técnicas.
    for key in ("technique", "findings", "impression"):
        seen = {}
        for r in rows:
            t = norm(content[r["id"]][key])
            if t in seen:
                errors.append(f"DUPLICADO exacto en {key}: '{r['name']}' == '{seen[t]}'")
            seen[t] = r["name"]
    sigs = [(r["name"], " ".join(norm(content[r["id"]][k]) for k in ("technique", "findings"))) for r in rows]
    for i in range(len(sigs)):
        for j in range(i + 1, len(sigs)):
            ratio = SequenceMatcher(None, sigs[i][1], sigs[j][1]).ratio()
            if ratio > 0.92:
                errors.append(f"Similitud {ratio:.2f}: '{sigs[i][0]}' ~ '{sigs[j][0]}'")
    if errors:
        sys.exit("ERRORES DE UNICIDAD:\n" + "\n".join(errors[:40]))

    backup = DB.with_name(f"radreport.db.bak-rewrite-{datetime.now():%Y%m%dT%H%M%S}")
    shutil.copy2(DB, backup)
    print("Backup:", backup)

    now = datetime.utcnow().isoformat(sep=" ")
    for r in rows:
        c = content[r["id"]]
        sections = []
        for idx, (sid, label) in enumerate(SECTION_DEFS):
            sections.append({
                "id": sid,
                "label": label,
                "required": sid in ("technique", "findings", "impression"),
                "default_text": c[sid].strip(),
                "placeholder": PLACEHOLDERS[sid],
                "order": idx,
            })
        sources = pick_sources(r["name"], r["body_part"] or "", r["modality"])
        desc = (
            f"Plantilla clínica específica para {r['name']} ({r['modality']}). "
            f"Basada en: {'; '.join(sources)}."
        )
        conn.execute(
            "UPDATE templates SET sections = ?, description = ?, updated_at = ? WHERE id = ?",
            (json.dumps(sections, ensure_ascii=False), desc, now, r["id"]),
        )
    conn.commit()

    # Verificación posterior
    secs = [json.loads(x[0]) for x in conn.execute("SELECT sections FROM templates")]
    empty = sum(1 for s in secs for sec in s if not (sec.get("default_text") or "").strip())
    unique = len({json.dumps(s, sort_keys=True, ensure_ascii=False) for s in secs})
    active = conn.execute("SELECT COUNT(*) FROM templates WHERE is_active = 1").fetchone()[0]
    total = conn.execute("SELECT COUNT(*) FROM templates").fetchone()[0]
    conn.close()
    print(f"Total={total}, activas={active}, conjuntos de secciones únicos={unique}, secciones vacías={empty}")
    if total != 410 or active != 410 or unique != 410 or empty != 0:
        sys.exit("ERROR: verificación posterior fallida")
    print("OK: 410 plantillas reescritas y verificadas.")


if __name__ == "__main__":
    main()
