# Inventario de auditoría clínica del catálogo RadReport

Rama: `feat/hardcoded-radiology-catalog`  
PR: https://github.com/dany2cuba89/radreport/pull/2  
Última actualización: Tanda 88.

## Estado global verificado desde los ocho JSON

- Definiciones hardcoded: **528**.
- Activas: **380**.
- Inactivas/históricas: **148**.
- UUID únicos: **528**; duplicados: **0**.
- UUID del catálogo con revisión individual documentada: **528**.
- Pendientes de revisión individual por UUID: **0**.

El recuento de auditoría se calcula por intersección entre UUID del catálogo y UUID citados en `AUDITORIA_CLINICA_EXTERNA.md`; se excluyen referencias históricas ajenas al catálogo actual. «Revisado» significa cotejo individual documentado; no equivale a certificación clínica ni validación prospectiva.

## Corregido / revisado

- Arquitectura: catálogo oficial JSON versionado; SQL reservado a plantillas personalizadas.
- UUID históricos conservados; cuatro secciones estables por plantilla.
- Tandas 1–88 documentadas con fuentes, UUID y decisiones en `docs/AUDITORIA_CLINICA_EXTERNA.md`.
- Tanda 84A: drenaje de absceso/colección separado de nefrostomía, drenaje pleural y colecistostomía.
- Tanda 84B: ecografía escrotal, peneana, prostática y cervical delimitadas; correcciones de abdomen, riñón/vejiga, rodilla y suprarrenales.
- Tanda 85: radiografías musculoesqueléticas y tórax portátil delimitados.
- Tanda 86: TCD, criterios carotídeos, CBD, elastografía tiroidea e implantes mamarios revisados.
- Tanda 87: radiografía de extremidades, órbitas, sialografía, dacriocistografía y biopsia percutánea; paraguas históricos revisados.
- Tanda 88: 24 UUID US pendientes cotejados; siete plantillas activas afinadas (glándulas salivales, hombro MSK, mama unilateral, riñón/vejiga, ganglios cervicales y dos protocolos de partes blandas); 11 UUID históricos/inactivos revisados sin reactivación; seis plantillas activas revisadas sin cambios.

## Pendientes clínicos por UUID

**Ninguno en el inventario individual actual.** Esto no impide que una auditoría posterior encuentre errores nuevos ni sustituye revisión por especialistas responsables.

## Pendientes técnicos y de integración

- Ejecutar `pytest` del backend y pruebas de catálogo. Se añadió `backend/tests/unit/test_template_catalog_data.py` para verificar los ocho JSON, UUID únicos, secciones/orden/required/placeholders, conteos 380/148 y guardrails clínicos de Tanda 88; todavía no se ha ejecutado.
- Ejecutar build del frontend/backend según el proyecto.
- Ejecutar pruebas de integración del selector y resolución de UUID históricos.
- Verificar migración Alembic en entorno de prueba.
- Revisar CI y resultados de workflows de GitHub Actions.
- No se ha ejecutado merge ni despliegue.

## Reglas para mantener el inventario

1. Cada UUID debe cotejarse en los ocho JSON antes de crear una plantilla.
2. Los UUID históricos no se reciclan ni se borran; los paraguas sustituidos permanecen inactivos.
3. La revisión se registra por UUID y con fuentes externas pertinentes; no se cuentan menciones genéricas como revisión individual.
4. Recalcular totales y UUID revisados desde los archivos, no a partir de cifras copiadas de una tanda anterior.
5. No declarar tests, build, migración o deploy como ejecutados si no se han corrido y verificado.
