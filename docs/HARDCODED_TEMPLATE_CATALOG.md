# RadReport — catálogo de plantillas versionado

## Fuente oficial

Las plantillas oficiales se distribuyen con el código en
`backend/app/data/radiology_templates/`, separadas por modalidad:

- `cr.json`
- `ct.json`
- `dx.json`
- `mg.json`
- `mr.json`
- `nm.json`
- `pt.json` (PET/CT)
- `us.json`

Estado de la rama `feat/hardcoded-radiology-catalog` tras la limpieza preproducción y tandas de auditoría: **425 definiciones**, todas activas. Las 157 plantillas retiradas se eliminaron físicamente de los JSON; sus UUID y motivos de retirada permanecen solo en la auditoría documental. Esta decisión es válida porque la aplicación aún no está en producción y no hay informes reales que dependan de esos UUID. Las plantillas oficiales son contenido versionado en código, no filas SQL.

La aplicación carga los JSON al iniciar. La validación no depende de un total fijo de plantillas: comprueba que el catálogo exista, que los UUID sean únicos y que cada registro mantenga cuatro secciones. Así, las tandas futuras pueden ampliar el catálogo sin dejar obsoleto el cargador.

## Plantillas personalizadas

La tabla SQL `templates` queda reservada a plantillas adicionales creadas por
especialistas o administradores. Se identifican mediante `created_by`. El API combina
el catálogo versionado con esas plantillas personalizadas. Las plantillas oficiales son
de solo lectura; se pueden duplicar para crear una variante propia.

Al desactivar una plantilla personalizada, la fila se conserva para que los estudios
históricos que la referencian sigan pudiendo recuperar su definición.

## Referencias desde los estudios

`studies.template_id` conserva el UUID de la plantilla, pero ya no tiene una clave
foránea hacia `templates`. Así, un estudio puede referenciar una plantilla oficial
que solo existe en el paquete de la aplicación. Los estudios existentes conservan sus
UUID y sus informes; la migración elimina únicamente las filas SQL cuyos UUID figuran
en el catálogo oficial incluido en la versión desplegada, y deja las plantillas personalizadas.

La migración está en
`backend/alembic/versions/7d8a9b0c1e2f_hardcode_official_template_catalog.py`.
Se aplica con el flujo habitual de despliegue de Alembic (`alembic upgrade head`).

## Edición y seguridad clínica

- `default_text` permanece vacío en las plantillas oficiales: ningún hallazgo normal se
  introduce automáticamente en un informe.
- `placeholder` contiene la guía de redacción y se muestra solo como ayuda.
- Para personalizar una plantilla oficial, duplicarla; no editar el catálogo en producción.
- El catálogo oficial distribuido contiene solo plantillas activas; las retiradas no se conservan como registros inactivos.
- Los contenidos heredados del export no se consideran validados por el mero hecho de
  estar incluidos en el catálogo.

## Estado de auditoría clínica

La auditoría documentada por definición está en `docs/AUDITORIA_CLINICA_EXTERNA.md`.
Tras eliminar los registros retirados, el catálogo distribuido contiene 425 UUID únicos; los 425 tienen una entrada de revisión individual documentada. Esto no significa que la auditoría semántica integral de las 420 plantillas activas esté concluida; esa revisión continúa. El registro de auditoría conserva referencias históricas únicamente como trazabilidad y no como datos cargados por la aplicación.
La integración en código no equivale a validación clínica.

Para añadir o corregir una plantilla oficial, editar el JSON de la modalidad
correspondiente, conservar el UUID de los registros existentes y mantener cuatro
secciones (`technique`, `findings`, `impression`, `recommendations`). No reutilizar
UUID históricos de otras plantillas.


## Estado tras Tanda 74

- Total: **515** definiciones; **392** activas; **123** inactivas.
- Conteos por modalidad: CR 159 (113 activas); CT 64 (53 activas); DX 5 (5 activas); MG 10 (10 activas); MR 93 (70 activas); NM 57 (37 activas); PT 4 (2 activas); US 124 (102 activas).
- Auditoría individual: **355 UUID** documentados; **160 pendientes**. El detalle ejecutable está en `docs/PLAN_AUDITORIA_CLINICA_PENDIENTE.md`.


## Estado tras Tanda 75

