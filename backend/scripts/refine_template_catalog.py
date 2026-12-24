#!/usr/bin/env python3
"""Idempotent, database-backed corrections for RadReport reporting templates.

Run from /app in the deployed backend:
    python scripts/refine_template_catalog.py          # dry run
    python scripts/refine_template_catalog.py --apply   # persist changes

This script deliberately updates the application database (not docs/templates_export.md).
Existing study.template_id references are preserved; duplicate legacy templates are
deactivated rather than deleted.
"""
from __future__ import annotations

import argparse
import asyncio
from copy import deepcopy
from datetime import datetime
from typing import Any
from uuid import UUID

from sqlalchemy import select

from app.database import AsyncSessionLocal
from app.models import Template


# These sources support the skull radiography and head CT protocol corrections.
# "Carrasquilla" was not identifiable as a standard projection in the independent
# references below; its local protocol is therefore not invented here.
SOURCES = {
    "who_skull": "WHO, Manual of Diagnostic Imaging — Radiographic Technique and Projections, Head/Skull: https://portal.nu.edu.sa/documents/1881691/0/WHO_.The.WHO.Manual.of.Diagnostic.Imaging_Radiographic_Technique_and_Projections.pdf",
    "dartmouth_skull": "Dartmouth Health, Diagnostic X-ray Protocols, Skull: https://geiselmed.dartmouth.edu/radiology/wp-content/uploads/sites/47/2025/12/DX-Protocol-2025-Updated.pdf",
    "utah_skull": "University of Utah Radiology, Skull protocols: https://sites.google.com/view/uofuxrayprotocols/cranial/skull",
    "acr_head_trauma": "ACR Appropriateness Criteria, Head Trauma: https://acsearch.acr.org/docs/69481/Narrative",
    "acr_ct_head": "ACR–ASNR–SPR Practice Parameter for CT of the Head: https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=76",
    "radiologyinfo_head_ct": "RadiologyInfo (RSNA/ACR), Head CT: https://www.radiologyinfo.org/en/info/headct",
    "acr_ctp": "ACR–ASNR–SPR Practice Parameter for CT Perfusion: https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=170",
}


def section(label: str, prompt: str, order: int, required: bool = True) -> dict[str, Any]:
    return {
        "id": ("impression" if label == "Impresión Diagnóstica" else
               "recommendations" if label == "Recomendaciones" else
               "technique" if label == "Técnica" else "findings"),
        "label": label,
        "required": required,
        # Never pre-populate a normal finding or an unverified technique in a report.
        "default_text": "",
        "placeholder": prompt,
        "order": order,
    }


def template_sections(technique: str, findings: str, impression: str,
                      recommendations: str = "Correlacionar con la indicación clínica y los estudios previos. Documentar cualquier recomendación individualizada.",
                      recommendation_required: bool = False) -> list[dict[str, Any]]:
    return [
        section("Técnica", technique, 0),
        section("Hallazgos", findings, 1),
        section("Impresión Diagnóstica", impression, 2),
        section("Recomendaciones", recommendations, 3, recommendation_required),
    ]


