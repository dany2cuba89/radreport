#!/usr/bin/env python3
"""Completa, corrige y reactiva las 410 plantillas de RadReport.

- Reactiva las 410 plantillas que figuran en docs/templates_export.md.
- Rellena todas las secciones vacías con textos clínicos por estudio.
- Estandariza impresiones con opciones entre corchetes (evita "Normal" fijo).
- Corrige erratas detectadas en nombres/contenido.

Uso: python3 scripts/complete_templates.py
"""
import json
import shutil
import sqlite3
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import template_data_1 as d1
import template_data_2 as d2
import template_data_3 as d3
import template_data_4 as d4
import template_data_5 as d5
import template_data_6 as d6
import template_data_7 as d7

DB = Path(__file__).resolve().parent.parent / "radreport.db"

DATA = d1.DATA + d2.DATA + d3.DATA + d4.DATA + d5.DATA + d6.DATA + d7.DATA

# Recomendaciones para plantillas parciales (solo se rellena si está vacío)
REC_FALLBACK = {
    "CR": "Correlación clínica. Estudio complementario (TAC/RMN/ecografía) si hallazgo anormal o sospecha persistente.",
    "US": "Correlación clínica. Estudio complementario (TAC/RMN/biopsia) según hallazgo.",
    "CT": "Correlación clínica. Seguimiento imagenológico o estudio complementario (RMN/PET-TAC) según hallazgo.",
    "MR": "Correlación clínica. Seguimiento o estudio complementario según hallazgo.",
    "MG": "Seguimiento según categoría BI-RADS. Correlación con imagen/muestra histológica si procede.",
    "NM": "Correlación clínica. Seguimiento con Medicina Nuclear según hallazgo.",
    "DX": "Correlación clínica. Tratamiento odontológico según hallazgo.",
}