- Total: **516** definiciones; **385** activas; **131** inactivas.
- Modalidades: CR 160 (106 activas); CT 63 (53 activas); DX 5 (5 activas); MG 10 (10 activas); MR 93 (70 activas); NM 57 (37 activas); PT 4 (2 activas); US 124 (102 activas).
- Auditoría individual: **368 UUID** documentados; **148 pendientes**. Inventario: `docs/PLAN_AUDITORIA_CLINICA_PENDIENTE.md`.


## Estado tras Tanda 76

- Total: **516** definiciones; **382** activas; **134** inactivas.
- Modalidades: CR 160 (103 activas); CT 63 (53 activas); DX 5 (5 activas); MG 10 (10 activas); MR 93 (70 activas); NM 57 (37 activas); PT 4 (2 activas); US 124 (102 activas).
- Auditoría individual: **386 UUID** documentados; **130 pendientes**. Inventario: `docs/PLAN_AUDITORIA_CLINICA_PENDIENTE.md`.


## Estado tras Tanda 77

- Total: **521** definiciones; **383** activas; **138** inactivas.
- Modalidades: CR 165 (104 activas); CT 63 (53 activas); DX 5 (5 activas); MG 10 (10 activas); MR 93 (70 activas); NM 57 (37 activas); PT 4 (2 activas); US 124 (102 activas).
- Auditoría individual: **398 UUID** documentados; **123 pendientes**. Inventario: `docs/PLAN_AUDITORIA_CLINICA_PENDIENTE.md`.


## Estado tras Tanda 78

- Total: **521** definiciones; **381** activas; **140** inactivas.
- Modalidades: CR 165 (102 activas); CT 63 (53 activas); DX 5 (5 activas); MG 10 (10 activas); MR 93 (70 activas); NM 57 (37 activas); PT 4 (2 activas); US 124 (102 activas).
- Auditoría individual: **408 UUID** documentados; **113 pendientes**. Inventario: `docs/PLAN_AUDITORIA_CLINICA_PENDIENTE.md`.


## Estado tras Tanda 79

- Total: **521** definiciones; **381** activas; **140** inactivas.
- Modalidades: CR 165 (102 activas); CT 63 (53 activas); DX 5 (5 activas); MG 10 (10 activas); MR 93 (70 activas); NM 57 (37 activas); PT 4 (2 activas); US 124 (102 activas).
- Auditoría individual: **421 UUID** documentados; **111 pendientes**. Inventario: `docs/PLAN_AUDITORIA_CLINICA_PENDIENTE.md`.


## Estado tras Tanda 80

- Total: **522** definiciones; **381** activas; **141** inactivas.
- Modalidades: CR 166 (102 activas); CT 63 (53 activas); DX 5 (5 activas); MG 10 (10 activas); MR 93 (70 activas); NM 57 (37 activas); PT 4 (2 activas); US 124 (102 activas).
- Auditoría individual: **420 UUID del catálogo** documentados; **105 pendientes**. Inventario exacto: `docs/PLAN_AUDITORIA_CLINICA_PENDIENTE.md`.
- Tanda 80: VCUG/cistografía retrógrada/RUG separadas; escaneogramas de miembros y columna delimitados; plantilla DXA/QUS paraguas retirada.


## Estado tras Tanda 81

- Total: **522** definiciones; **378** activas; **144** inactivas.
- Modalidades: CR 166 (99 activas); CT 63 (53 activas); DX 5 (5 activas); MG 10 (10 activas); MR 93 (70 activas); NM 57 (37 activas); PT 4 (2 activas); US 124 (102 activas).
- Auditoría individual: **424 UUID del catálogo** documentados; **98 pendientes**.


## Estado tras Tanda 82

- Total: **522** definiciones; **378** activas; **144** inactivas.
- Auditoría individual: **440 UUID del catálogo** documentados; **82 pendientes**.
- Tanda 82: 16 UUID históricos de paraguas CT/MR/NM/PET revisados como inactivos sustituidos.


## Estado tras Tanda 83

- Total: **522** definiciones; **378** activas; **144** inactivas.
- Auditoría individual: **442 UUID del catálogo** documentados; **80 pendientes**.
- Tanda 83: revisados PET SSTR (68Ga/64Cu-DOTATATE) y 123I-MIBG; sin cambios porque ya cumplen separación y documentación técnica.


## Estado tras Tanda 84A

- Total: **525** definiciones; **378** activas; **147** inactivas.
- Modalidades: CR 169 (102 activas); CT 63 (53 activas); DX 5 (5 activas); MG 10 (10 activas); MR 93 (70 activas); NM 57 (37 activas); PT 4 (2 activas); US 124 (99 activas).
- Auditoría individual: **446 UUID del catálogo** documentados; **79 pendientes**.
- Tanda 84A: plantillas independientes para nefrostomía, drenaje pleural y colecistostomía; drenaje genérico limitado a abscesos/colecciones.