UPDATES: dict[str, dict[str, Any]] = {
    # Skull radiography: the old AP/lateral entry was generic; the second
    # AP/lateral record contained craniovertebral-junction findings.
    "9afcc4d7-bf5c-43de-8301-e0bf47b0444b": {
        "name": "Radiografía de Cráneo (AP y Lateral)",
        "description": (
            "Radiografía de cráneo en proyecciones AP o PA y lateral, según la solicitud. "
            "No sustituye la TC en traumatismo craneal agudo cuando esta está indicada. "
            "Referencias: WHO Manual of Diagnostic Imaging; Dartmouth Health Skull Protocol; "
            "University of Utah Skull Protocol; ACR Head Trauma."
        ),
        "sections": template_sections(
            "Indicar proyecciones realmente obtenidas (AP/PA y lateral), posición del paciente, "
            "limitaciones por movilidad/trauma y calidad diagnóstica. No asumir proyecciones no realizadas.",
            "Calota y bóveda: continuidad cortical, lesiones focales o deformidad. "
            "Base del cráneo y estructuras visibles: describir según cobertura. "
            "Suturas y tejidos blandos incluidos: describir solo si evaluables. "
            "Artefactos, superposición o limitaciones: [especificar].",
            "Conclusión limitada a los hallazgos óseos demostrables en las proyecciones obtenidas. "
            "[Hallazgo principal / sin alteración ósea radiográfica identificable]. "
            "No inferir ausencia de lesión intracraneal a partir de radiografía simple.",
            "Si existe traumatismo craneal agudo o sospecha de lesión intracraneal, seguir el "
            "algoritmo clínico y los criterios ACR; la radiografía simple de cráneo no sustituye "
            "la TC cuando esta está indicada."
        ),
    },
    # This local eponym is retained, but no technique/anatomy is fabricated.
    "9b1b0766-2702-4ab6-8d1b-c26e05b9ac13": {
        "name": "Radiografía de Cráneo (Carrasquilla — protocolo local)",
        "description": (
            "Plantilla reservada para la proyección denominada Carrasquilla en el protocolo local. "
            "No se encontró una definición técnica independiente y verificable de este epónimo en "
            "las referencias consultadas; completar la técnica y las estructuras evaluadas según "
            "el protocolo institucional antes de usarla clínicamente."
        ),
        "sections": template_sections(
            "Documentar el protocolo local de Carrasquilla: posición, dirección y angulación del "
            "rayo central, punto de centrado, orientación del receptor y estructuras que se buscan. "
            "No usar una técnica supuesta ni sustituirla por Towne/Caldwell sin confirmación.",
            "Describir exclusivamente las estructuras óseas realmente incluidas y visibles en esta "
            "proyección: [estructuras / alineación / corticales / lesiones / limitaciones].",
            "Conclusión específica de la proyección realizada: [hallazgo / limitación / sin alteración "
            "ósea identificable en el área evaluada].",
            "Correlacionar con la indicación. Si se sospecha lesión intracraneal o trauma agudo, "
            "seguir el protocolo clínico de imagen; no considerar esta proyección equivalente a TC."
        ),
    },
    "a8d26dd9-61cb-4d75-8252-dca508094df5": {
        "name": "Telerradiografía Cefalométrica (Ortodoncia / Cirugía Ortognática)",
        "description": (
            "Estudio cefalométrico para planificación ortodóncica/ortognática. Registrar las "
            "proyecciones realmente realizadas y el análisis cefalométrico utilizado."
        ),
        "sections": template_sections(
            "Telerradiografía lateral estandarizada; añadir PA/frontal u otras proyecciones solo "
            "si fueron solicitadas. Registrar escala/calibración, posición natural de la cabeza, "
            "oclusión y trazado cefalométrico utilizado.",
            "Relaciones esqueléticas: SNA [ ], SNB [ ], ANB [ ], Wits [ ] mm. "
            "Patrón vertical: SN-GoGn/FMA [ ]. Relación dentaria: overjet [ ] mm, overbite [ ]. "
            "Tejidos blandos y simetría: [ ]. Describir limitaciones del trazado.",
            "Análisis cefalométrico: [clase esquelética / patrón vertical / discrepancia dentoalveolar / "
            "hallazgos relevantes para planificación]. No emitir medidas no calculadas.",
            "Correlacionar con evaluación clínica y modelos/escaneo dental. La planificación quirúrgica "
            "debe integrar el estudio clínico y las imágenes complementarias indicadas."
        ),
    },
    "64e71b27-0f8a-4c4b-bf8b-396440500975": {
        "name": "Telerradiografía de Cráneo (Cefalometría Lateral)",
        "description": (
            "Telerradiografía lateral para análisis cefalométrico. Plantilla distinta de la "
            "evaluación de la unión craneocervical."
        ),
        "sections": template_sections(
            "Proyección lateral cefalométrica estandarizada con escala/calibración; documentar "
            "posición natural de la cabeza, oclusión y condiciones que afecten el trazado.",
            "Base craneal y referencias cefalométricas: [ ]. Maxilar y mandíbula: SNA [ ], SNB [ ], "
            "ANB [ ], Wits [ ] mm. Patrón vertical: [ ]. Incisivos y relación dentaria: [ ]. "
            "Perfil de tejidos blandos: [ ].",
            "Síntesis cefalométrica: [relación sagital / patrón vertical / posición dentaria / "
            "hallazgo relevante]. Consignar solo mediciones realizadas.",
            "Correlacionar con examen ortodóncico y documentación clínica."
        ),
    },
    "c7bd9950-bda5-427f-ad91-cef39ef77c74": {
        "name": "Radiografía de Unión Craneocervical (proyecciones solicitadas)",
        "description": (
            "Estudio dirigido a la unión craneocervical. No debe confundirse con radiografía "
            "general de cráneo ni con telerradiografía cefalométrica. Las proyecciones deben "
            "adaptarse a la indicación y a la seguridad cervical."
        ),
        "sections": template_sections(
            "Indicar proyecciones obtenidas (lateral, AP, odontoidea u otras según solicitud). "
            "Documentar si se realizaron vistas dinámicas y confirmar que la movilización cervical "
            "estaba permitida. No realizar flexión/extensión si existe sospecha de lesión aguda "
            "inestable sin autorización clínica.",
            "Alineación occipito-atlanto-axoidea. Relación basion-dens y basion-axis si evaluables. "
            "Intervalo atlantodental anterior y posterior, simetría de masas laterales y odontoides. "
            "Describir fractura, subluxación, asimilación occipital u otra anomalía ósea si visible. "
            "Indicar limitaciones por superposición/proyección.",
            "Unión craneocervical: [alineación conservada / hallazgo específico / estudio limitado]. "
            "No diagnosticar malformación de Chiari ni compresión medular con radiografía simple.",
            "RM para evaluación de médula, fosa posterior y tejidos blandos; TC para detalle óseo, "
            "según sospecha clínica."
        ),
    },
    # CT head variants must not share a single generic brain template.
    "cf8d1d77-42b2-4917-ac71-f12888030d39": {
        "name": "TAC de Cráneo Simple (sin contraste)",
        "description": (
            "TC craneal sin contraste intravenoso. Protocolo de primera línea en numerosas "
            "situaciones urgentes para valorar hemorragia aguda, traumatismo y efecto de masa. "
            "Referencias: ACR CT Head Practice Parameter; RadiologyInfo Head CT."
        ),
        "sections": template_sections(
            "TC multidetector sin contraste IV desde base del cráneo hasta vértex. Documentar "
            "cobertura, espesor/reconstrucciones, calidad y artefactos. Revisar ventanas cerebral y ósea.",
            "Parénquima: atenuación y diferenciación sustancia gris-blanca; hemorragia, hipodensidad "
            "o lesión focal. Efecto de masa, línea media, cisternas y sistema ventricular. "
            "Surcos/espacios extraaxiales. Calota y base ósea. Senos paranasales y celdillas mastoideas "
            "incluidas. Comparación con estudios previos.",
            "TC craneal sin contraste: [hallazgo principal]. Si estudio agudo, indicar explícitamente "
            "presencia/ausencia de hemorragia intracraneal aguda, efecto de masa y signos de infarto "
            "territorial establecido cuando sean evaluables."
        ),
    },
    "a80b9f54-8323-4010-a535-6babea61cd23": {
        "name": "TAC de Cráneo sin y con Contraste IV",
        "description": (
            "TC craneal con adquisiciones pre y post contraste IV. Usar solo cuando la indicación "
            "requiera ambas fases; no es el protocolo rutinario de trauma/hemorragia aguda. "
            "Referencias: ACR CT Head Practice Parameter; RadiologyInfo Head CT."
        ),
        "sections": template_sections(
            "Adquisición basal sin contraste y adquisición posterior a contraste yodado IV. "
            "Documentar volumen/tasa de contraste según protocolo local, fases, cobertura y "
            "reconstrucciones. Registrar si hubo reacción o limitación técnica.",
            "Fase sin contraste: parénquima, hemorragia, calcificaciones y densidades basales. "
            "Fase postcontraste: patrón de realce parenquimatoso, meníngeo, vascular o de lesión focal. "
            "Sistema ventricular, cisternas, línea media, espacios extraaxiales, calota y senos "
            "paranasales incluidos. Comparación con estudios previos.",
            "TC craneal sin y con contraste: [hallazgo principal y patrón de realce]. "
            "Diferenciar hallazgos basales de los observados tras contraste."
        ),
    },
    "b74a6a9a-115d-4f28-9f39-d799e1580c8b": {
        "name": "TAC de Cráneo con Contraste IV",
        "description": (
            "TC craneal postcontraste IV para indicaciones seleccionadas. No equivale a una "
            "adquisición sin y con contraste. Referencias: ACR CT Head Practice Parameter; "
            "RadiologyInfo Head CT."
        ),
        "sections": template_sections(
            "TC craneal tras administración de contraste yodado IV, con fase y retardo según "
            "indicación/protocolo local. Documentar contraste, cobertura, reconstrucciones y "
            "limitaciones. Indicar si existe TC basal reciente para comparación.",
            "Realce de lesiones focales, parénquima, meninges y estructuras vasculares visibles. "
            "Edema, efecto de masa, línea media, sistema ventricular y espacios extraaxiales. "
            "Calota, base del cráneo y senos incluidos. Describir limitación para valorar sangre "
            "aguda/calcificaciones sin fase basal.",
            "TC craneal con contraste: [hallazgo y patrón de realce]. Precisar si la evaluación "
            "está limitada por ausencia de fase sin contraste."
        ),
    },
    "d0ece97e-97e6-4cf3-955e-6a87189c67d8": {
        "name": "TAC de Cráneo Espectral (Dual Energy)",
        "description": (
            "TC craneal con adquisición espectral/dual energy. Informar las reconstrucciones "
            "espectrales realmente disponibles; no asumir que todos los equipos generan los mismos mapas. "
            "Referencia: ACR–ASNR–SPR Practice Parameter for CT of the Head."
        ),
        "sections": template_sections(
            "TC craneal con protocolo espectral/dual energy según fabricante. Documentar modo de "
            "adquisición, contraste IV si se administró, reconstrucciones convencionales y espectrales "
            "disponibles (p. ej., virtual non-contrast o mapas de yodo, si aplican).",
            "Hallazgos en imágenes convencionales. Hallazgos en reconstrucciones espectrales "
            "disponibles: [material/iodine map/virtual non-contrast/artefact reduction]. "
            "Describir hemorragia, calcificación, material yodo, hueso y artefactos con correlación "
            "entre series. No inferir mapas que no fueron generados.",
            "TC espectral: [hallazgo principal]. Especificar qué reconstrucción sustenta la "
            "interpretación y cualquier limitación técnica."
        ),
    },
    "759e759d-c52a-4048-92ca-3cf1e7d5c075": {
        "name": "TAC de Perfusión Cerebral (CTP) — Ictus",
        "description": (
            "TC dinámica de perfusión cerebral para evaluación hemodinámica en contexto clínico "
            "seleccionado. Los umbrales y volúmenes dependen del software y deben interpretarse con "
            "la TC basal/angio-TC y el contexto clínico. Referencia: ACR–ASNR–SPR CT Perfusion Practice Parameter."
        ),
        "sections": template_sections(
            "Adquisición dinámica durante primer paso de bolo de contraste IV. Documentar cobertura, "
            "calidad temporal, movimiento, software/versión y procesamiento. Indicar si se acompaña "
            "de TC sin contraste y angio-TC.",
            "Mapas disponibles: CBF [ ], CBV [ ], MTT [ ], TTP [ ], Tmax [ ]. "
            "Núcleo isquémico estimado [ ] mL y tejido hipoperfundido/penumbra [ ] mL, solo si el "
            "software validado los proporciona. Localización vascular y concordancia con TC basal/CTA. "
            "Calidad de curvas arterial/venosa, movimiento y artefactos.",
            "CTP: [patrón de perfusión]. Informar mapas y volúmenes con nombre del software/umbral "
            "cuando estén disponibles. No declarar mismatch ni volumen de núcleo si el procesamiento "
            "no es válido o no está disponible.",
            "Integrar con TC sin contraste, angio-TC, hora de inicio/última vez bien y protocolo "
            "institucional de ictus. Los resultados automatizados no sustituyen la valoración clínica."
        ),
    },
}


