# Resumen de Validación y Correcciones RadReport — 2026-12-23

## Estado final de la base de datos
| Métrica | Valor |
|---------|-------|
| Plantillas totales | **410** |
| Plantillas activas | **410** (100 %) |
| Secciones totales | **1 640** |
| Secciones con `default_text` vacío | **0** |
| Impresiones con texto fijo "Normal" | **0** |
| Modalidades | CR 147, US 87, MR 70, CT 61, NM 30, MG 10, DX 5 |
| Partes corporales | 126 |

> Todas las plantillas de `docs/templates_export.md` están presentes y activas en la app.

## Correcciones aplicadas
1. **Selector de plantillas vacío**: el frontend solicitaba `limit: 100` y existían 410 plantillas.
   - Backend: `GET /api/v1/templates` admite ahora `limit` hasta 1000.
   - Frontend: nuevo `templateService.getAllTemplates()` con carga paginada; usado en
     `StudyEditorPage.tsx`, `TemplatesPage.tsx` y `StudiesPage.tsx`.
2. **Reactivación**: las 410 plantillas se marcaron activas (antes 196).
3. **Contenido**:
   - 121 plantillas reescritas con textos clínicos específicos (Técnica, Hallazgos,
     Impresión con opciones `[...]`, Recomendaciones).
   - Rellenadas las 110 plantillas totalmente vacías y las 38 parciales.
   - Sustituidas las impresiones fijas tipo "Tórax normal", "Hombro normal", etc. por
     listas de opciones entre corchetes.
   - Corregidas 19 impresiones genéricas con opciones inadecuadas (p. ej. Neumonía/Derrame
     en cráneo, columna o extremidades) por opciones propias de la parte corporal.
4. **Erratas**: "Marcó colonicó" → "Marco colónico", "Vejía" → "Vejiga", "Oblícua" → "Oblicua",
   "Traquea" → "Tráquea".
5. **Documentación**: regenerados `docs/templates_export.md` y `.txt` desde la BD.

## Fuentes externas consultadas y verificadas
Se accedió directamente a las páginas (no se pudo usar búsqueda web automatizada):
- ACR Practice Parameters and Technical Standards — <https://www.acr.org/Clinical-Resources/Practice-Parameters-and-Technical-Standards>
- RadiologyInfo.org (RSNA/ACR), Radiografía de tórax — <https://www.radiologyinfo.org/en/info/chest-xray>
- RadiologyInfo.org (RSNA/ACR), Ecografía — <https://www.radiologyinfo.org/en/info/ultrasound>
- FDA, Radiography — <https://www.fda.gov/radiation-emitting-products/medical-x-ray-imaging/radiography>
- FDA, Computed Tomography (CT) — <https://www.fda.gov/radiation-emitting-products/medical-x-ray-imaging/computed-tomography-ct>
- FDA, Mammography — <https://www.fda.gov/radiation-emitting-products/medical-x-ray-imaging/mammography>

Estas fuentes se usaron como referencia de modalidades, técnica y nomenclatura de reporte.
La revisión fue estructural y de contenido por modalidad/estudio; no sustituye la revisión
clínica individual por un radiólogo de cada una de las 410 plantillas.

## Copia de seguridad
`backend/radreport.db.bak-templates-20261223T111856` (estado previo a los cambios de plantillas).

## Scripts añadidos
- `backend/scripts/complete_templates.py` + `template_data_1.py` … `template_data_7.py`
- `backend/scripts/export_templates.py`