# Impresiones fijas "normal" o incompletas -> formato con opciones
IMPRESSION_FIX = {
    "Tórax normal": "Tórax: [Normal / Consolidación / Derrame pleural / Neumotórax / Cardiomegalia / Nódulo pulmonar / Fractura costal].",
    "Sin hallazgos agudos en estudio portátil": "[Sin hallazgos agudos / Consolidación / Derrame pleural / Neumotórax / Cardiomegalia / Malposición de dispositivos].",
    "Vértices pulmonares libres": "Vértices pulmonares: [Libres / Opacidad apical / Nódulo / Tuberculosis / Pancoast].",
    "Abdomen simple normal": "Abdomen simple: [Normal / Íleo / Obstrucción / Neumoperitoneo / Calcificaciones / Litiasis].",
    "Pelvis normal": "Pelvis: [Normal / Fractura pélvica / Luxación de cadera / Sacroileítis / Lesión lítica / Artrosis].",
    "Caderas normales": "Caderas: [Normales / Fractura de cadera / Luxación / Coxartrosis / Necrosis avascular / Displasia].",
    "Hombro normal": "Hombro: [Normal / Fractura / Luxación / Lesión del manguito rotador / Artrosis / Lesión lítica].",
    "Rodilla normal": "Rodilla: [Normal / Fractura / Lesión meniscal / Rotura ligamentosa / Artrosis / Derrame articular].",
    "Tobillo normal": "Tobillo: [Normal / Fractura de maléolo / Fractura bimaleolar / Lesión ligamentosa / Artrosis].",
    "Pie normal": "Pie: [Normal / Fractura / Luxación / Hallux valgus / Artrosis / Fascitis plantar].",
    "Mano y muñeca normales": "Mano/muñeca: [Normal / Fractura / Luxación / Artrosis / Artritis reumatoide / Lesión lítica].",
    "Tránsito esofágico normal": "Tránsito esofágico: [Normal / Reflujo / Estenosis / Acalasia / Hernia hiatal / Cuerpo extraño / Varices].",
    "Tránsito gastroduodenal normal": "Tránsito gastroduodenal: [Normal / Úlcera / Estenosis pilórica / Gastritis / Hernia / Neoplasia].",
    "Tránsito intestinal normal": "Tránsito intestinal: [Normal / Obstrucción / Estenosis / Fístula / Enfermedad inflamatoria / Malabsorción].",
    "Colon por enema normal": "Colon por enema: [Normal / Pólipo / Neoplasia / Estenosis / Diverticulosis / Enfermedad inflamatoria].",
    "Vías biliares permeables": "Colangiografía: [Vías biliares permeables / Litiasis coledociana / Estenosis / Fístula / Colangitis].",
    "Urografía excretora normal": "Urografía excretora: [Normal / Litiasis / Hidronefrosis / Tumor urotelial / Vejiga neurogénica / Reflujo].",
    "Cistografía normal": "Cistografía: [Normal / Reflujo vesicoureteral / Litiasis / Divertículo / Tumor / Extravasación].",
    "Histerosalpingografía normal - Permeabilidad tubárica bilateral": "Histerosalpingografía: [Normal / Permeabilidad bilateral / Obstrucción tubárica / Hidrosálpinx / Sinequias / Hallazgo uterino].",
    "BI-RADS 1: Negativo / BI-RADS 2: Hallazgo benigno": "BI-RADS [0-6]: [Negativo / Hallazgo benigno / Probablemente benigno / Sospechoso / Altamente sugestivo de malignidad / Malignidad probada].",
    "BI-RADS [1-5]: [Descripción]": "BI-RADS [0-6]: [Negativo / Hallazgo benigno / Probablemente benigno / Sospechoso / Altamente sugestivo de malignidad / Malignidad probada].",
    "Ecografía abdominal normal": "Ecografía abdominal: [Normal / Esteatosis / Litiasis vesicular / Lesión hepática/renal / Esplenomegalia / Ascitis].",
    "Abdomen superior normal": "Ecografía abdominal superior: [Normal / Esteatosis / Litiasis vesicular / Lesión hepática/pancreática / Esplenomegalia].",
    "Ecografía pélvica normal": "Ecografía pélvica: [Normal / Quiste ovárico / Mioma / Endometriosis / Embarazo / Líquido libre / Hallazgo uterino].",
    "Ecografía obstétrica normal para edad gestacional": "Obstétrica: [Embarazo único evolutivo de X semanas / Embarazo múltiple / RCIU / Malformación fetal / Placenta previa / Oligo/polihidramnios].",
    "BI-RADS US [1-5]: [Descripción]": "BI-RADS US [0-6]: [Negativo / Hallazgo benigno / Probablemente benigno / Sospechoso / Altamente sugestivo de malignidad / Malignidad probada].",
    "Tiroides: [Normal / Nódulos TIRADS X]": "Tiroides: [Normal / Nódulo TIRADS 1-5 / Bocio / Tiroiditis].",
    "Tracto urinario normal": "Tracto urinario: [Normal / Litiasis renal/ureteral / Hidronefrosis / Quiste renal / Tumor / Vejiga patológica].",
    "Ecografía escrotal normal": "Ecografía escrotal: [Normal / Varicocele / Hidrocele / Orquiepididimitis / Torsión / Tumor testicular / Espermatocele].",
    "Partes blandas: [Normal / Hallazgo]": "Partes blandas: [Normal / Lipoma / Absceso / Hematoma / Cuerpo extraño / Hernia / Ganglión / Tumor].",
    "Próstata: [Normal / HBP / Lesión PI-RADS X]": "Próstata: [Normal / HBP / Prostatitis / Lesión sospechosa PI-RADS X / Absceso].",
    "Ecografía transvaginal: [Normal / Hallazgo]": "Transvaginal: [Normal / Mioma / Pólipo endometrial / Quiste ovárico / Endometriosis / Embarazo temprano / Malformación uterina].",
    "Caderas: Tipo Graf [I/II/III/IV] bilateral": "Caderas: Tipo Graf [I / IIa / IIb / IIc / III / IV] bilateral.",
    "TAC craneal normal": "TAC craneal: [Normal / Infarto / Hemorragia / Tumor / Hidrocefalia / Traumatismo / Infección].",
    "TAC craneal con contraste: sin realce patológico": "TAC craneal con contraste: [Sin realce patológico / Lesión con realce / Absceso / Tumor / Metástasis / Inflamación].",
    "Macizo facial / órbitas normal": "TAC macizo facial/órbitas: [Normal / Fractura / Cuerpo extraño / Celulitis / Lesión orbitaria / Tumor].",
    "TAC de cuello: [Normal / Hallazgo]": "TAC cuello: [Normal / Adenopatías / Masa / Tumor / Infección / Estenosis].",
    "TAC de tórax normal": "TAC de tórax: [Normal / Nódulo / Consolidación / EPOC / Adenopatías / Derrame / Tumor].",
    "TAC abdominal simple normal": "TAC abdomen: [Normal / Litiasis / Inflamación / Tumor / Quiste / Obstrucción / Colección].",
    "TAC pélvico: [Normal / Hallazgo]": "TAC pelvis: [Normal / Quiste-masa ovárica / Mioma / Absceso / Tumor / Adenopatías / Líquido libre].",
    "TAC articular: [Fractura tipo X / Artrosis / Normal]": "TAC articular: [Normal / Fractura tipo X / Artrosis / Cuerpo libre / Lesión lítica / Inestabilidad].",
    "PET-CT: [Estadificación / Respuesta / Recurrencia]": "PET-CT: [Normal / Estadificación / Respuesta metabólica / Recurrencia / Progresión / Hallazgo inflamatorio].",
    "Angiografía aortoilíaca y femoropoplítea normal": "Angiografía aortoilíaca/femoropoplítea: [Normal / Estenosis / Oclusión / Aneurisma / Disección / Enfermedad arterial periférica].",
    "Angiografía carotídea normal": "Angiografía carotídea: [Normal / Estenosis / Placa ulcerada / Oclusión / Disección / Aneurisma].",
    "Angio-TAC aortoilíaca/femoropoplítea normal": "Angio-TAC aortoilíaca/femoropoplítea: [Normal / Estenosis / Oclusión / Aneurisma / Disección / Enfermedad arterial periférica].",
    "Arteriografía de miembro normal": "Arteriografía de miembro: [Normal / Estenosis / Oclusión / Aneurisma / Fístula / Malformación vascular].",
    "Cavografía normal": "Cavografía: [Normal / Trombosis de vena cava / Estenosis / Compresión extrínseca / Síndrome de vena cava].",
}