# These are exact duplicate/misassigned legacy records. Deactivation preserves
# historical study references and avoids deleting records from the database.
DEACTIVATE = {
    "f7143b95-7388-40f5-a94a-cdedcff0f5ab": (
        "Duplicado de Radiografía de Cráneo (AP y Lateral); el contenido previo "
        "estaba mal asignado a unión craneocervical."
    ),
    "7ec24268-c987-4f7c-9c5c-a7b559950656": (
        "Duplicado de Radiografía de Cráneo (Carrasquilla); el contenido previo "
        "estaba mal asignado a unión craneocervical."
    ),
}


def migrate_sections_to_placeholders(sections: list[dict[str, Any]]) -> tuple[list[dict[str, Any]], bool]:
    """Move legacy prefilled report text into UI placeholders to avoid false normal reports."""
    updated = deepcopy(sections or [])
    changed = False
    for item in updated:
        old_default = (item.get("default_text") or "").strip()
        if old_default:
            if not (item.get("placeholder") or "").strip():
                item["placeholder"] = old_default
            item["default_text"] = ""
            changed = True
    return updated, changed


async def run(apply: bool) -> None:
    async with AsyncSessionLocal() as session:
        result = await session.execute(select(Template))
        templates = list(result.scalars().all())
        by_id = {str(item.id): item for item in templates}

        required_ids = set(UPDATES) | set(DEACTIVATE)
        missing = sorted(required_ids - set(by_id))
        if missing:
            raise RuntimeError(
                "La base de datos no coincide con la revisión esperada; faltan IDs: "
                + ", ".join(missing)
            )

        changed = 0
        global_placeholder_moves = 0
        for item in templates:
            new_sections, section_changed = migrate_sections_to_placeholders(item.sections or [])
            if section_changed:
                global_placeholder_moves += 1
                if apply:
                    item.sections = new_sections
                changed += 1

        for template_id, data in UPDATES.items():
            item = by_id[template_id]
            if apply:
                item.name = data["name"]
                item.description = data["description"]
                item.sections = data["sections"]
                item.updated_at = datetime.utcnow()
            changed += 1

        for template_id, reason in DEACTIVATE.items():
            item = by_id[template_id]
            if apply:
                item.is_active = False
                item.description = reason
                item.updated_at = datetime.utcnow()
            changed += 1

        active_after = sum(
            1 for item in templates
            if item.is_active and str(item.id) not in DEACTIVATE
        )
        print(f"Plantillas encontradas: {len(templates)}")
        print(f"Plantillas con texto prellenado movido a placeholder: {global_placeholder_moves}")
        print(f"Plantillas corregidas: {len(UPDATES)}")
        print(f"Duplicados desactivados (sin borrar referencias históricas): {len(DEACTIVATE)}")
        print(f"Cambios previstos: {changed}")
        print(f"Plantillas activas estimadas tras aplicar: {active_after}")
        if apply:
            await session.commit()
            print("Cambios guardados en la base de datos.")
        else:
            await session.rollback()
            print("DRY RUN: no se modificó la base de datos. Añada --apply para guardar.")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--apply", action="store_true", help="Persistir los cambios en la base de datos.")
    args = parser.parse_args()
    asyncio.run(run(apply=args.apply))


if __name__ == "__main__":
    main()
