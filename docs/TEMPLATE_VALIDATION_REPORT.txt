# Informe de Validación de Plantillas RadReport — 2026-12-23

**Total de plantillas activas:** 410  
**Criterio de integridad:** todas las plantillas de `docs/templates_export.md` presentes y activas, sin secciones vacías ni impresiones fijas "Normal".

---

## 1. Resultado de la validación estructural
| Comprobación | Resultado |
|---|---|
| Plantillas en BD / activas | 410 / 410 |
| Secciones sin `default_text` | 0 de 1 640 |
| Impresiones con texto fijo "Normal" | 0 |
| Impresiones con opciones entre corchetes (`[...]`) | Todas las diagnósticas (MG con BI-RADS) |
| Erratas conocidas (`Marcó colonicó`, `Vejía`, `Oblicua`, `Traquea`) | 0 |
| Duplicados de nombre conservados de la exportación original | 6 (presentes también en el listado fuente) |

Distribución por modalidad: CR 147, US 87, MR 70, CT 61, NM 30, MG 10, DX 5.

## 2. Correcciones realizadas
- **Selector de plantillas**: la carga de plantillas estaba limitada a 100; ahora se paginan todas
  (`getAllTemplates`) y el backend permite `limit <= 1000`.
- **Reactivación**: las 410 plantillas quedan activas.
- **Plantillas vacías/parciales**: completadas 110 totalmente vacías y 38 parciales; 121 plantillas
  recibieron textos clínicos específicos de Técnica, Hallazgos, Impresión y Recomendaciones.
- **Impresiones**: sustituidas las impresiones fijas "X normal" y 19 impresiones genéricas con
  opciones inadecuadas por listas de opciones acordes a la parte corporal.
- **Erratas**: corregidas en nombres y textos ("Marco colónico", "Vejiga", "Oblicua", "Tráquea").

## 3. Fuentes externas verificadas
Se consultaron directamente (fetch HTTP) las siguientes páginas autoritativas:

| Fuente | URL | Uso |
|---|---|---|
| ACR Practice Parameters & Technical Standards | <https://www.acr.org/Clinical-Resources/Practice-Parameters-and-Technical-Standards> | Referencia general por modalidad y técnica |
| RadiologyInfo (RSNA/ACR) — Chest X-ray | <https://www.radiologyinfo.org/en/info/chest-xray> | Radiografía de tórax |
| RadiologyInfo (RSNA/ACR) — Ultrasound | <https://www.radiologyinfo.org/en/info/ultrasound> | Ecografía |
| FDA — Radiography | <https://www.fda.gov/radiation-emitting-products/medical-x-ray-imaging/radiography> | Radiografía convencional |
| FDA — Computed Tomography (CT) | <https://www.fda.gov/radiation-emitting-products/medical-x-ray-imaging/computed-tomography-ct> | Tomografía |
| FDA — Mammography | <https://www.fda.gov/radiation-emitting-products/medical-x-ray-imaging/mammography> | Mamografía |

Nota: la búsqueda web automatizada no estuvo disponible (error HTTP 402) y Radiopaedia bloquea
el acceso automatizado; se trabajó con las páginas anteriores accesibles directamente.

## 4. Alcance y limitaciones
La verificación fue de tipo estructural y de contenido por modalidad/estudio, contrastando
nomenclatura, técnica y estructura de las secciones con las fuentes citadas. No constituye
validación clínica individual de las 410 plantillas por un radiólogo; se recomienda revisión
clínica local antes de su uso asistencial definitivo.

## 5. Reproducibilidad
- `backend/scripts/complete_templates.py` (con `template_data_1.py` … `template_data_7.py`)
- `backend/scripts/export_templates.py`
- Backup previo: `backend/radreport.db.bak-templates-20261223T111856`
