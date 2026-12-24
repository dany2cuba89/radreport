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
            "Referencias técnicas independientes: WHO Manual of Diagnostic Imaging; Dartmouth Health "
            "2025 Skull Protocol; South Georgia Radiology Skull/Facial Bones Protocol. Para trauma: "
            "ACR Head Trauma Criteria. WHO: https://portal.nu.edu.sa/documents/1881691/0/WHO_.The.WHO.Manual.of.Diagnostic.Imaging_Radiographic_Technique_and_Projections.pdf; "
            "Dartmouth: https://geiselmed.dartmouth.edu/radiology/wp-content/uploads/sites/47/2025/12/DX-Protocol-2025-Updated.pdf; "
            "South Georgia: https://southgeorgiaradiology.com/wp-content/uploads/2018/10/Radiography-Protocol-Skull-Facial-Bones.pdf."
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
            "Referencias: ACR–ASNR–SPR CT Head Practice Parameter; UT Southwestern CT Head Protocol; "
            "RadiologyInfo Head CT. ACR: https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=76; "
            "UT Southwestern: https://www.utsouthwestern.edu/departments/radiology/protocols/assets/Head.pdf; "
            "RadiologyInfo: https://www.radiologyinfo.org/en/info/headct."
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
    # Plain abdominal radiography: supine, erect/decubitus and KUB are not interchangeable.
    "f8887bce-2bc5-4740-8de2-f27a5fe3f3c1": {
        "name": "Radiografía Simple de Abdomen (Decúbito Supino)",
        "description": (
            "Radiografía abdominal AP en decúbito supino. Una proyección supina no excluye por sí "
            "sola neumoperitoneo ni obstrucción. Referencias: ACR–SAR–SPR Abdominal Radiography "
            "Practice Parameter; Clinical Tree Abdominal Radiography; BMJ Education & Practice."
        ),
        "sections": template_sections(
            "Proyección AP en decúbito supino. Incluir ambos flancos y abdomen desde las cúpulas "
            "diafragmáticas hasta la sínfisis púbica, según tamaño y protocolo. Documentar limitaciones.",
            "Patrón de gas intestinal y distribución. Calibre de intestino delgado y colon. "
            "Contenido fecal. Sombras de órganos y planos grasos si visibles. Calcificaciones "
            "y cuerpos extraños radiopacos. Huesos incluidos. Neumoperitoneo solo si hay signos "
            "directos visibles; una imagen supina negativa no lo descarta.",
            "Radiografía abdominal supina: [hallazgo principal]. Indicar si el patrón es no "
            "obstructivo, sugestivo de íleo/obstrucción o no concluyente, sin sobreinterpretar."
        ),
    },
    "c53f9af5-ed3c-4626-905c-3b9ac578335a": {
        "name": "Radiografía Simple de Abdomen (Erecto)",
        "description": (
            "Proyección abdominal en bipedestación o sedestación con rayo horizontal. Útil para "
            "niveles hidroaéreos y neumoperitoneo en el contexto apropiado. Referencias: ACR–SAR–SPR "
            "Abdominal Radiography Practice Parameter; Clinical Tree; BMJ Education & Practice."
        ),
        "sections": template_sections(
            "Proyección AP/PA en posición erecta con rayo horizontal. Documentar posición y tiempo "
            "en bipedestación antes de la exposición; incluir cúpulas diafragmáticas si se evalúa "
            "aire libre. Si el paciente no puede incorporarse, no etiquetar como erecto: usar la "
            "proyección de decúbito lateral correspondiente.",
            "Niveles hidroaéreos: número, distribución y altura relativa. Asas dilatadas y patrón "
            "de gas. Aire subdiafragmático o signos de neumoperitoneo. Calcificaciones y cuerpos "
            "extraños radiopacos. Describir limitaciones.",
            "Radiografía abdominal erecta: [hallazgo]. Los niveles hidroaéreos aislados no "
            "establecen por sí solos obstrucción mecánica."
        ),
    },
    "c6c08c83-2228-43af-b54c-0cad7e610c35": {
        "name": "Radiografía Simple de Abdomen (Serie)",
        "description": (
            "Serie abdominal con las proyecciones indicadas en la solicitud y protocolo local. "
            "No asumir que toda serie incluye las mismas vistas. Referencias: ACR–SAR–SPR Abdominal "
            "Radiography Practice Parameter; Clinical Tree; BMJ Education & Practice."
        ),
        "sections": template_sections(
            "Enumerar cada proyección realizada: [AP supino] [erecto con rayo horizontal] "
            "[decúbito lateral izquierdo/derecho] [tórax erecto, si se realizó]. Registrar "
            "posición, lateralidad y limitaciones de cada vista.",
            "Comparar las proyecciones: patrón de gas, calibre y distribución de asas; niveles "
            "hidroaéreos; signos de aire libre; calcificaciones/cuerpos extraños; hallazgos óseos. "
            "Precisar en qué proyección se identifica cada hallazgo.",
            "Serie abdominal: [hallazgo principal]. Integrar los hallazgos de todas las vistas y "
            "señalar si el estudio es limitado o no concluyente."
        ),
    },
    "a4f2514d-2c9f-4b4c-acb7-c61dd72cb897": {
        "name": "Radiografía Simple de Abdomen (Erecto y Decúbito)",
        "description": (
            "Estudio con proyecciones erecta y en decúbito según orden. Registrar qué decúbito "
            "se utilizó; no confundir con la serie abdominal completa si no se obtuvo proyección "
            "supina o torácica."
        ),
        "sections": template_sections(
            "Documentar por separado proyección erecta y proyección en decúbito: posición del "
            "paciente, orientación del rayo (horizontal cuando corresponda), lateralidad del "
            "decúbito y cobertura anatómica.",
            "Vista erecta: niveles hidroaéreos y aire libre. Vista en decúbito: distribución del "
            "gas, niveles y signos de obstrucción/perforación. Correlacionar ambas vistas y describir "
            "hallazgos no evaluables por posición.",
            "Estudio abdominal erecto y en decúbito: [hallazgo integrado]."
        ),
    },
    "c2d30e06-9b96-4c7c-acd8-a713a63277b1": {
        "name": "Radiografía de Abdomen Pediátrica (Protocolo de Obstrucción)",
        "description": (
            "Plantilla pediátrica dirigida a sospecha de obstrucción. Adaptar proyecciones a edad "
            "y condición clínica; evitar repetir imágenes sin justificación. Referencias: ACR–SAR–SPR "
            "Abdominal Radiography Practice Parameter; ACR Suspected Small-Bowel Obstruction; BMJ."
        ),
        "sections": template_sections(
            "Indicar edad y condición clínica. Registrar proyecciones realizadas (AP supino, "
            "horizontal beam erecto/decúbito, lateral cruzada si está indicada por protocolo neonatal). "
            "Documentar cobertura y limitaciones; no forzar posiciones.",
            "Distribución y calibre de asas. Patrón de gas distal/rectal. Niveles hidroaéreos. "
            "Pared intestinal: neumatosis si visible. Gas portal, neumoperitoneo, masa o calcificación. "
            "En neonatos, describir el patrón según sospecha y proyección obtenida.",
            "Estudio pediátrico: [hallazgo]. Indicar si hay patrón obstructivo, hallazgos que sugieran "
            "complicación o estudio no concluyente. No asignar etiología definitiva solo por radiografía.",
            "Correlación pediátrica urgente si se sospecha obstrucción, isquemia, perforación o "
            "enterocolitis necrosante. Considerar ecografía/TC/fluoroscopia según edad, indicación "
            "y protocolo institucional."
        ),
    },
    "390db0cd-8f88-47ee-964b-d3bc664e7da0": {
        "name": "Radiografía Simple de Abdomen (KUB — Riñones, Uréteres y Vejiga)",
        "description": (
            "Radiografía simple KUB dirigida al tracto urinario. La sensibilidad depende de la "
            "composición/radiopacidad del cálculo; un KUB negativo no excluye litiasis."
        ),
        "sections": template_sections(
            "Proyección AP en decúbito supino que incluya ambos riñones, trayecto ureteral y vejiga. "
            "Documentar preparación si se indicó, cobertura y artefactos.",
            "Sombras renales y contornos cuando visibles. Calcificaciones en proyección renal, "
            "trayecto ureteral y vejiga: número, tamaño, localización y lateralidad. Diferenciar "
            "posibles flebolitos u otras calcificaciones cuando sea posible. Gas/fecaloma que limite "
            "la evaluación. Estructuras óseas incluidas.",
            "KUB: [litiasis radiopaca / calcificación indeterminada / sin cálculo radiopaco visible]. "
            "No excluir litiasis radiolúcida ni obstrucción urinaria con una radiografía negativa.",
            "Ecografía o TC sin contraste según sospecha clínica, evolución y protocolo local."
        ),
    },
    # Chest projections are separate protocols, not interchangeable templates.
    "9e0714ba-02d0-41e6-a860-31f881e089d9": {
        "name": "Radiografía de Tórax (AP Portátil)",
        "description": (
            "Radiografía frontal AP portátil. La magnificación cardíaca y la inspiración limitada "
            "pueden afectar la valoración. Referencias: ACR Chest Radiography Practice Parameter; "
            "St Vincent's Adult X-ray Protocols; Merck Manual Chest Imaging."
        ),
        "sections": template_sections(
            "Proyección AP portátil, documentando posición (supino/semierecto/erecto), distancia "
            "y limitaciones. Incluir ambos vértices y senos costofrénicos cuando sea posible. "
            "Anotar rotación, inspiración y dispositivos superpuestos.",
            "Pulmones y pleuras: opacidades, atelectasia, derrame, neumotórax. Silueta cardíaca y "
            "mediastino teniendo en cuenta magnificación AP. Diafragmas. Huesos. Posición de tubos, "
            "catéteres, electrodos y otros dispositivos, con extremo y complicaciones visibles.",
            "Tórax AP portátil: [hallazgo principal]. No diagnosticar cardiomegalia solo por "
            "magnificación de una proyección AP portátil."
        ),
    },
    "ea6ea632-1406-486a-ae9d-b292b58cc07c": {
        "name": "Radiografía de Tórax (Apical Lordótica)",
        "description": (
            "Proyección AP lordótica para despejar los vértices pulmonares de las clavículas. "
            "Referencias: ACR Chest Radiography Practice Parameter; Dartmouth Health Chest Protocol; "
            "St Vincent's Adult X-ray Protocols."
        ),
        "sections": template_sections(
            "Proyección AP lordótica; documentar si se obtuvo como vista aislada o adicional a PA. "
            "Confirmar que las clavículas se proyectan por encima de los vértices y que ambos "
            "ápices están incluidos.",
            "Vértices pulmonares: opacidad, nódulo, cavitación, engrosamiento pleural o asimetría. "
            "Clavículas y primeras costillas. Comparación con PA/lateral si disponibles. "
            "Describir superposición o rotación.",
            "Proyección lordótica apical: [hallazgo específico de los vértices]. No extrapolar "
            "la valoración de todo el tórax si el campo fue limitado."
        ),
    },
    "2b560cb1-85b7-4580-b894-191384164a6b": {
        "name": "Radiografía de Tórax (PA y Lateral)",
        "description": (
            "Estudio torácico estándar en bipedestación: PA y lateral izquierda, si el paciente "
            "puede tolerarlo. Referencias: ACR Chest Radiography Practice Parameter; Dartmouth Health "
            "Chest Protocol; St Vincent's Adult X-ray Protocols; Merck Manual."
        ),
        "sections": template_sections(
            "Proyecciones PA erecta y lateral izquierda erecta, preferentemente en inspiración "
            "máxima. Documentar si se modificó a AP, sedestación o portátil. Evaluar rotación, "
            "inspiración, penetración y cobertura.",
            "Pulmones desde vértices hasta senos costofrénicos. Pleuras y cisuras. Silueta cardíaca "
            "(índice cardiotorácico solo si proyección PA adecuada), mediastino e hilios. Diafragmas. "
            "Huesos y tejidos blandos. Correlacionar hallazgos en ambas proyecciones.",
            "Tórax PA y lateral: [hallazgo principal]. Indicar localización lobar/segmentaria y "
            "si el hallazgo se confirma en ambas proyecciones."
        ),
    },
    "ec099914-9c89-447a-bb51-4f499929b29c": {
        "name": "Radiografía de Tórax (Decúbito Lateral)",
        "description": (
            "Proyección torácica en decúbito lateral con rayo horizontal, útil para valorar "
            "movilidad de derrame pleural o neumotórax según el lado solicitado. Referencias: ACR "
            "Chest Radiography Practice Parameter; Dartmouth Health Chest Protocol; Merck Manual."
        ),
        "sections": template_sections(
            "Proyección en decúbito lateral derecho/izquierdo [especificar], con rayo horizontal. "
            "Registrar qué lado queda abajo y si la vista se solicita para derrame o neumotórax.",
            "Líquido pleural: cantidad y movilidad hacia el lado dependiente. Aire pleural: "
            "localización en el lado no dependiente. Pulmón adyacente y limitaciones por posición. "
            "No confundir lateralidad del paciente con lado apoyado.",
            "Tórax en decúbito lateral [derecho/izquierdo]: [derrame libre/móvil, loculado, "
            "neumotórax u otro hallazgo]."
        ),
    },
    "bb1b5ed7-d103-4ee8-a995-f0cf0e1c4710": {
        "name": "Radiografía de Tórax (Inspiración y Espiración)",
        "description": (
            "Proyecciones en inspiración y espiración para una pregunta clínica concreta, por "
            "ejemplo neumotórax pequeño o atrapamiento aéreo. No sustituye TC cuando esta está indicada."
        ),
        "sections": template_sections(
            "Obtener y etiquetar proyección en inspiración y en espiración; documentar posición, "
            "cooperación y limitaciones. Confirmar que ambas imágenes son comparables.",
            "Comparar volumen pulmonar, movilidad diafragmática y cambios de transparencia. "
            "Buscar neumotórax visible, atrapamiento aéreo/asimetría de vaciamiento y hallazgos "
            "pleuropulmonares asociados. Describir limitaciones por esfuerzo insuficiente.",
            "Tórax inspiración/espiración: [hallazgo comparativo]. No excluir neumotórax pequeño "
            "si la técnica o la calidad son insuficientes."
        ),
    },
    "df77c044-5298-45ed-9732-81caec94c448": {
        "name": "Telecardiograma / Perfilograma Torácico",
        "description": (
            "Plantilla para telecardiograma y/o perfilograma torácico. Registrar si se obtuvo "
            "proyección PA de distancia larga y si el perfil corresponde a una lateral torácica."
        ),
        "sections": template_sections(
            "Indicar estudio realizado: [telecardiograma PA de distancia larga / perfilograma lateral / "
            "ambos]. Registrar posición, inspiración, distancia foco-receptor si conocida y calidad.",
            "Silueta cardíaca y relación cardiotorácica solo si la proyección PA y la inspiración "
            "son adecuadas. Contornos mediastínicos, vascularidad pulmonar, campos pulmonares, "
            "diafragmas y estructuras óseas. En perfil, describir hallazgos retroesternales y "
            "retrocardíacos si evaluables.",
            "Telecardiograma/perfilograma: [hallazgo]. No calcular índice cardiotorácico en AP "
            "portátil ni en proyección rotada o subinspirada."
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
    "f0bd089b-1b23-4e09-a660-393b309a24ad": "Duplicado de Radiografía de Tórax (AP Portátil).",
    "3dd1a38a-695e-44f4-9411-3378242be041": "Duplicado de proyección de tórax lordótica/apical lordótica; conservar la plantilla Apical Lordótica.",
    "413059e6-64fc-474e-948a-6051043aa99b": "Duplicado de proyección de tórax lordótica; conservar la plantilla Apical Lordótica.",
    "464b646c-3c78-4e6e-b326-7776dce38839": "Duplicado de Radiografía de Tórax (PA y Lateral).",
    # Umbrella records are retired only where the catalog already contains
    # dedicated, active templates for the constituent examinations.
    "90d1d854-3649-46aa-93bd-65c92dadcb9e": "Plantilla paraguas retirada: existen plantillas independientes para abdomen supino, erecto y serie.",
    "64c5bc31-85bf-4613-92dd-098635f67fda": "Plantilla paraguas retirada: usar la plantilla específica del segmento vertebral solicitado.",
    "b11defb6-6efd-45dc-94b6-7865633c79b3": "Plantilla paraguas retirada: usar la plantilla individual de la extremidad/articulación estudiada.",
    "45345550-177d-42a5-b132-5cda1601f625": "Plantilla paraguas retirada: existen plantillas independientes para mamografía bilateral, unilateral y biopsia estereotáxica.",
    "6b845034-8813-4b43-b643-3e645f3c242a": "Plantilla paraguas retirada: usar la plantilla del procedimiento urológico contrastado específico.",
    "2e1bdbd9-3c54-4d71-8d29-cee00f61493d": "Plantilla paraguas retirada: existen plantillas independientes para los protocolos abdominales específicos.",
    "8e259d95-0f29-4d07-a41e-77f1af325006": "Plantilla paraguas retirada: separar angio-TC coronaria, aórtica y pulmonar según el estudio solicitado.",
    "6c5dea9a-603c-4269-b3f0-18756a58724c": "Plantilla paraguas retirada: usar TC craneal, facial/orbitario, selar o mastoideo específico.",
    "ac1b1dc1-e87e-4ee3-9285-3567ce85e355": "Plantilla paraguas retirada: existen plantillas independientes para TC torácica simple, contraste, angio-TC y nódulo.",
    "2c061615-4618-49de-82c2-a0aed294b6cf": "Plantilla paraguas retirada: usar el protocolo cerebral específico (rutina, contraste, epilepsia, tumor, demencia o EM).",
    "687d9aac-06be-4def-a60a-94651f3d45ba": "Plantilla paraguas retirada: usar la plantilla específica de columna cervical, dorsal, lumbar o lumbosacra.",
    "dd86589d-41c8-456d-a7e1-405b201c1d76": "Plantilla paraguas retirada: usar el protocolo abdominal/hepático, pancreático, renal o vascular específico.",
    "31416d8f-7426-414d-964d-21a809bdc650": "Plantilla paraguas retirada: usar la plantilla de la articulación específica.",
    "383bc749-ab02-415c-b595-e480ba5a1da3": "Plantilla paraguas retirada: usar la plantilla pélvica ginecológica, rectal o urológica específica.",
    "ac761238-6a22-4943-9069-2ec61bcf9110": "Plantilla paraguas retirada: usar ecografía abdominal completa, superior, renal, vesical o vascular específica.",
    "32b6981f-0c3e-44e7-8c9a-968dee3e99cf": "Plantilla paraguas retirada: usar la plantilla obstétrica por trimestre, gemelar o 3D/4D específica.",
    "00b5c1aa-480a-4c1e-96df-ea4e676014d8": "Plantilla paraguas retirada: usar la plantilla MSK/pediátrica de la región anatómica específica.",
    "cf005ab6-cca7-4b2b-93b3-8f8c61a69c90": "Plantilla paraguas retirada: existen plantillas independientes para tórax PA/lateral, portátil, lordótica, decúbito e inspiración/espiración.",
    "5a73e602-5130-496b-957f-ea1d3e7a1b90": "Plantilla paraguas retirada: usar la plantilla obstétrica del trimestre correspondiente.",
    "5f8fd408-2cda-44d2-a4dd-80222dd39c5f": "Plantilla paraguas retirada: existen plantillas independientes para ecografía mamaria bilateral y unilateral.",
    "c829b4d0-fc8f-4fbe-9760-0c1379baef6f": "Plantilla paraguas retirada: usar Eco-Doppler arterial de miembros inferiores o superiores según el territorio.",
    "1d2290a5-f179-4ecc-87fa-348de5e35497": "Plantilla paraguas retirada: usar el protocolo vascular específico (carotídeo, arterial/venoso de miembros o abdominal).",
    "4dca4de3-5dad-43d6-b06a-2a6358ee117c": "Plantilla paraguas retirada: seleccionar ecografía pélvica abdominal o transvaginal según la vía realizada.",
    "be92e619-ea8d-4157-bcc0-b6b4afa6f1a0": "Plantilla paraguas retirada: seleccionar la plantilla pélvica, obstétrica, transrectal o cervicométrica específica."
    "e65e1b44-24c0-45ef-934e-206277ccb083": "Plantilla paraguas retirada: usar la plantilla urológica o vascular específica.",
    "8bca37ec-18d5-4d9c-bbb4-0a02240886d3": "Plantilla paraguas retirada: usar ecocardiograma transtorácico, transesofágico o de estrés específico.",
    "a12ffdc1-a2a5-465f-b488-49569ce0474a": "Plantilla paraguas retirada: perfusión miocárdica y ventriculografía nuclear son estudios diferentes.",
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
                item.is_active = True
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
            if str(item.id) in UPDATES
            or (item.is_active and str(item.id) not in DEACTIVATE)
        )
        print(f"Plantillas encontradas: {len(templates)}")
        print(f"Plantillas con texto prellenado movido a placeholder: {global_placeholder_moves}")
        print(f"Plantillas corregidas: {len(UPDATES)}")
        print(f"Plantillas duplicadas/paraguas desactivadas (sin borrar referencias históricas): {len(DEACTIVATE)}")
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
