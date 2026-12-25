# Inventario de auditoría clínica del catálogo RadReport

Rama: `feat/hardcoded-radiology-catalog`  
PR: https://github.com/dany2cuba89/radreport/pull/2  
Última actualización: Tanda 87.

## Estado global

- Definiciones hardcoded: **528**.
- Activas: **380**.
- Inactivas/históricas: **148**.
- UUID únicos: **528**.
- UUID del catálogo con revisión individual documentada: **504**.
- Pendientes de revisión individual: **24**.

«Revisado» significa que el UUID existe en el catálogo y aparece en una revisión individual de `AUDITORIA_CLINICA_EXTERNA.md`; no equivale a certificación clínica.

## Corregido

- Arquitectura: catálogo oficial JSON versionado; SQL reservado a plantillas personalizadas.
- UUID históricos conservados y cuatro secciones estables por plantilla.
- Tandas 1–87 documentadas con fuentes y decisiones en `docs/AUDITORIA_CLINICA_EXTERNA.md`.
- Tanda 84A: separación de drenaje de colección, nefrostomía, drenaje pleural y colecistostomía.
- Tanda 84B: ecografía escrotal, peneana, prostática y cervical delimitadas; correcciones de abdomen, riñón/vejiga, rodilla y suprarrenales.
- Tanda 85: radiografías de cadera, calcáneo, codo, antebrazo, sacro/cóccix, dedos y tórax portátil delimitadas.
- Tanda 86: Doppler TCD microémbolos/shunt separado; criterios carotídeos IAC 2023; CBD contextual; elastografía tiroidea separada de TI-RADS; implantes mamarios diferenciados del postratamiento.
- Tanda 87: radiografía de extremidades/orbitas, sialografía, dacriocistografía y biopsia percutánea corregidas; paraguas históricos sustituidos revisados.

## Pendientes por UUID

### CR — 0 pendientes
- Ninguna

### CT — 0 pendientes
- Ninguna

### DX — 0 pendientes
- Ninguna

### MG — 0 pendientes
- Ninguna

### MR — 0 pendientes
- Ninguna

### NM — 0 pendientes
- Ninguna

### PT — 0 pendientes
- Ninguna

### US — 24 pendientes
- `ac761238-6a22-4943-9069-2ec61bcf9110` — Ecografía Abdominal (Completa, Superior, Inferior, Próstata, VB, Hígado-Páncreas-Bazo, Renal, Vejiga, Aorta) (inactiva/histórica)
- `8bca37ec-18d5-4d9c-bbb4-0a02240886d3` — Ecocardiograma (Bidimensional, Doppler, Color) ± Impresión Color/CD (inactiva/histórica)
- `84095270-71de-4483-82dc-c165e1c63f9c` — Ecografía Glándulas Salivales (Parótida, Submandibular, Sublingual ± Sialografía US)
- `4f65a005-efd0-4006-bdd2-7600ce6f91cd` — Ecografía MSK Hombro (Manguito Rotador, Bíceps, Articulación Acromioclavicular, Bursa, Dinámica)
- `5f8fd408-2cda-44d2-a4dd-80222dd39c5f` — Ecografía Mamaria (Bilateral/Unilateral) (inactiva/histórica)
- `5d7ac432-ba7f-43fa-95c7-10f03d0237d7` — Ecografía Mamaria Unilateral (Problema Focal, Seguimiento)
- `5a73e602-5130-496b-957f-ea1d3e7a1b90` — Ecografía Obstétrica (1er/2do/3er Trimestre) (inactiva/histórica)
- `32b6981f-0c3e-44e7-8c9a-968dee3e99cf` — Ecografía Obstétrica (1er/2do/3er Trimestre) / Perfil Biofísico / 3D-4D / Marcadores Genéticos / Cervicometría / Piloteo (inactiva/histórica)
- `2900f70a-489d-42ee-b933-aa7fa0b2f45c` — Ecografía Pancreática (Cabeza, Cuerpo, Cola, Conducto de Wirsung)
- `16f968de-bd6c-406f-bbdf-763b91136571` — Ecografía Paratiroides (Adenoma / Hiperplasia)
- `1689107a-26fd-4b6d-abc1-a6831392527a` — Ecografía Partes Blandas Genérica (Masa, Absceso, Hematoma, Cuerpo Extraño, Lipoma, Hernia, Ganglión)
- `27450fa5-f446-486f-bda2-d98c8141d96b` — Ecografía de Partes Blandas (Región [Especificar])
- `00b5c1aa-480a-4c1e-96df-ea4e676014d8` — Ecografía MSK/Pediátrica (Hombro, Codo, Muñeca, Cadera, Rodilla, Tobillo, Pie, Cuello, Cadera Graf, Fontanela, Prenatal) (inactiva/histórica)
- `4dca4de3-5dad-43d6-b06a-2a6358ee117c` — Ecografía Pélvica (Vía Abdominal y/o Transvaginal) (inactiva/histórica)
- `e723ff39-e244-4b19-923b-99636dc22ed3` — Ecografía Pélvica Vía Abdominal (Útero, Ovario, Vejiga, Douglas)
- `be92e619-ea8d-4157-bcc0-b6b4afa6f1a0` — Ecografía Pélvica/Obstétrica (Abdominal, Transvaginal, Transrectal, Cervicometría, 3D-4D, Perfil Biofísico, Marcadores, Piloteo) (inactiva/histórica)
- `195d715b-1c96-4b6c-b00a-c877dd8ee2eb` — Ecografía Renal y Vejiga
- `e65e1b44-24c0-45ef-934e-206277ccb083` — Ecografía Urológica/Vascular (Renal, Vejiga, Próstata, Transrectal, Testicular, Pene Doppler, Vascular Miembros/Abdominal) (inactiva/histórica)
- `5f0ff94a-dd84-45f9-b714-7ddd6343d569` — Ecografía Tiroides y Cuello
- `7c74dd64-cda8-4f3c-aac6-14fe6fc5f3ee` — Ecografía Tiroides y Cuello (Ganglios Cervicales Niveles II-VI)
- `c829b4d0-fc8f-4fbe-9760-0c1379baef6f` — Eco-Doppler Arterial Miembros (Inferiores/Superiores) (inactiva/histórica)
- `1d2290a5-f179-4ecc-87fa-348de5e35497` — Eco-Doppler Vascular (Carótidas / Miembros / Abdominal) (inactiva/histórica)
- `f1a0c001-0001-4000-8000-000000000002` — Ecografía Transvaginal de Embarazo Temprano
- `f1a0c001-0001-4000-8000-000000000003` — Eco-Doppler de Arterias Renales

## Pendientes de validación técnica

- Ejecutar pytest, build y pruebas de integración del selector.
- Verificar migración Alembic en entorno de prueba.
- No se ha ejecutado merge ni despliegue.
