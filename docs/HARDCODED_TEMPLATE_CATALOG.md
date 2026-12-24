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

El catálogo contiene 414 identificadores estables (410 del export original + 3 protocolos CBCT y 1 protocolo RM suprarrenal nuevos). 372 están activos para selección;
41 registros duplicados o paraguas están conservados en los archivos como inactivos.
La aplicación carga estos archivos al iniciar y no consulta SQL para obtener el catálogo
oficial. El Dockerfile copia `app/` completo, por lo que los JSON viajan dentro de la imagen.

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
UUID y sus informes; la migración elimina únicamente las filas correspondientes a los 414 UUID oficiales
de SQL y deja las plantillas personalizadas.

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
- Los contenidos marcados como heredados del export no se consideran validados por el
  mero hecho de estar incluidos en el catálogo.

## Estado de cobertura del contenido

De las 410 definiciones originales del export, 263 reutilizan contenido del conjunto
`template_content_v2`; las otras 147 conservan los textos heredados del documento de
exportación como guía/placeholder, nunca como contenido precargado del informe. Esto
El catálogo final contiene 414 definiciones (410 originales y 4 protocolos añadidos durante la auditoría), pero la integración no significa
que las 414 hayan superado una revisión clínica individual contra tres fuentes.
Esa auditoría debe completarse por modalidad y estudio, con las variantes agrupadas
separadas cuando representan protocolos distintos.

Para añadir o corregir una plantilla oficial, editar el JSON de la modalidad
correspondiente, conservar el UUID y mantener cuatro secciones (`technique`,
`findings`, `impression`, `recommendations`). El servicio comprueba al iniciar
que existen exactamente 414 IDs únicos y cuatro secciones por registro.

## Auditoría clínica externa

La auditoría documentada por definición está en `docs/AUDITORIA_CLINICA_EXTERNA.md`.
A fecha de esta revisión se han trabajado 47 registros: 10 MG, 2 PT-FDG, 5 CT abdominales, 7 CT torácicos, 3 CT cardíacos, 10 CT craneales/orbitarios, 3 CT de columna, 6 CT de colonografía/enterografía/uro-TAC/pelvis y 1 CT de cuello.
Los 363 registros restantes aún requieren cotejo individual; los protocolos paraguas inactivos
también requieren revisión para decidir si se eliminan, conservan como históricos o se sustituyen
por protocolos separados. La integración en código no equivale a validación clínica.
