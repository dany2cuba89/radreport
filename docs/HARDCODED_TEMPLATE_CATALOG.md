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

Estado de la rama `feat/hardcoded-radiology-catalog`: **502 definiciones**, de las cuales **392 están activas** y **110 inactivas**. El catálogo conserva UUID históricos; los registros inactivos no aparecen en el selector de nuevos estudios, pero siguen disponibles para resolver informes anteriores. Las plantillas oficiales son contenido versionado en código, no filas SQL.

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
- Las plantillas archivadas o retiradas siguen resolviéndose por UUID al abrir informes
  antiguos.
- Los contenidos heredados del export no se consideran validados por el mero hecho de
  estar incluidos en el catálogo.

## Estado de auditoría clínica

La auditoría documentada por definición está en `docs/AUDITORIA_CLINICA_EXTERNA.md`.
En la última actualización de la PR, 325 UUID únicos aparecen en la documentación de
revisión individual y quedan 177 de 502 por cotejar. El contador representa UUID con
mención individual en la auditoría, no número de ediciones ni una certificación global.
La integración en código no equivale a validación clínica.

Para añadir o corregir una plantilla oficial, editar el JSON de la modalidad
correspondiente, conservar el UUID de los registros existentes y mantener cuatro
secciones (`technique`, `findings`, `impression`, `recommendations`). No reutilizar
UUID históricos de otras plantillas.