## Estado tras Tanda 84

- Total: **525** definiciones; **378** activas; **147** inactivas.
- Modalidades: CR 169 (102 activas); CT 63 (53 activas); DX 5 (5 activas); MG 10 (10 activas); MR 93 (70 activas); NM 57 (37 activas); PT 4 (2 activas); US 124 (99 activas).
- Auditoría individual: **459 UUID del catálogo** documentados; **66 pendientes**.


## Estado tras Tanda 84B

- Total: **525** definiciones; **378** activas; **147** inactivas.
- Modalidades: CR 169 (102 activas); CT 63 (53 activas); DX 5 (5 activas); MG 10 (10 activas); MR 93 (70 activas); NM 57 (37 activas); PT 4 (2 activas); US 124 (99 activas).
- Auditoría individual: **459 UUID del catálogo** documentados; **66 pendientes**.
- Tanda 84B: protocolos US urológicos y de cuello separados; correcciones de ecografía renal/abdominal, rodilla y suprarrenales.


## Estado tras Tanda 85

- Total: **525** definiciones; **378** activas; **147** inactivas.
- Modalidades: CR 169 (102 activas); CT 63 (53 activas); DX 5 (5 activas); MG 10 (10 activas); MR 93 (70 activas); NM 57 (37 activas); PT 4 (2 activas); US 124 (99 activas).
- Auditoría individual: **467 UUID del catálogo** documentados; **58 pendientes**. Inventario exacto: `docs/PLAN_AUDITORIA_CLINICA_PENDIENTE.md`.
- Tanda 85: correcciones de radiografía musculoesquelética, tórax portátil y limitaciones de proyecciones.


## Estado tras Tanda 86

- Total: **528** definiciones; **380** activas; **148** inactivas.
- Modalidades: CR 169 (102 activas); CT 63 (53 activas); DX 5 (5 activas); MG 10 (10 activas); MR 93 (70 activas); NM 57 (37 activas); PT 4 (2 activas); US 127 (101 activas).
- Auditoría individual: **477 UUID del catálogo** documentados; **51 pendientes**.
- Tanda 86: protocolos TCD, carotídeo, biliar, tiroideo y mamario separados/actualizados.


## Estado tras Tanda 87

- Total: **528** definiciones; **380** activas; **148** inactivas.
- Auditoría individual: **504 UUID del catálogo** documentados; **24 pendientes**.
- Tanda 87: 11 plantillas activas CR corregidas y 15 UUID históricos inactivos revisados como sustituidos.

## Estado tras Tanda 88

- Total: **528** definiciones; **380** activas; **148** inactivas.
- Modalidades: CR 169 (102 activas); CT 63 (53 activas); DX 5 (5 activas); MG 10 (10 activas); MR 93 (70 activas); NM 57 (37 activas); PT 4 (2 activas); US 127 (101 activas).
- UUID únicos: **528**; auditoría individual documentada: **528**; pendientes por UUID: **0**.
- Tanda 88: revisión individual de los 24 UUID US pendientes; correcciones focales en glándulas salivales, hombro MSK, mama unilateral, riñón/vejiga, ganglios cervicales y ecografía de partes blandas. Los paraguas históricos revisados permanecen inactivos.
- Se añadió `backend/tests/unit/test_template_catalog_data.py` como regresión estática del catálogo y guardrails de Tanda 88; no se ha ejecutado.
- Pendientes técnicos: pytest, build, integración del selector, migración Alembic y revisión de CI. No se han ejecutado ni se declara merge/deploy.


## Estado vigente — 2026-12-25 (Tanda 184)

- Catálogo activo: **425** plantillas; 425 UUID únicos; 0 duplicados; 0 inactivas.
- Segunda pasada semántica documentada: **145/425**; pendientes: **280/425**. CR 100/117; DX 5/5; NM 37/37; PT 3/3.
- Validación independiente final: **0/425**; aprobación clínica/institucional: **0/425**.
- Rama activa de continuación: `feat/hardcoded-radiology-catalog`; PR #3 abierto como borrador. No fusionar hasta CI verde y cierre de validaciones.
- El contenido `sections[].default_text` sigue vacío en las plantillas oficiales. `sections[].placeholder` es guía y no se inserta en informes. El campo superior heredado `defaults` no sustituye la distinción anterior.