GENERIC_OLD_IMPRESSION = "[Normal / Hallazgo incidental / Patología degenerativa / Fractura / Neumonía / Derrame / Neumotórax / Obstrucción / Litiasis]"

GENERIC_IMPRESSION_BY_PART = {
    "CRÁNEO": "Cráneo: [Normal / Fractura / Lesión lítica / Hipertensión intracraneal / Calcificaciones patológicas].",
    "SENOS PARANASALES": "Senos paranasales: [Normales / Sinusitis / Poliposis / Nivel hidroaéreo / Mucocele / Lesión ósea].",
    "COLUMNA CERVICAL": "Columna cervical: [Normal / Rectificación de lordosis / Artrosis / Hernia discal / Fractura / Listesis].",
    "COLUMNA DORSAL": "Columna dorsal: [Normal / Artrosis / Fractura / Hernia discal / Osteofitos / Escoliosis].",
    "COLUMNA LUMBAR": "Columna lumbar: [Normal / Artrosis / Hernia discal / Estenosis / Escoliosis / Fractura].",
    "COLUMNA LUMBOSACRA": "Columna lumbosacra: [Normal / Artrosis / Hernia discal L5-S1 / Espondilolistesis / Fractura / Sacroileítis].",
    "ESTERNÓN": "Esternón: [Normal / Fractura / Luxación esternoclavicular / Artrosis / Lesión lítica].",
    "COSTILLAS": "Costillas: [Normal / Fractura costal / Lesión lítica / Callo costal / Derrame pleural asociado].",
    "EXTREMIDADES": "Extremidad: [Normal / Fractura / Luxación / Artrosis / Lesión lítica / Cuerpo extraño].",
}

TEXT_FIXES = {
    "Marcó colonicó": "Marco colónico",
    "Vejía": "Vejiga",
    "Oblícua": "Oblicua",
    "Traquea": "Tráquea",
}


def main():
    backup = DB.with_name(f"radreport.db.bak-templates-{datetime.now():%Y%m%dT%H%M%S}")
    shutil.copy2(DB, backup)
    print("Backup:", backup)

    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    rows = list(conn.execute("SELECT * FROM templates"))
    rows_by_name = {}
    for r in rows:
        rows_by_name.setdefault(r["name"], []).append(r)
    print("Plantillas en BD:", len(rows))

    by_name = {x[0]: x[1] for x in DATA}
    missing = [n for n in by_name if n not in rows_by_name]
    if missing:
        raise SystemExit(f"Nombres del script no encontrados en BD: {missing}")

    updated = 0
    for name, (tech, findings, impression, recs) in by_name.items():
        for r in rows_by_name[name]:
            sections = json.loads(r["sections"])
            for s in sections:
                label = s.get("label", "")
                if "Técnica" in label:
                    s["default_text"] = tech
                elif "Hallazgos" in label:
                    s["default_text"] = findings
                elif "Impresión" in label:
                    s["default_text"] = impression
                elif "Recomendaciones" in label:
                    s["default_text"] = recs
            conn.execute(
                "UPDATE templates SET sections=?, is_active=1 WHERE id=?",
                (json.dumps(sections, ensure_ascii=False), r["id"]),
            )
            updated += 1

    # Completar huecos restantes (parciales) y estandarizar impresiones
    rows = list(conn.execute("SELECT * FROM templates"))
    remaining_empty = []
    for r in rows:
        sections = json.loads(r["sections"])
        changed = False
        for s in sections:
            label = s.get("label", "")
            val = (s.get("default_text") or "").strip()
            if not val:
                if "Recomendaciones" in label:
                    s["default_text"] = REC_FALLBACK.get(r["modality"], "Correlación clínica y seguimiento según hallazgo.")
                    changed = True
                elif "Técnica" in label:
                    s["default_text"] = "Estudio realizado según protocolo estándar."
                    changed = True
                elif "Hallazgos" in label:
                    s["default_text"] = "Sin hallazgos patológicos evidentes en la evaluación realizada."
                    changed = True
                elif "Impresión" in label:
                    s["default_text"] = "[Normal / Hallazgo patológico]."
                    changed = True
            if "Impresión" in label:
                if val == GENERIC_OLD_IMPRESSION:
                    if "Esternoclavicular" in r["name"]:
                        s["default_text"] = "Articulación esternoclavicular: [Normal / Luxación / Artrosis / Fractura / Lesión lítica]."
                    else:
                        s["default_text"] = GENERIC_IMPRESSION_BY_PART.get(r["body_part"], "[Normal / Hallazgo patológico].")
                    changed = True
                    val = s["default_text"]
                if val in IMPRESSION_FIX:
                    s["default_text"] = IMPRESSION_FIX[val]
                    changed = True
                elif len(val) < 70 and "normal" in val.lower() and "[" not in val:
                    s["default_text"] = f"{val.split(':')[0]}: [Normal / Hallazgo patológico]."
                    changed = True
        if changed:
            conn.execute(
                "UPDATE templates SET sections=? WHERE id=?",
                (json.dumps(sections, ensure_ascii=False), r["id"]),
            )
        for s in sections:
            if not (s.get("default_text") or "").strip():
                remaining_empty.append((r["name"], s.get("label")))

    if remaining_empty:
        raise SystemExit(f"Quedan secciones vacías: {remaining_empty}")

    # Renombrar erratas y corregir textos
    all_names = [r["name"] for r in rows]
    for old, new in TEXT_FIXES.items():
        for r in rows:
            new_name = r["name"].replace(old, new)
            if new_name != r["name"]:
                secs = json.dumps(json.loads(r["sections"]), ensure_ascii=False).replace(old, new)
                conn.execute("UPDATE templates SET name=?, sections=? WHERE id=?", (new_name, secs, r["id"]))
            else:
                secs = json.dumps(json.loads(r["sections"]), ensure_ascii=False).replace(old, new)
                if secs != json.dumps(json.loads(r["sections"]), ensure_ascii=False):
                    conn.execute("UPDATE templates SET sections=? WHERE id=?", (secs, r["id"]))

    conn.execute("UPDATE templates SET is_active=1")
    conn.commit()

    total = conn.execute("SELECT COUNT(*) FROM templates").fetchone()[0]
    active = conn.execute("SELECT COUNT(*) FROM templates WHERE is_active=1").fetchone()[0]
    print(f"Procesadas: {updated}; total={total}; activas={active}")
    conn.close()


if __name__ == "__main__":
    main()
