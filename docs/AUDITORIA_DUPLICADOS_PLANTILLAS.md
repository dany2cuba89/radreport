# Auditoría de duplicados y solapamiento de plantillas

Fecha: 2026-12-25  
Rama: `feat/hardcoded-radiology-catalog`  
PR de continuación: #3 (borrador; no fusionar todavía).

## Alcance y método

Se inspeccionaron los ocho JSON oficiales (CR, CT, DX, MG, MR, NM, PT y US), incluyendo todos los registros activos. Se compararon UUID, nombres normalizados, modalidad, región anatómica, títulos cercanos y huellas normalizadas de los cuatro textos heredados de `defaults`. Se contrastaron además las secciones de las parejas sospechosas para distinguir estudios realmente equivalentes de protocolos diferentes.

## Resultado de identidad

- Registros activos: **425**.
- UUID únicos: **425/425**.
- Nombres exactamente duplicados tras normalizar mayúsculas, tildes y puntuación: **0**.
- Duplicados exactos de UUID: **0**.
- Se añadió una prueba de regresión que impide introducir nombres activos exactamente duplicados tras normalización.

Esto no demuestra que no existan duplicados semánticos: dos procedimientos pueden tener nombres distintos y representar el mismo estudio. La búsqueda por similitud es una lista de revisión, no una regla automática de eliminación.

## Solapamientos que requieren decisión semántica

1. **RM de muñeca** frente a **RM de mano**. Son estudios anatómicamente distintos y sus `sections[].placeholder` ya separan carpo/muñeca de metacarpianos/falanges. No son duplicados que deban fusionarse. Sin embargo, comparten textos heredados en `defaults` que describen muñeca/mano conjuntamente y mezclan estructuras de ambas regiones. Es una inconsistencia de contenido heredado que debe corregirse o retirarse si el runtime no consume ese campo.
2. **RM de tobillo** frente a **RM de pie**. No son duplicados: tobillo/retropié y mediopié/antepié tienen coberturas distintas, explícitas en sus secciones. Sus `defaults` comparten texto genérico de tobillo/pie y hallazgos no específicos; requieren limpieza del contenido heredado.
3. **RM convencional de hombro** frente a **artro-RM directa de hombro**. Mismo territorio, pero diferente procedimiento (contraste intraarticular y distensión articular frente a RM convencional). Deben permanecer separadas.
4. **RM de mano/muñeca** y **RM de pie/tobillo** son los dos pares de mayor similitud nominal detectados por la comparación automática; la similitud se explica por títulos compartidos, no por identidad de estudio.
5. Se encontraron seis plantillas MR con una huella idéntica de `defaults` genéricos de RM cerebral (flujo de LCR, demencia, epilepsia, esclerosis múltiple, tumor y rutina). Sus secciones específicas sí son diferentes. Esto es un defecto claro de defaults heredados, no seis estudios duplicados.
6. También se encontró un par de protocolos medulares/neuroeje con defaults heredados coincidentes. Debe cotejarse y corregirse por separado, sin fusionar estudios que cubren preguntas o regiones distintas.
7. Biopsia mamaria guiada por RM y RM mamaria unilateral comparten defaults genéricos de RM mamaria, pero sus procedimientos y secciones son distintos. No fusionar.

## Regla de tratamiento

- Eliminar una plantilla solo cuando se demuestre que es el mismo procedimiento, misma pregunta clínica, misma modalidad y misma cobertura, y que la otra definición no aporta una variante legítima.
- Mantener separados procedimientos intervencionistas, estudios diagnósticos y protocolos por indicación cuando cambien la técnica, cobertura, pregunta clínica o criterios de interpretación.
- Corregir los defaults heredados para que no contradigan ni amplíen indebidamente las secciones específicas. No considerar una huella de texto compartida como evidencia suficiente para borrar una plantilla.
- Mantener los ocho JSON como fuente de las plantillas oficiales. No modificar SQL, base de datos ni migraciones.

## Estado

Esta primera pasada detecta **cero duplicados exactos por identidad** y varios grupos de contenido heredado compartido que necesitan limpieza. La auditoría semántica completa de los 425 títulos y sus secciones continúa; esta nota no certifica ausencia absoluta de duplicados clínicos ni aprobación clínica.



## Triage adicional de duplicados — Tanda 186

- **Mielografía torácica vs lumbar:** no duplicadas; comparten técnica intratecal, pero la región diana, distribución y cobertura son diferentes.
- **Cavernosometría vs cavernosografía:** no duplicadas como pruebas individuales: la primera mide presión/flujo (función) y la segunda representa la anatomía del drenaje. Existe además una plantilla DICC combinada. La combinada es un procedimiento compuesto, no reemplaza los componentes cuando se realizan de forma aislada; verificar el selector de la app antes de cualquier consolidación.
- **Linfangiografía transpedal vs intranodal:** no duplicadas; son accesos diferentes. La intranodal suele preferirse para mapeo central; la transpedal mantiene usos periféricos seleccionados.

Las seis permanecen activas. La decisión se basa en procedimiento, acceso, función y territorio, no en similitud de términos.



## Triage adicional de duplicados — Tanda 187

- **Arteriografía aortoilíaca vs angiografía de miembro inferior/runoff:** no duplicadas si la primera se limita a inflow aortoilíaco y la segunda documenta el árbol femoropoplíteo/infrapoplíteo y runoff. Debe quedar explícita la cobertura real.
- **Portografía transesplénica vs otras portografías/accesos portales:** no duplicada por cambiar el acceso y el escenario técnico; el acceso transesplénico es una vía alternativa especializada, no sinónimo de portografía transhepática.
- **PTBD, stent biliar, extracción de cálculos y colangiografía/recambio:** procedimientos relacionados en una vía terapéutica, pero no duplicados: drenaje/descompresión, prótesis, extracción y evaluación/intercambio de un catéter existente son actos distintos. Mantenerlos separados en el selector.



## Hallazgo ampliado de defaults heredados — Tanda 188

El análisis de los ocho JSON encontró seis grupos de defaults MR idénticos que estaban asignados a estudios diferentes: seis protocolos cerebrales (cine LCR, demencia, epilepsia, esclerosis múltiple, tumor y rutina); mielopatía vs neuroeje completo; RM convencional de hombro vs artro-RM; biopsia mamaria guiada por RM vs RM mamaria unilateral; muñeca vs mano; tobillo vs pie. En total, 16 definiciones activas compartían defaults genéricos o territoriales incorrectos aunque sus secciones específicas eran distintas.

Se sincronizaron los cuatro defaults de esos 16 registros con sus propios placeholders. Se mantienen las 16 plantillas separadas. No se interpreta la similitud de defaults como identidad de procedimiento.

Además, el escaneo global detectó 82 plantillas con defaults no sincronizados con sus secciones: MG 10, MR 54, NM 15, PT 1 y US 2. Tras esta corrección MR, quedan 66 desajustes por revisar. Estos no se deben corregir masivamente sin cotejar primero la semántica de cada plantilla.



## Triage de duplicados — Tanda 189

Los cinco protocolos CT abdominales revisados no son duplicados: (1) CT sin contraste para litiasis; (2) CT abdominal de fase única para indicaciones no traumáticas seleccionadas; (3) CT hepática multifásica; (4) CT pancreática multifásica; (5) CT renal multifásica. Cambian la pregunta clínica, las fases de adquisición, los órganos/estructuras prioritarios y los criterios de interpretación. Mantenerlos separados; no convertir la fase única en un protocolo multifásico genérico.



## Triage de duplicados — Tanda 190

- **CCTA vs CAC:** no duplicadas. CCTA evalúa lumen/placa y estenosis con contraste; CAC cuantifica calcio coronario sin contraste y no permite inferir estenosis.
- **CCTA/CAC vs TAVI:** no duplicadas. TAVI es un protocolo estructural y vascular de planificación del implante, con medición anular y evaluación de accesos; no sustituye el estudio coronario dedicado.
- **Colono-TC:** procedimiento con preparación e insuflación colónica y clasificación C-RADS; no es una TC abdominopélvica convencional.
- **TC-mielografía vs mielografía fluoroscópica:** estudios complementarios del mismo procedimiento cuando ambos se realizan, no duplicados. La TC-mielografía es la adquisición seccional posterior al contraste intratecal; el selector debe distinguirla de la TC simple y no sugerir que se realizó si no hubo contraste.



## Triage de duplicados — Tanda 191

- **CT columna traumática vs CT columna degenerativa:** no duplicadas. La primera busca lesión ósea aguda y estabilidad traumática; la segunda caracteriza cambios degenerativos óseos y estenosis. Mantener protocolos distintos y evitar inferir lesión ligamentosa/medular desde CT.
- **TC cráneo espectral vs TC cráneo sin contraste:** no duplicadas. La espectral requiere adquisición multienergía y mapas específicos; la simple es adquisición anatómica basal sin contraste. VNC no debe tratarse como equivalente universal a una verdadera serie basal.
- **CT perfusión vs TC cráneo simple:** no duplicadas. CTP es adquisición dinámica de perfusión con posprocesamiento y la simple evalúa parénquima/hemorragia; pueden formar parte de un protocolo multimodal, pero deben seleccionarse e informarse por separado.



## Triage de duplicados — Tanda 192

- **TC cráneo simple + postcontraste vs TC cráneo postcontraste aislada:** no son duplicados exactos: una contempla dos adquisiciones justificadas; la otra solo fase contrastada. Ambas son protocolos seleccionados y no de uso rutinario; evitar doble fase sin indicación.
- **TC maxilofacial sin contraste vs con contraste:** no duplicadas. Trauma/fractura ósea requiere protocolo sin contraste; infección/masa necesita realce de partes blandas y extensión profunda.
- **TC maxilofacial contrastada vs TC cuello contrastada:** pueden solaparse anatómicamente, pero la primera se centra en espacios faciales/dentales y la segunda en compartimentos cervicales, niveles ganglionares, vía aérea y espacios profundos del cuello. Ampliar cobertura según pregunta, sin fusionar plantillas.



## Triage de duplicados — Tanda 193

- **TC articular preoperatoria vs TC de prótesis/complicación:** no duplicadas; planificación ósea preoperatoria requiere medidas específicas por articulación, mientras evaluación de implante requiere interfaz hueso-prótesis, aflojamiento, fractura periprotésica y artefactos.
- **Enterografía por TC vs TC abdomen-pelvis rutinaria:** no duplicadas; CTE requiere distensión con contraste oral neutro y protocolo de pared intestinal; la TC rutinaria se adapta a urgencia/complicaciones y no reemplaza la sensibilidad de CTE para inflamación sutil.
- **TC peñascos vs TC cráneo:** no duplicadas; FOV pequeño, alta resolución y planos orientados a anatomía del oído; TC cráneo no sustituye el estudio otológico dedicado.
- **TC mediastino vs TC tórax convencional:** pueden compartir adquisición, pero la plantilla mediastinal enfoca compartimentos, composición y relaciones de masa; no se justifica duplicar protocolo si una TC tórax adecuada ya responde la pregunta.
- **TC pelvis con contraste vs TC abdomen-pelvis con contraste:** no duplicadas si la cobertura y la pregunta clínica son diferentes; nunca extrapolar hallazgos a abdomen no incluido. Fase única no implica CTA, CTV ni excretora.

## Triage de duplicados — Tanda 194

- **TC pelvis sin contraste vs TC pelvis contrastada / abdomen-pelvis:** no son duplicados cuando la indicación, la cobertura y la capacidad de caracterización difieren. La simple es limitada para masa, infección, perfusión y lumen vascular; no debe declarar normales órganos no caracterizables.
- **TC ósea de base de cráneo/silla vs RM selar:** no duplicadas ni intercambiables. CT aporta detalle cortical/remodelación/destrucción ósea; RM caracteriza hipófisis, microadenoma y extensión de partes blandas.
- **TC senos paranasales sin contraste vs TC maxilofacial contrastada:** se solapan anatómicamente, pero la primera es un mapa óseo/anatómico para enfermedad crónica y cirugía; la segunda responde a masa/infección/complicación de partes blandas. No usar TC simple como evaluación de extensión orbitaria/intracraneal.
- **Uro-TC vs TC renal multifásica vs TC simple de litiasis:** no duplicadas. Uro-TC evalúa parénquima y urotelio con fase excretora/opacificación documentada; CT renal caracteriza masa; CT simple detecta litiasis y signos de obstrucción. La elección depende de indicación y riesgo.
- **TC pared torácica/malla vs TC tórax de trauma vs TC tórax para masa:** no fusionar como un único protocolo universal. La pared puede requerir foco regional y evaluación de material; trauma mayor y sospecha vascular exigen protocolo torácico/angiográfico específico; masa/infección puede requerir contraste.

## Triage de duplicados — Tanda 195

- **TC de tórax en trauma vs TC tórax convencional sin contraste:** no duplicadas. El trauma mayor con sospecha vascular requiere contraste IV/CTA según escenario; la convencional no caracteriza de forma fiable el lumen vascular ni sustituye el protocolo de trauma.
- **LDCT de cribado vs TC de nódulo incidental:** no duplicadas. Lung-RADS v2026 es para programa de cribado; Fleischner 2017 se aplica a nódulos incidentales en pacientes elegibles. No intercambiar categorías ni recomendaciones.
- **HRCT EPID/vía aérea vs TC tórax convencional:** pueden compartir anatomía y parte de la adquisición inspiratoria, pero HRCT añade reconstrucción y series dirigidas (espiración/prono) según la pregunta intersticial/pequeña vía aérea; la TC convencional no debe declarar que se adquirieron.
- **TC de nódulo incidental vs HRCT:** no duplicadas. La primera caracteriza/monitoriza nódulos en contexto incidental; HRCT caracteriza patrón parenquimatoso difuso y enfermedad de pequeña vía aérea. No fusionar criterios Fleischner y UIP.

## Triage de duplicados — Tanda 196

- **TC tórax con contraste IV vs angio-TC pulmonar/CTA aórtica:** no duplicadas. La fase venosa aporta evaluación pleural, mediastínica y de pared; la CTA se temporiza para un lecho vascular concreto. Una fase no dedicada no excluye TEP ni enfermedad aórtica.
- **TC torácica oncológica vs TC tórax contrastada general:** comparten contraste y cobertura, pero la primera incorpora contexto de estadificación/seguimiento, comparación longitudinal y RECIST formal cuando aplica. No imponer RECIST ni respuesta tumoral en todo estudio contrastado.
- **CTA aortoilíaca/femoropoplítea vs CTA runoff de miembros inferiores:** pueden solaparse, pero no son equivalentes si la primera termina en poplíteas y la segunda incluye tibiales/pedales; nunca declarar vasos distales normales si no están cubiertos/opacificados.
- **CTA de aorta abdominal nativa vs CTA post-EVAR:** no duplicadas. La primera caracteriza anatomía nativa/aneurisma/disección; la segunda debe evaluar endoprótesis, endoleak, sac size y complicaciones con protocolo de vigilancia específico.
- **CTA aorta abdominal vs CTA aorta torácica:** segmentos y preguntas distintas; en síndrome aórtico o planificación de novo puede requerirse evaluación de toda la aorta. No atribuir Stanford A/B desde un estudio abdominal aislado ni declarar extensión distal normal desde una CTA torácica que no incluya abdomen/pelvis.

## Triage de duplicados — Tanda 197

- **CTA supraaórtica vs CTA cerebral:** no duplicadas. Una evalúa arco y vasos cervicales, la otra circulación intracraneal; pueden ser complementarias en ictus, pero no asumir que una cubre el territorio de la otra.
- **CTA cerebral vs CTV/MRV:** no duplicadas; fase arterial para arterias y fase venosa/protocolo específico para senos venosos.
- **TC tórax contrastada vs CTPA:** no duplicadas. La fase venosa no excluye TEP; CTPA temporiza el bolo al árbol pulmonar.
- **CTA pelvis/ilíacas vs CTA aortoilíaca-femoropoplítea/runoff:** el solapamiento proximal no autoriza conclusiones sobre muslos, vasos tibiales o pedal si no están cubiertos.
- **CTA mesentérica vs CTA renal:** territorios y pregunta clínica diferentes; no agregar arterias renales como evaluación rutinaria en CTA mesentérica ni inferir normalidad de vasos fuera de cobertura.

## Triage de duplicados — Tanda 198

- **CBCT dentoalveolar implantológico vs endodóntico:** comparten plataforma CBCT, pero pregunta, FOV y resolución pueden diferir; la primera mide reborde y relaciones neurovasculares para sitio implantario, la segunda se centra en pieza/raíces y enfermedad periapical/fractura. Mantenerlos como subindicaciones diferenciables; no imponer medidas implantológicas a endodoncia.
- **CBCT dento-sinusal vs CT de senos paranasales:** no duplicadas. CBCT dento-sinusal evalúa hueso y relación odontógena en FOV focal; CT maxilofacial/senos evalúa anatomía sinonasal global y planificación ORL, con mejor caracterización que CBCT de extensión extrasinusal/tejidos blandos.
- **CBCT ATM vs MRI ATM:** no duplicadas. CBCT caracteriza hueso; MRI evalúa disco, derrame, sinovitis y tejidos blandos.
- **CTA renal vs CTA mesentérica:** no duplicadas. La renal se temporiza para arterias renales y pregunta renovascular; la mesentérica combina fase arterial/portal para vasos y realce intestinal.
- **CTV intracraneal vs CTA cerebral:** no duplicadas. CTV se temporiza para senos/venas; CTA para arterias. Una fase arterial no sustituye venografía y viceversa.

## Triage de duplicados — Tanda 199

- **TC de prótesis articular vs TC de articulación nativa:** no duplicadas. La prótesis requiere análisis de interfaz, componentes, desgaste, osteólisis, migración y artefacto metálico; la articulación nativa requiere caracterización de hueso/articulación sin componentes implantados.
- **TC de órbitas sin contraste vs con contraste:** no duplicadas. Trauma/cuerpo extraño/fractura se optimiza sin contraste; infección/absceso/masa requiere realce postcontraste o MRI según escenario.
- **TC de hombro vs TC de codo:** no duplicadas por anatomía, referencias óseas, patrones de fractura y cobertura diferentes. No convertirlas en una plantilla genérica de extremidad.
- **TC de hombro/codo vs MRI/US:** no duplicadas; modalidades complementarias con diferente rendimiento para hueso frente a tendones/ligamentos.

## Triage de duplicados — Tanda 200

- **TC de muñeca vs TC de mano:** no duplicadas. Muñeca aborda radio/ulna distal, carpo, alineación radiocarpiana/DRUJ y TFCC (este último no se evalúa directamente por TC simple); mano aborda metacarpianos, falanges y articulaciones digitales/CMC. La cobertura puede solaparse, pero las preguntas anatómicas y patrones son distintos.
- **TC de cadera vs TC de pelvis:** no duplicadas. La primera es focal y lateralizada; la segunda debe cubrir anillo pélvico/sacro y ambas caderas según indicación.
- **TC de rodilla vs TC de tobillo:** no duplicadas; anatomía, cobertura, patrones de fractura y referencias articulares diferentes.
- **TC de extremidad vs MRI/US:** modalidades complementarias, no duplicadas; CT caracteriza cortical/hueso y geometría articular; MRI/US evalúan médula ósea y tejidos blandos según la estructura.


## Triage de duplicados — Tanda 201

- **TC de pie vs TC de tobillo:** no duplicadas. Pie incluye mediopié, articulaciones tarsometatarsianas, metatarsianos y falanges; tobillo se centra en mortaja, maléolos y articulación tibiotalar. El solapamiento del retropié no hace intercambiables las coberturas.
- **CTA aorta abdominal nativa vs CTA post-EVAR:** no duplicadas. Post-EVAR requiere análisis de endoprótesis, zonas de sellado, endofugas, saco y ramas; el protocolo de aneurisma nativo no sustituye vigilancia del dispositivo.
- **CTA aorta torácica traumática vs CTA de síndrome aórtico agudo/aneurisma nativo:** no duplicadas. El trauma busca lesión intimal, pseudoaneurisma/transección y hematoma periaórtico en contexto de mecanismo traumático; cobertura y clasificación específica.
- **TC abdomen/pelvis trauma vs TC abdomen/pelvis rutinaria o litiasis:** no duplicadas. Trauma exige valoración de lesión visceral/vascular/mesentérica y fases dirigidas según sospecha; la fase simple de litiasis no excluye lesión traumática.
- **CTA trauma aórtico torácico vs TC abdomen/pelvis trauma:** estudios complementarios si mecanismo/sospecha y cobertura lo requieren; ninguno permite inferir normalidad del territorio no adquirido.


## Triage de duplicados — Tanda 202

- **Galactografía vs mamografía diagnóstica/US/MRI:** no son duplicados; la ductografía es procedimiento intraductal selectivo y no evaluación mamaria inicial. Mantenerla solo si se usa en el centro y no recomendarla de rutina.
- **DBT vs mamografía bilateral de cribado:** hay solapamiento funcional, pero DBT es una técnica de adquisición que puede utilizarse en cribado o diagnóstico; la plantilla de cribado define población asintomática y flujo BI-RADS 0, mientras DBT documenta modalidad/proyecciones. Mantener ambas solo si la app distingue la orden/flujo; si DBT se usa exclusivamente como técnica añadida a mamografía, valorar posteriormente si fusionar DBT con mamografía de cribado/diagnóstica sin perder selección de técnica.
- **CNB estereotáxica vs VAB estereotáxica:** no duplicadas; difieren en dispositivo y volumen/tipo de muestreo. Se explicitó CNB no VAB.
- **Mamografía postratamiento vs mamografía de cribado:** no duplicadas por indicación y contexto oncológico; puede compartir técnica, pero requiere comparación con basal y cambios terapéuticos.
- **Defaults heredados:** retirados de las cinco plantillas T202 porque contenían afirmaciones normales prellenadas o recomendaciones no universales; placeholders quedan como guía editable.


## Triage de duplicados — Tanda 203

- **Mamografía diagnóstica vs mamografía de cribado:** no duplicadas; indicación, población y flujo BI-RADS distintos. Diagnóstica admite vistas dirigidas/DBT y evaluación de síntomas.
- **CEM vs DBT/mamografía 2D:** no duplicadas; CEM utiliza contraste yodado IV, imágenes de baja energía y recombinadas que evalúan realce. DBT reconstruye cortes tomográficos sin contraste.
- **Proyecciones adicionales vs mamografía diagnóstica:** superposición de flujo, no un estudio autónomo de rutina. Se mantiene la plantilla auxiliar para documentación de procedimiento, pero no debe exponerse como orden independiente si el sistema puede asociarla al estudio diagnóstico padre.
- **Eklund vs mamografía con implantes/cribado:** Eklund es técnica de desplazamiento añadida al examen, no un estudio independiente ni prueba de integridad del implante. Recomendar revisar catálogo/UX para convertirla en variante/proyección de la mamografía con implantes, evitando duplicidad de órdenes.
- **CNB vs VAB:** no duplicadas; dispositivos y volumen de muestreo diferentes, con indicaciones superpuestas pero no intercambiables.
- **Defaults heredados:** retirados de las cinco plantillas T203 para evitar normalidad, éxito de procedimiento o integridad protésica preseleccionados.


## Triage de duplicados — Tanda 204 (RM)

- **MRCP vs RM hepática multifásica/RM pancreática:** no duplicadas; MRCP es protocolo ductal T2 fuertemente ponderado y no sustituye caracterización parenquimatosa o de quistes/masas pancreáticas.
- **RM ATM vs RM mandíbula:** no duplicadas; ATM caracteriza disco y tejidos intraarticulares; RM mandibular caracteriza médula/lesión y extensión a espacios adyacentes. CBCT/CT complementa el componente óseo.
- **RM cadera nativa vs artro-RM:** no duplicadas; la primera no incluye inyección intraarticular. La elección depende de la sospecha y de la pregunta labral/cartilaginosa; no presentar como equivalentes universales.
- **RM cerebral de ictus vs RM cerebral rutinaria:** no duplicadas; protocolo abreviado urgente prioriza DWI/ADC, FLAIR y SWI/GRE y no debe retrasar reperfusión. MRA/PWI se agregan solo si la decisión clínica lo requiere.
- **Defaults retirados:** ATM, cadera e ictus tenían textos que presuponían normalidad o conducta. Se dejan campos vacíos y placeholders específicos; MRCP y mandíbula también quedan sin defaults.


## Triage de duplicados — Tanda 205 (RM cerebral especializada)

- **Cine de flujo LCR vs cisternografía:** procedimientos distintos. PC-MRI evalúa movimiento pulsátil en un plano/sitio; cisternografía localiza fuga y no se debe incluir como secuencia del cine LCR.
- **Demencia vs RM cerebral rutinaria:** comparten núcleo estructural (T1/T2/FLAIR/DWI/SWI), pero la plantilla de demencia aporta escalas y patrón de atrofia. La volumetría automatizada es opcional y depende de herramientas/normas; no justifica protocolo anatómico completamente separado si el sistema permite variante de indicación.
- **Epilepsia vs RM cerebral rutinaria:** protocolo HARNESS añade alta resolución y orientación T2 hipocampal; es una variante especializada legítima, no duplicado. El núcleo 3D permite reformateo multiplanar.
- **Esclerosis múltiple vs RM cerebral rutinaria:** variante legítima por distribución lesional, médula y posible nervio óptico; criterios diagnósticos actualizados a McDonald 2024. No confundir con plantilla de seguimiento rutinario si ya existe una dedicada.
- **Tumor vs RM cerebral con/sin contraste:** posible solapamiento de protocolo anatómico; la plantilla tumoral debe ser una variante para caracterización/seguimiento y avanzadas opcionales, no exigir perfusión y MRS en todos los casos. Revisar las otras plantillas de tumor y RM con contraste en tanda futura antes de decidir consolidación.
- **Hallazgos no sustentados retirados:** flujos LCR cuantificados sin adquisición validada; pérdida de señal del claustro; escala esclerosis mesial I-IV; McDonald 2017; inferencia de subtipo molecular tumoral por perfusión/espectroscopia.


## Triage de duplicados — Tanda 206 (RM cerebral general, pares craneales, codo y columna postquirúrgica)

- **RM cerebral rutinaria vs RM sin y con contraste:** comparten secuencias anatómicas, pero no son duplicados: una es estructural rutinaria sin contraste; la otra responde a lesión/infección/inflamación/neoplasia cuando el contraste cambia la caracterización. Mantener separadas como indicaciones/variantes, evitando que la segunda exija gadolinio en todos los casos.
- **RM cerebral general vs RM de pares craneales/meninges:** no fusionar. La dedicada exige cobertura de segmentos de nervios craneales y base de cráneo, pequeño campo de visión y secuencias finas postcontraste; la cobertura cerebral estándar no garantiza evaluar trayectos completos.
- **RM cerebral con contraste vs protocolo de tumor T205:** solapamiento anatómico deliberado, pero no equivalencia funcional. La plantilla T205 permite perfusión/espectroscopia como complementos; esta plantilla general no los incluye por defecto. Revisar si la app puede representar variantes/protocolos opcionales sin duplicar la plantilla anatómica.
- **RM codo simple/contraste:** nombre agrupado no implica dos estudios. La RM estándar es sin contraste; gadolinio IV solo en indicaciones específicas. Artro-RM es procedimiento separado, no confundir con contraste IV. FABS es secuencia selectiva, no protocolo completo independiente.
- **RM columna postquirúrgica:** distinta de RM de columna rutinaria por necesidad de datos quirúrgicos, comparación, artefactos de hardware y potencial contraste para fibrosis/disco/infección. No convertir todo postoperatorio en protocolo con gadolinio ni usar calendario universal.
- **Defaults retirados:** no prellenar normalidad cerebral, integridad tendinosa/ligamentosa, neuropatía ausente, fibrosis/disco ni recomendación terapéutica.


## Triage de duplicados — Tanda 207 (mielopatía, neuroeje, columna segmentaria)

- **RM de mielopatía vs RM cervical/dorsal:** comparten secuencias sagitales/axiales, pero la plantilla de mielopatía responde a lesión medular (localización y señal intramedular, posible contraste); cervical/dorsal cubren anatomía segmentaria y enfermedad degenerativa. Mantener como indicación especializada; no exigir cobertura completa en todo caso.
- **Mielopatía vs neuroeje completo metastásico:** distintas preguntas. La primera estudia región medular sospechosa y etiología amplia; la segunda busca enfermedad metastásica multisegmentaria y extensión epidural, con cobertura de toda la columna. No fusionar.
- **Neuroeje completo vs suma de RM cervical+dorsal+lumbar:** no son equivalentes automáticamente. El protocolo whole-spine debe asegurar continuidad de cobertura, secuencias sagitales y axiales dirigidas; no debe generar tres informes redundantes ni inferir detalle axial en todos los niveles.
- **Cervical/dorsal/lumbar:** mantener tres plantillas por segmento anatómico. La técnica y hallazgos se solapan, pero la cobertura, niveles, anatomía neural y patrones de enfermedad son diferentes. Contraste no forma parte rutinaria de las tres.
- **Variantes simple/contraste:** nombre agrupado no debe provocar administración automática de gadolinio. Se conserva un único estudio segmentario con elección de protocolo según pregunta clínica; contraste IV y angiografía son decisiones distintas.
- **Defaults retirados:** alineación normal, canal amplio, médula normal, discos normales, ausencia de metástasis/infección, diagnósticos por nivel y recomendaciones automáticas de cirugía, rehabilitación, vertebroplastia o control.


## Triage de duplicados — Tanda 208 (cuello, salivales, hombro, hígado, biopsia mamaria)

- **RM cuello vs RM glándulas salivales:** conservar separadas. La primera responde a masas no tiroideas/no salivales y adenopatías; la segunda caracteriza parótidas/submandibulares/sublinguales, extensión perineural y enfermedad ductal. La ACR separa explícitamente masas parotídeas de otras masas cervicales.
- **RM glándulas salivales vs sialografía-RM:** no son duplicadas. La primera estudia masa/parenquima y extensión local; la segunda es una adquisición ductal complementaria para obstrucción/sialadenitis seleccionada. No crear un estudio aislado de sialografía si no existe indicación diferenciada en el catálogo.
- **RM hombro sin contraste IV vs artro-RM:** no son equivalentes ni deben agruparse como un solo procedimiento. Artro-RM requiere punción e inyección intraarticular; la plantilla convencional no debe describir distensión, contraste intraarticular ni resultados de artrografía. Se mantiene el estudio convencional separado.
- **RM hepática multifásica vs RM hepática convencional/MRCP:** LI-RADS requiere estudio dinámico adecuado y población de riesgo elegible; MRCP es una pregunta biliar adicional, no fase obligatoria. Se conserva protocolo dedicado.
- **Biopsia mamaria guiada por RM vs marcaje/localización prequirúrgica:** procedimientos distintos. Biopsia obtiene tejido y puede dejar clip; wire/semilla/localización es intervención posterior para cirugía. Se mantiene una sola plantilla de biopsia y no se le atribuye localización quirúrgica automática.
- **Defaults retirados:** ninguna normalidad, éxito técnico, clip, biopsia, histología o recomendación fija se da por realizada sin documentarla.


## Triage de agrupaciones y desagrupación — Tanda 209

- **RM mamaria de estadificación vs respuesta neoadyuvante:** separadas. La primera es estudio basal de extensión en cáncer histológicamente confirmado; la segunda es monitorización temporal y exige comparación con RM basal pretratamiento. No fusionar.
- **RM mamaria diagnóstica unilateral vs seguimiento focal:** separadas. Diagnóstico resuelve una pregunta actual; seguimiento MRI-only BI-RADS 3 evalúa estabilidad temporal después de work-up completo. La plantilla de seguimiento excluye BI-RADS 3 mamográfico/ecográfico y no debe retrasar biopsia de una lesión sospechosa.
- **RM muñeca sin contraste IV vs sin y con contraste IV:** separadas como órdenes/protocolos distintos. La primera cubre evaluación osteoarticular habitual; la segunda requiere pregunta específica (masa, infección, sinovitis, tumor o posoperatorio). No confundir ninguna con artro-RM, que utiliza contraste intraarticular.
- **RM mamaria bilateral diagnóstica vs cribado alto riesgo:** se mantienen separadas, porque una evalúa un hallazgo/pregunta clínica y la otra examina población asintomática de riesgo elevado.
- **RM mamaria bilateral diagnóstica vs estadificación:** se mantienen separadas; cáncer conocido y extensión locorregional corresponden a categoría BI-RADS 6 y requieren informe de extensión, no un informe de problema diagnóstico.
- **Defaults eliminados:** no se presupone respuesta completa, estabilidad, lesión benigna, cáncer confirmado, contraste administrado ni procedimiento de artrografía.


## Triage de agrupaciones y duplicados — Tanda 210

- **RM pancreática con MRCP vs MRCP biliar:** mantener separadas. En la RM pancreática la MRCP caracteriza comunicación de quistes/IPMN con el conducto pancreático y se integra con secuencias parenquimatosas/dinámicas según indicación. La MRCP biliar primaria responde a obstrucción, coledocolitiasis, estenosis o fuga. No convertir la visualización incidental del conducto pancreático en estudio pancreático dedicado.
- **RM de partes blandas de pelvis vs protocolos pélvicos por órgano:** mantener como masa profunda musculoesquelética/compartimental. No sustituye protocolos de recto, próstata, ginecológicos, cadera ni articulaciones sacroilíacas. La localización y la profundidad determinan la cobertura.
- **mpMRI diagnóstica de próstata vs mapeo prebiopsia:** comparten la misma base PI-RADS v2.1 y no representan necesariamente dos adquisiciones distintas. Se mantienen dos plantillas de informe por ahora porque la segunda requiere datos operativos de mapeo/registro de blancos para fusión; la auditoría de UX debe comprobar que la app no las presenta como dos estudios obligatorios o equivalentes a la biopsia. Reconsiderar consolidación si el selector puede ofrecer un modo opcional de mapeo en una sola plantilla sin perder trazabilidad.
- **mpMRI diagnóstica vs vigilancia activa:** mantener separadas. PI-RADS caracteriza lesiones en sospecha diagnóstica de paciente sin tratamiento radical previo; PRECISE mide cambio radiológico longitudinal en cáncer confirmado bajo vigilancia activa. No asignar PRECISE al estudio inicial.
- **PI-QUAL v2:** escala de 1–3; no existe umbral ≥4. En vigilancia activa, calidad no diagnóstica no debe forzarse a PRECISE 1–5: registrar PRECISE X/no puntuable según calidad.
- **Defaults ocultos:** se eliminó el objeto `defaults` de la plantilla de masa profunda pélvica; se mantiene la regla global de no prellenar hallazgos normales ni procedimientos no realizados.


## Triage de agrupaciones y duplicados — Tanda 211

- **Estadificación rectal basal vs restadificación post-neoadyuvante:** se mantienen separadas; la segunda requiere evaluación de respuesta y comparación temporal, no se resuelve con cT basal.
- **RM renal sólida vs quística:** se mantiene una plantilla renal común porque comparten la adquisición anatómica renal y pueden coexistir en un mismo estudio; Bosniak v2019 es un subapartado exclusivo de lesión quística caracterizada y no una categoría aplicable a masa sólida.
- **RM rodilla sin contraste vs con contraste IV:** no se crea plantilla gemela por el contraste aislado. La RM convencional de rodilla suele realizarse sin contraste; el gadolinio se reserva para preguntas específicas. Artro-RM directa sí es un procedimiento diferente, pero no se crea entrada nueva en esta tanda sin comprobar que el catálogo carece de plantilla dedicada.
- **RM hipófisis con dinámica vs sin dinámica:** una plantilla dedicada puede cubrir ambas variantes de adquisición según la indicación. Dinámica no es obligatoria para toda patología selar; no se duplica el catálogo por una secuencia opcional.
- **Masa nasosinusal vs rinosinusitis no complicada:** no fusionar. La RM se reserva aquí para masa, extensión de tejidos blandos/perineural/orbitaria/intracraneal y complicaciones; TC es complementaria para hueso.
- **Defaults eliminados:** rodilla (normalidad meniscal/ligamentaria/cartilaginosa y manejo automático), hipófisis y cavidad nasosinusal (técnica/hallazgos/conclusiones/recomendaciones prellenados).


## Triage de agrupaciones y duplicados — Tanda 212

- **RM tobillo simple / contraste IV:** se normaliza como RM de tobillo sin contraste IV. La RM convencional sin contraste responde a la mayoría de preguntas musculoesqueléticas (lesión osteocondral, inestabilidad, tendones); contraste IV se reserva a masa, infección, sinovitis u otra pregunta específica. No crear dos plantillas solo por contraste. Artro-RM es procedimiento intraarticular diferente.
- **RM vesical VI-RADS:** mantener como protocolo dedicado de estadificación local. VI-RADS requiere T2, DWI/ADC y DCE; si DCE no se realiza o la calidad es insuficiente, no asignar categoría VI-RADS. La plantilla no sustituye cistoscopia/TURBT ni histología.
- **Angio-RM cervical vs intracraneal:** conservar separadas. La primera evalúa vasos extracraneales desde arco/orígenes hasta base de cráneo; la segunda evalúa el polígono de Willis y circulación intracraneal. No son duplicados por compartir modalidad MRA.
- **Angio-RM arterial vs venografía-RM:** mantener separadas por compartimento vascular y pregunta clínica. La MRV no debe interpretarse como MRA.
- **Trombosis venosa cerebral:** la pérdida de señal TOF puede deberse a flujo lento o complejo; correlacionar con imágenes fuente, anatomía, secuencias sensibles a sangre y CE-MRV/CTV cuando proceda. No concluir trombosis por asimetría aislada de senos transversos.
- **Defaults retirados:** tobillo, vejiga, angio-RM cervical e intracraneal y MRV cerebral. Los placeholders quedan como guía de captura, no como hallazgos preseleccionados.


## Triage de agrupaciones y duplicados — Tanda 213

- **Angio-RM runoff vs angio-RM aórtica:** conservar separadas; el runoff evalúa el eje arterial de miembros inferiores y solo incluye aortoilíacas si se adquieren para cartografía. Se reserva a evaluación anatómica cuando afecta decisión vascular/revascularización.
- **RM órbitas vs RM cerebral/pares craneales:** conservar separadas por cobertura, bobina, planos finos y pregunta clínica. La RM cerebral no sustituye la evaluación dedicada del globo, nervio óptico intraorbitario, ápice y compartimentos orbitarios.
- **RM suprarrenal vs RM abdomen general:** conservar como protocolo dirigido a caracterización adrenal; chemical-shift es clave en lesiones indeterminadas. No aplicar diagnóstico de adenoma a caída heterogénea de señal ni sustituir evaluación hormonal.
- **Cisternografía-RM vs cine de flujo de LCR:** mantener separadas. Cisternografía 3D T2 busca comunicación/fístula craneal; cine de contraste de fase evalúa flujo pulsátil en un plano y no localiza fuga. No trasladar DSM/CTM espinal a recomendaciones para fuga de base de cráneo.
- **Localización mamaria guiada por RM vs biopsia mamaria guiada por RM:** procedimientos distintos. Biopsia obtiene tejido; localización coloca dispositivo para guiar excisión quirúrgica. La localización no sustituye biopsia cuando esta es factible/indicada y debe coordinarse con cirugía.
- **Defaults retirados:** runoff y órbitas; las otras tres plantillas no tenían defaults precargados, pero se revisaron placeholders y límites del flujo.


## Triage de agrupaciones y duplicados — Tanda 214

- **Infarto agudo vs cardiopatía isquémica crónica/viabilidad:** desagregación efectiva. La fase aguda requiere caracterización de edema y complicaciones (MVO/hemorragia/trombo) en el contexto temporal; la evaluación crónica se centra en cicatriz, transmuralidad y posible reserva contráctil. Se crea el registro f1a0c002-0001-4000-8000-000000000006; el original queda limitado a cardiopatía isquémica crónica/viabilidad. La transmuralidad de LGE no debe expresarse como viabilidad binaria ni como predicción individual absoluta.
- **Perfusión miocárdica de estrés:** se mantiene como plantilla propia; no es intercambiable con LGE de cicatriz ni con protocolo de infarto agudo. La respuesta fisiológica, preparación y adecuación del estrés deben documentarse; cuantificación solo si se adquirió y procesó con método validado.
- **Miocarditis:** se mantiene separada de miocardiopatía genérica. Los criterios Lake Louise revisados combinan al menos un marcador T1-based y uno T2-based; un solo dominio no satisface el criterio combinado.
- **Miocardiopatía genérica vs fenotipos dedicados:** se conserva como plantilla residual para fenotipos no cubiertos. MCH, arritmogénica, amiloidosis, sarcoidosis y sobrecarga férrica ya tienen flujos dedicados; no deben seleccionarse como genérica si existe una plantilla específica.
- **Cardiopatía congénita genérica vs Fontan/Fallot:** se conserva la plantilla genérica para otras lesiones/shunts complejos; las plantillas específicas Fontan y Fallot permanecen independientes. Qp/Qs solo se calcula con flujos técnicamente válidos, sitios apropiados y sin discordancias no resueltas.
- **Defaults retirados:** las cinco plantillas cardíacas de esta tanda tenían objetos `defaults` que duplicaban placeholders; se vaciaron y se revisaron las cuatro secciones.


## Triage de agrupaciones y duplicados — Tanda 215

- **Angio-RM renal vs mesentérica:** mantener separadas; territorios, indicaciones y cobertura vascular diferentes. La MRA mesentérica se reserva principalmente a escenarios crónicos/seleccionados; CTA es preferida en sospecha aguda y no debe retrasarse.
- **RM nativa de cadera vs artro-RM directa:** mantener separadas. La segunda requiere inyección intraarticular y distensión articular; no es equivalente a contraste IV ni estudio inicial universal. Se elimina `defaults` duplicado de artro-RM.
- **Venografía torácica central vs iliocava:** desagrupación real. SVC/braquiocefálicas y eje IVC/ilíacas requieren coberturas, temporización y descripciones segmentarias diferentes. El registro original queda como venografía torácica central; se crea una plantilla independiente iliocava (f1a0c002-0002-4000-8000-000000000004).
- **Venografía iliocava vs portal/hepática:** mantener separadas. El flujo portal/esplénico/mesentérico y venas hepáticas corresponde a evaluación hepatovascular, no a obstrucción del retorno venoso sistémico.
- **Defaults ocultos:** se vacían los objetos `defaults` de angio-RM renal, angio-RM mesentérica, artro-RM de cadera, venografía central y sistema portal/hepático; los placeholders quedan como guía editable, no como contenido preseleccionado.


## Triage de agrupaciones y duplicados — Tanda 216

- Endometriosis vs leiomiomas/adenomiosis: mantener separadas; mapeo de implantes por compartimentos y planificación multiorgánica no es equivalente a cartografía miometrial/FIGO de leiomiomas.
- Cáncer cervical vs endometrial: mantener separadas; órganos de origen, planos de adquisición y criterios de extensión local difieren. No asignar estadificación completa solo desde RM.
- Masa anexial O-RADS MRI: mantener independiente; algoritmo multiparamétrico de riesgo para lesión anexial indeterminada, con requisitos específicos de DCE/no-DCE. No fusionar con estadificación ginecológica.
- No hubo desagrupación genuina adicional en esta tanda; no se infló el número de registros.
- Se vaciaron los cinco objetos `defaults` ocultos y se preservaron cuatro secciones editables con placeholders, sin hallazgos precargados.


## Triage de agrupaciones y duplicados — Tanda 217

- **MRS tumoral vs epilepsia vs metabólica/leucodistrofia:** mantener tres plantillas. Aunque comparten la adquisición espectroscópica, cambian la colocación del voxel, pregunta clínica, metabolitos prioritarios e interpretación; fusionarlas obligaría a mezclar flujos incompatibles. No crear variantes adicionales por TE/campo magnético: son parámetros de adquisición, no plantillas independientes.
- **Angio-RM de aorta torácica y/o abdominal:** mantener una sola plantilla parametrizada por cobertura. La aorta es un eje anatómico continuo y un examen puede cubrir territorio torácico, abdominal o toracoabdominal; la plantilla exige consignar segmentos realmente adquiridos y no afirma normalidad fuera de cobertura. No se justifica desagregar solo por territorio cuando la indicación y el protocolo permiten cobertura conjunta.
- **RM uretrográfica:** mantener una sola plantilla para anatomía masculina y femenina con campos condicionales. RUG/VCUG tienen indicaciones y rendimiento diferentes según sexo/anatomía; MRI es complementaria en escenarios seleccionados, incluidos estenosis posterior compleja, lesión traumática, divertículo y fístula. Dividir por sexo duplicaría el mismo flujo de RM y no aporta dos exámenes independientes.
- **Defaults ocultos:** se vacían los cuatro objetos de defaults de cada una de las cinco plantillas T217. Se revisan placeholders para que recojan datos, no precarguen hallazgos ni conviertan una medición/metabolito no adquirido en resultado.


## Triage de agrupaciones y duplicados — Tanda 218

- **Artro-RM directa de hombro vs RM nativa de hombro:** mantener separadas. La artro-RM exige inyección intraarticular y distensión, con utilidad seleccionada para labrum/inestabilidad; la RM nativa es alternativa en determinados escenarios y no debe convertirse automáticamente en artro-RM.
- **RM de mano vs RM de muñeca:** mantener separadas por anatomía, FOV y estructuras objetivo. La mano incluye metacarpianos/falanges, MCP/IP, poleas y placas volares; muñeca/carpianos tienen otra cobertura y preguntas.
- **RM de pie vs RM de tobillo:** mantener separadas. Pie se centra en tarso distal, metatarsianos, falanges, placas plantares y espacios intermetatarsianos; no incluye por defecto mortaja ni ligamentos del tobillo.
- **Simple vs con contraste IV:** no crear plantillas separadas solo por contraste; la indicación clínica determina si se añade. El contraste no es rutinario en estudios musculoesqueléticos de mano/pie sin sospecha de infección, masa o sinovitis específica.
- **Defaults ocultos:** retirados de las tres entradas T218; placeholders conservan captura de procedimiento, región y limitaciones sin precargar hallazgos.


## Triage de agrupaciones y duplicados — Tanda 219

- **Infección espinal vs RM posoperatoria por fibrosis/recurrencia:** mantener separadas. La pregunta de infección exige evaluación discal, platillos, epidural y colecciones, con uso de contraste según escenario; no es equivalente al estudio posquirúrgico de recurrencia discal/fibrosis.
- **Mielografía-RM por fuga de LCR vs RM espinal convencional:** mantener separadas. La secuencia 3D fuertemente T2 y la evaluación de SLEC/divertículos orientan a mielografía dinámica; no es un simple protocolo de columna ni confirma siempre el punto de fuga.
- **Restadificación rectal vs estadificación inicial:** mantener separadas por tratamiento previo, interpretación de fibrosis/respuesta, ycMRF/ycEMVI y decisión de preservación de órgano. No fusionar con plantilla de estadificación primaria.
- **MCH vs miocardiopatía arritmogénica:** mantener separadas por fenotipo, mediciones/criterios, secuencias y pregunta clínica diferentes. No usar una plantilla genérica de miocardiopatía para ambos.
- **Defaults ocultos:** retirados de las dos plantillas cardíacas T219; contenido útil se transfirió a placeholders. Las tres plantillas restantes ya tenían defaults vacíos.
- No se identifica un split adicional justificado ni duplicados clínicos entre las cinco entradas.


## Triage de agrupaciones y duplicados — Tanda 220

- **Fontan vs otras cardiopatías congénitas:** mantener plantilla dedicada por fisiología univentricular, conexiones cavopulmonares, fenestración, colaterales y balance de flujos. No fusionar con Fallot ni con cardiopatía congénita genérica.
- **Fallot reparada vs Fontan:** mantener separadas. Fallot requiere cuantificación de insuficiencia pulmonar, volúmenes VD, RVOT, ramas pulmonares y lesiones residuales; la plantilla Fontan tiene otra anatomía y hemodinámica.
- **T2* hierro vs amiloidosis vs sarcoidosis:** mantener tres plantillas. T2* cuantifica susceptibilidad/depósito de hierro con calibración específica; amiloidosis requiere caracterización de infiltración difusa y algoritmo de tipificación extracardíaco; sarcoidosis requiere patrón de lesión/fibrosis y correlación con actividad por FDG-PET. No agruparlas bajo una única plantilla de miocardiopatía infiltrativa.
- **Defaults ocultos:** retirados de Fontan y Fallot, trasladando los elementos de protocolo/medición a campos editables. No se crean registros adicionales: las cinco entradas son exámenes clínicamente distintos ya existentes.


## Triage de agrupaciones y duplicados — Tanda 221

- **Abdomen completo vs abdomen superior:** conservar ambas. La primera cubre de forma sistemática riñones bilaterales y aorta/VCI además de los órganos superiores; la segunda es un examen dirigido a hígado, vesícula/vía biliar, páncreas y bazo. No son duplicados aunque compartan cuatro órganos.
- **Ecografía de bazo dirigida vs abdomen completo/superior:** conservar separada por pregunta focal, mediciones y caracterización de lesión/vasos hiliares.
- **Cadera adulta vs DDH infantil:** conservar separadas por anatomía en desarrollo, morfología acetabular Graf y estabilidad dinámica neonatal frente a patología musculotendinosa/bursal/neuromuscular adulta.
- **Nervio ciático en ecografía adulta de cadera:** se corrige la restricción previa. El parámetro AIUM MSK contempla su evaluación en región posterior; la plantilla la permite si indicada, sin atribuirle capacidad para excluir patología intrapélvica.
- No se identifican divisiones adicionales ni duplicados que justifiquen incrementar el catálogo.


## Triage de agrupaciones y duplicados — Tanda 222

- **Ecocardiograma fetal estructural vs fetal para arritmia/hemodinamia:** conservar separados: anatomía segmentaria estructural frente a ritmo/hemodinámica fetal y monitorización dirigida.
- **TEE diagnóstico 2D vs TEE 3D para planificación estructural:** conservar separados. El segundo requiere volúmenes 3D, reconstrucción multiplanar/en-face, mediciones específicas de anatomía diana y evaluación de candidatura a dispositivo; no es simplemente un TEE diagnóstico con una secuencia adicional ocasional.
- **TTE completo adulto vs eco estrés con ejercicio:** conservar separados por condiciones fisiológicas, adquisición seriada bajo carga, criterios de respuesta/isquemia y requisitos temporales de imagen.
- **Eco estrés ejercicio vs farmacológico:** conservar separados; el agente/estímulo, protocolo, monitorización, etapas y criterios de interpretación difieren.
- No se identifican divisiones adicionales justificadas ni duplicados entre estas cinco plantillas.


## Triage de agrupaciones y duplicados — Tanda 223

- **Dobutamina para isquemia vs viabilidad:** conservar una plantilla de estrés farmacológico con ramas explícitas por pregunta clínica, no dos registros redundantes. Las dosis bajas y la respuesta bifásica son propias de la pregunta de viabilidad; el escalamiento de dosis altas y objetivo de FC responden a isquemia.
- **Eco fetal estructural vs fetal de arritmias/hemodinamia:** mantener separadas: anatomía segmentaria completa frente a mecanismo del ritmo, conducción mecánica y repercusión hemodinámica.
- **TTE pediátrico completo vs fetal:** mantener separadas por paciente/etapa, anatomía posnatal y evaluación de shunts/ductus/vasculatura frente a circulación fetal.
- **Ecografía de codo y protocolo dedicado de nervio cubital:** mantener el estudio MSK de codo como examen regional que incluye nervio cubital medial y dinámica básica; el protocolo neuromuscular dedicado sigue reservado a neuropatía focal compleja/cuantiﬁcación específica. No excluir el nervio de la evaluación anatómica habitual.
- **Ecografía MSK cervical vs ecografía de partes blandas del cuello:** mantener separadas: músculos/arquitectura/maniobras musculoesqueléticas frente a masas, ganglios, tiroides y otras estructuras cervicales.
- No se justifica crear nuevas plantillas ni fusionar estas entradas.


## Triage de agrupaciones y duplicados — Tanda 224

- **Neurosonografía neonatal vs ecografía transfontanelar genérica:** conservar como protocolo dedicado por edad, ventanas y métricas de lesión prematura/ventriculomegalia; no fusionar con neurosonografía de lactante mayor u otros estudios craneales dirigidos.
- **Ecografía salival vs partes blandas/ganglios cervicales:** mantener separadas por glándula/conducto y patología obstructiva/inflamatoria frente a masas y ganglios cervicales.
- **Hombro MSK vs artro-RM/RM de hombro:** mantener separadas. US valora manguito, bíceps, bursa y dinámica; no caracteriza de forma completa labrum ni patología intraarticular profunda.
- **Ecografía hepática ± Doppler ± elastografía vs ecografía abdominal completa/superior:** mantener como flujo específico hepático multiparamétrico. Doppler/elastografía son componentes opcionales del mismo estudio, no razones para duplicar plantillas por modalidad añadida.
- **Ecografía mamaria diagnóstica vs intervencionismo mamario guiado:** mantener separadas; la primera caracteriza y asigna BI-RADS, la segunda documenta consentimiento/procedimiento/dispositivo/muestras/complicaciones.
- No se identifican divisiones adicionales justificadas.


## Triage de agrupaciones y duplicados — Tanda 225

- **Biopsia mamaria guiada vs ecografía mamaria diagnóstica:** mantener separadas. Una caracteriza y categoriza la lesión; la otra documenta consentimiento, time-out, anestesia, dispositivo, muestras, marcador y complicaciones.
- **Mama postquirúrgica/post-radioterapia vs ecografía de implantes:** mantener separadas. El primer flujo evalúa lecho, fibrosis, colecciones y recurrencia; el segundo integridad/complicaciones del implante.
- **Ecografía mamaria unilateral vs bilateral:** mantener separadas por alcance y pregunta clínica (focal/seguimiento unilateral frente a evaluación bilateral diagnóstica). Usar la misma lexicón BI-RADS sin duplicar criterios.
- **Muñeca MSK vs mano MSK:** mantener separadas por anatomía y FOV. La muñeca incluye carpo, compartimentos extensores, flexores/canal carpiano y Guyon; mano incluye metacarpianos/falanges, MCP/IP, poleas y placas volares.
- **Cervicometría vs ecografía obstétrica de datación/estructural:** mantener separada por pregunta clínica y técnica transvaginal estandarizada; no incorporar la medición de longitud cervical como hallazgo automático en toda ecografía obstétrica.
- No se justifican splits adicionales ni fusiones.


## Triage de agrupaciones y duplicados — Tanda 226

- **Datación CRL 1T vs cribado 11–14 semanas (TN/anatomía):** mantener separadas. La primera establece localización/viabilidad y EDD; la segunda añade evaluación anatómica y cribado específico, que no debe quedar implícito en la plantilla de datación.
- **Anatomía 2T vs ecografía 3T de crecimiento/bienestar:** mantener separadas por objetivo y criterios. La primera es survey anatómico; la segunda evalúa crecimiento, líquido, placenta y Doppler por indicación.
- **Gestación múltiple vs singleton:** mantener protocolo dedicado por corionicidad/amnionicidad, identificación estable, discordancia y complicaciones específicas TTTS/TAPS/sFGR.
- **3D/4D vs ecografía anatómica 2D:** 3D/4D se mantiene como adquisición complementaria, no se fusiona con el protocolo diagnóstico 2D ni se presenta como sustituto.
- No se justifican splits adicionales ni fusiones.


## Triage de agrupaciones y duplicados — Tanda 227

- **Ecografía pancreática vs abdomen completo/superior:** mantener plantilla pancreática focal por medición del conducto, proceso unciforme, colédoco distal y región peripancreática; el examen completo/superior puede no documentar con detalle todos esos elementos. Si se trata de un examen general, usar plantilla abdominal correspondiente.
- **Paratiroides vs masas cervicales/tiroides:** mantener separada por localización preoperatoria tras diagnóstico bioquímico, búsqueda de glándulas ectópicas y relación con tiroides/tráquea/esófago; no confundir con diagnóstico de hiperparatiroidismo.
- **Masa superficial general vs masa/adenopatía cervical:** mantener separadas. La segunda requiere mapa por niveles cervicales y criterios ganglionares; la primera caracteriza planos superficiales y relación con fascia/músculo/paquete neurovascular.
- **Pelvis transabdominal vs transvaginal:** mantener protocolos por vía/ventana y alcance complementario; no duplicar resultados ni afirmar estructuras no visualizadas.
- No se justifica split adicional ni fusión.


## Triage de agrupaciones y duplicados — Tanda 228

- **Doppler peneano dinámico vs ecografía escrotal/pélvica:** mantener dedicado por prueba farmacológica intracavernosa y medición hemodinámica seriada; no fusionar con US anatómica de genitales externos.
- **Renal/vesical vs renal Doppler/trasplante:** mantener el protocolo básico separado de estudios vasculares dedicados; evaluación prostática transabdominal opcional no equivale a TRUS ni biopsia.
- **Rodilla MSK vs nervio fibular común dedicado:** el estudio regional puede localizar el nervio en fosa poplítea/cuello peroneal, pero neuropatía focal requiere protocolo neuromuscular específico. Mantener ambos flujos.
- **Suprarrenal pediátrica vs masa suprarrenal adulta:** conservar una plantilla con ramas por edad/contexto, sin crear duplicados; la capacidad de US difiere sustancialmente.
- **Tiroides vs mapeo ganglionar cervical:** mantener separadas; la revisión ganglionar breve del estudio tiroideo no equivale a un mapa cervical completo por niveles.
- No se identifican splits adicionales ni duplicados.


## Triage de agrupaciones y duplicados — Tanda 229

- **Ecografía tiroidea B-mode vs elastografía tiroidea complementaria:** duplicado consolidado. La elastografía es una adquisición opcional del mismo examen y no tiene un lexicón/umbral universal ni modifica ACR TI-RADS. Se integran campos opcionales en la plantilla principal y se elimina la plantilla independiente `9b54072b-0c93-41be-8a81-d78efa33a3b2` del catálogo activo. La fila del registro permanece marcada como consolidada para trazabilidad.
- **Mapeo ganglionar cervical vs ecografía focal de masa cervical:** se mantienen separadas tras acotar el segundo flujo. El mapeo es un survey oncológico sistemático bilateral por niveles; la masa cervical es un estudio focal del bulto/compartimento y ganglios regionales pertinentes, no un survey completo.
- **TRUS diagnóstica vs biopsia prostática:** mantener separadas por anatomía/volumen y evaluación diagnóstica frente a procedimiento invasivo, guía de aguja, muestreo, frascos y complicaciones.
- **Biopsia transrectal vs transperineal guiada por TRUS:** se mantiene una plantilla de procedimiento con campo obligatorio de vía y protocolo de preparación diferenciado; no se duplican registros porque la guía ecográfica, trazabilidad de objetivos/muestras y documentación del procedimiento son comunes. La vía no se oculta ni se asume.
- **Tobillo MSK vs pie/plantar:** mantener separadas por anatomía, FOV y estructuras objetivo.


## Triage de agrupaciones y duplicados — Tanda 230

- **TCD hemodinámico general vs TCD vasoespasmo HSA vs drepanocitosis vs microémbolos vs shunt con microburbujas:** mantener protocolos separados. Los objetivos, métricas, criterios, ventanas y provocaciones son distintos; el TCD general no debe absorber criterios de indicaciones específicas.
- **VCI focal vs Doppler portal/hepático:** mantener separados. El primero busca permeabilidad/obstrucción iliocava; el segundo caracteriza hemodinámica hepatoportal y colaterales. La VCI puede aparecer en ambos, pero la pregunta y los datos requeridos difieren.
- **TVP vs reflujo venoso crónico vs mapeo preoperatorio:** mantener separados por compresión/diagnóstico de trombo frente a maniobras de reflujo y cartografía venosa.
- **AAA vs Doppler aórtico vascular completo vs vigilancia post-EVAR:** mantener separados. El AAA se centra en diámetros/crecimiento; el Doppler aórtico completo evalúa estenosis/flujo; post-EVAR busca saco/endofuga y requiere protocolo dedicado.
- No se justifica split ni fusión adicional.


## Triage de agrupaciones y duplicados — Tanda 231

- **TCD vasoespasmo HSA vs TCD general:** mantener separado. El primero requiere vigilancia seriada, Lindegaard y contexto de HSA; el segundo caracteriza hemodinámica sin aplicar criterios de vasoespasmo.
- **Carótidas/vertebrales/subclavias vs Doppler arterial de EESS:** mantener separados. El primero clasifica estenosis carotídea y flujo vertebral/robo; el segundo evalúa perfusión arterial del brazo y lesiones segmentarias. El segmento subclavio puede compartirse, pero la pregunta y protocolo difieren.
- **Arterial EEII vs ABI/TBI fisiológico:** mantener dúplex anatómico separado de prueba fisiológica; se registran juntos solo si ambos se realizaron, sin sustituir uno por otro.
- **Escrotal no urgente vs escroto agudo/torsión:** mantener separados por urgencia, objetivo y tiempo crítico; no utilizar la plantilla no urgente para descartar torsión.
- No se justifican splits ni fusiones adicionales.


## Triage de agrupaciones y duplicados — Tanda 232

- **Reflujo venoso EEII vs TVP EEII:** mantener separados. El primero requiere posición dependiente, maniobras de reflujo, mapeo axial y tributarias/perforantes; el segundo usa compresión seriada para trombosis y no clasifica insuficiencia crónica.
- **Venoso EESS vs mapeo preoperatorio FAV/AVG o Doppler de acceso:** mantener separados por pregunta (trombosis/permeabilidad central vs calibre/continuidad de arterias/venas para creación o flujo/estenosis del acceso).
- **Vías biliares/vesícula vs abdomen superior/completo:** mantener protocolo focal de vesícula y colédoco con ayuno y Murphy, aunque comparta órganos; los otros son surveys más amplios.
- **TVUS ginecológica vs TVUS embarazo temprano:** mantener separadas por pregunta, criterios diagnósticos y léxico. O-RADS no se aplica a embarazo ectópico ni pérdida gestacional.
- No se justifican splits ni fusiones adicionales.


## Triage de agrupaciones y duplicados — Tanda 233

- **Doppler renal vs ecografía renal/vesical:** mantener separados. El primero requiere ayuno, insonación de arterias renales/accesorias, ratio renal-aórtico y ondas intrarrenales; el segundo estudia parénquima, sistema colector y vejiga.
- **Doppler mesentérico vs portal/hepático:** mantener separados por circulación arterial esplácnica y criterios respiratorios/postprandiales frente a flujo venoso portal/hepático.
- **Ecografía neonatal de columna vs RM de columna:** mantener US como estudio de ventana acústica en lactantes pequeños y RM para caracterización/edad mayor; no duplicar una plantilla por edad, usar ventana y limitaciones.
- **Apendicitis vs invaginación pediátrica:** mantener separadas por anatomía/criterios y urgencia; apéndice base-punta/compresión frente a invaginación ileocólica/enteroentérica, perfusión y punto guía.
- **Invaginación diagnóstica vs reducción neumática/hidrostática:** mantener separadas. La ecografía diagnostica y caracteriza; la reducción es procedimiento terapéutico con consentimiento, contraindicaciones, presión/medio, fluoroscopia/US, éxito/complicaciones y verificación posterior.
- No se justifican splits ni fusiones adicionales.


## Triage de agrupaciones y duplicados — Tanda 234

- **Ecografía del píloro vs ecografía abdominal pediátrica:** mantener protocolo focal dinámico; no fusionar con survey abdominal. Piloroespasmo y estenosis fija exigen observación dirigida y medición específica.
- **US renal/vesical pediátrica por UTD, ITU o anomalía congénita:** mantener una sola plantilla renal-vesical parametrizada por indicación. El protocolo comparte órganos y mediciones; UTD, infección y sospecha de obstrucción se diferencian con contexto y campos condicionales. No se justifica duplicar un examen por etiqueta de indicación.
- **Escroto agudo/torsión vs escrotal no urgente:** mantener separados. La urgencia, evaluación del cordón, límites del Doppler y comunicación inmediata son críticos y no deben quedar diluidos en la plantilla electiva.
- **Torsión anexial urgente vs TVUS ginecológica/embarazo temprano:** mantener separada la plantilla urgente por la prioridad de pedículo, perfusión comparativa, límites del Doppler y comunicación inmediata. No fusionar con evaluación ginecológica electiva ni con embarazo temprano.
- **Doppler de injerto renal vs Doppler de arterias renales nativas:** mantener separados por anatomía quirúrgica, anastomosis, vasos receptores, arterias múltiples y complicaciones periinjerto.
- No se detecta una agrupación interna que requiera crear nuevos registros en estas cinco plantillas; las variantes por edad, indicación o técnica se recogen en campos contextuales sin generar duplicados.


## Triage de agrupaciones y duplicados — Tanda 234

- **Píloro vs ecografía abdominal pediátrica general:** mantener estudio dinámico dedicado por mediciones de muscular/canal y observación de apertura/paso; no fusionar con abdomen completo.
- **UTD pediátrico vs renal/vesical adulto:** mantener separado por criterios APD/cálices/uréter/parénquima/vejiga y estratificación P1–P3 dependiente de edad/tiempo posnatal.
- **Escroto agudo/torsión vs escrotal no urgente:** mantener separados por urgencia, perfusión, cordón/whirlpool y riesgo de demora; la plantilla no urgente no se usa para descartar torsión.
- **Torsión anexial vs TVUS ginecológica no urgente:** mantener separadas por pregunta urgente, protocolo Doppler de bajo flujo/pedículo y comunicación quirúrgica inmediata.
- **Injerto renal vs Doppler de arterias renales nativas:** mantener separados por anatomía de anastomosis/vasos receptores, múltiples arterias, vena del injerto y complicaciones periinjerto.
- No se justifican splits ni fusiones adicionales.


## Triage de agrupaciones y duplicados — Tanda 235

- **Doppler TIPS vs Doppler portal/hepático general:** mantener separados. El TIPS exige muestreo del stent por segmentos, anastomosis/venas de salida, comparación con basal y sospecha de disfunción de derivación; no es un Doppler portal general.
- **Vigilancia post-EVAR vs ecografía de aorta/AAA:** mantener separadas. El control EVAR evalúa saco excluido, endofuga, ramas y dispositivo; no sustituye CTA de sellado/solapamiento ni es cribado de aneurisma nativo.
- **FAV nativa vs AVG protésico:** mantener separadas por conducto, anastomosis, patrones de estenosis y complicaciones. No trasladar criterios hemodinámicos de una a otra.
- **Bypass autógeno infrainguinal vs bypass protésico:** mantener diferenciados. El beneficio de vigilancia dúplex rutinaria está mejor respaldado para conductos venosos autólogos; para prótesis la efectividad es incierta. El registro/protocolo de la prótesis no debe heredar automáticamente el calendario ni criterios de la vena.
- No crear variantes por intervalos de seguimiento o por indicación aislada; son controles del mismo dispositivo/procedimiento y se registran fecha, indicación y comparación temporal dentro de la plantilla correspondiente.


## Triage de agrupaciones y duplicados — Tanda 236

- **Bypass autógeno vs protésico:** mantener separados por material, patrones de lesión y evidencia de vigilancia; el calendario del bypass venoso no se extrapola a prótesis.
- **Mapeo venoso para bypass de EEII vs mapeo de acceso de hemodiálisis:** mantener separados. El primero selecciona conducto venoso para revascularización arterial de pierna; el segundo mapea arterias/venas de brazo, alternativas de anastomosis y drenaje central para FAV/AVG.
- **Mapeo de acceso vs estudio de FAV/AVG existente:** mantener separados. La cartografía preoperatoria selecciona vasos nativos y alternativas; el estudio posoperatorio evalúa flujo, estenosis, trombosis y complicaciones del acceso creado.
- **DASS/DHIS vs TOS arterial vs Doppler arterial convencional de EESS:** mantener separados. DASS examina perfusión digital en presencia de acceso y respuesta a compresión; TOS arterial requiere maniobras posicionales y busca compresión/lesión de salida torácica; el Doppler arterial convencional evalúa enfermedad arterial segmentaria sin esas maniobras.
- **No crear plantillas separadas para FAV y AVG dentro del estudio DASS:** la pregunta clínica (hipoperfusión distal asociada al acceso) y la evaluación fisiológica son compartidas; el tipo/configuración de acceso queda documentado como variable del protocolo.


## Triage de agrupaciones y duplicados — Tanda 235

- **Bypass protésico vs bypass venoso autólogo:** mantener separados por material, criterios hemodinámicos y evidencia de vigilancia; no extrapolar ratios/intervalos de un injerto al otro.
- **Mapeo venoso de EEII para bypass vs mapeo venoso EESS para acceso AV:** mantener separados por territorio, objetivo de conducto y variables (longitud utilizable para bypass vs profundidad/distensibilidad/arteria de inflow y drenaje central para acceso).
- **Mapeo preoperatorio FAV/AVG vs Doppler de acceso establecido:** mantener separados; el primero planifica vasos nativos, el segundo mide flujo, estenosis, trombosis y complicaciones de una fístula/injerto existente.
- **DASS/DHIS vs TOS arterial:** mantener separados. DASS evalúa hipoperfusión distal relacionada con acceso AV y respuesta a compresión; TOS evalúa compresión posicional subclavio-axilar y lesión estructural.
- No se identifican splits ni fusiones adicionales.


## Triage de agrupaciones y duplicados — Tanda 236 (neurosonografía)

- **TOS venoso vs TVP de miembro superior:** mantener separados. TVP estándar busca trombosis/permeabilidad con compresión seriada donde posible; TOS venoso añade evaluación dinámica costoclavicular, síntomas posicionales, colaterales y límites centrales. El TOS puede ser trombótico o no trombótico.
- **Plexo braquial vs ecografía cervical/MSK o TOS vascular:** mantener separado. El plexo requiere rastreo neural C5–T1 por niveles y tiene limitaciones propias; no se sustituye por Doppler de vasos ni por ecografía cervical genérica.
- **Mediano, cubital y ciático:** mantener tres protocolos anatómicos diferenciados. El mediano se centra en entrada del túnel carpiano y causas ocupantes; el cubital requiere túnel cubital y dinámica de flexión; el ciático es profundo y limitado al trayecto extrapelviano accesible. No hay justificación para unificar por ser neurosonografía.
- **No separar variantes por medición/umbral:** CSA, diámetro, relación con segmento de referencia y maniobras dinámicas son campos del mismo examen, no plantillas adicionales.


## Triage de agrupaciones y duplicados — Tanda 236

- **TOS venoso vs TVP EESS convencional:** mantener TOS venoso separado por evaluación dinámica posicional y compresión costoclavicular; TVP convencional prioriza compresión/segmentos en neutro. La evaluación dinámica no debe sustituir búsqueda de trombo.
- **Plexo braquial vs ecografía focal de masa cervical/vascular:** mantener separado por trazado neural desde ramos/troncos hasta ramas y correlación electrodiagnóstica; una ecografía cervical genérica no evalúa plexo completo.
- **Mediano/túnel carpiano vs muñeca MSK:** mantener separados. Muñeca MSK revisa tendones/articulaciones y nervio de forma incidental; el estudio neuromuscular mide CSA, referencias, ratio y causas secundarias.
- **Cubital/codo vs codo MSK:** mantener separados. El protocolo regional incluye nervio cubital como estructura anatómica; el neuromuscular cuantifica CSA/diámetro, localiza compresión y evalúa movilidad en todo el trayecto pertinente.
- **Ciático vs cadera MSK:** mantener separados. Cadera MSK examina tendones/articulaciones y puede ver segmento glúteo si indicado; protocolo ciático sigue el nervio extrapelviano y documenta neuropatía focal, con límites profundos explícitos.
- No se justifican splits ni fusiones adicionales.


## Triage de agrupaciones y duplicados — Tanda 238

- **Nervio fibular común vs ecografía MSK de rodilla/tobillo:** mantener separado. El protocolo rastrea el nervio alrededor de cabeza/cuello fibular y busca neuropatía/ganglión tibiofibular; no es un survey tendinoso/articular.
- **Nervio tibial/túnel tarsiano vs ecografía MSK de tobillo:** mantener separado por objetivo neural, trayecto retromaleolar, ramas plantares y evaluación de masas/variantes. La ecografía no es prueba rutinaria aislada de túnel tarsiano.
- **Neuroma de Morton vs ecografía MSK de pie:** mantener protocolo focal para nervio interdigital y diferenciación de bursa; el examen MSK general puede no incluir maniobra dinámica dirigida.
- **Nervio radial y ramas vs ecografía MSK de codo/muñeca:** mantener separado por rastreo neural del surco espiral, bifurcación y ramas profundas/superficiales; no duplicar el examen articular/tendinoso.
- **Nervio cutáneo femoral lateral vs ecografía de cadera/plexo lumbar:** mantener separado por trayecto sensitivo focal alrededor de EIAS/ligamento inguinal y variantes; no evalúa raíces ni plexo intrapélvico.
- No crear plantillas separadas por CSA, nivel de medición o rama si se trata del mismo nervio/procedimiento; se documentan como campos del protocolo anatómico correspondiente.


## Triage de agrupaciones y duplicados — Tanda 237

- **Nervio sural vs nervio fibular común/superficial:** mantener separados por trayecto sensitivo posterolateral, relación retromaleolar con safena menor/Aquiles y tamaño/ramificación; no son intercambiables.
- **Nervio safeno/rama infrapatelar vs nervio femoral o nervio para vasto medial:** mantener focalizado en canal aductor y rama infrapatelar, sin confundir estructuras motoras adyacentes ni duplicar una ecografía general de rodilla.
- **SIS vs HyCoSy:** mantener separadas. SIS distiende y caracteriza cavidad endometrial con salina; HyCoSy utiliza contraste para documentar paso tubárico y permeabilidad. La SIS no demuestra permeabilidad y HyCoSy puede incluir una fase SIS adicional sin convertir ambos procedimientos en una única plantilla.
- **MES TCD vs TCD de shunt derecha-izquierda vs vasoespasmo:** mantener separados. MES espontáneas se cuentan durante monitorización prolongada de un vaso; shunt requiere contraste agitado y maniobra de Valsalva; vasoespasmo requiere velocidades/índices seriados y contexto de HSA.
- No crear variantes por duración, contraste o número de espacios examinados; son parámetros del mismo procedimiento y se documentan en técnica/hallazgos.


## Triage de agrupaciones y duplicados — Tanda 237

- **Nervio sural vs nervio fibular superficial:** mantener separados por territorio sensitivo y trayecto anatómico; ambos pueden comunicarse/variar, por lo que el informe documenta ramas y variantes sin fusionar.
- **Nervio safeno/infrapatelar vs nervio femoral/para vasto medial:** mantener separado; la rama infrapatelar es variable y su lesión posquirúrgica tiene pregunta/territorio propio.
- **SIS vs HyCoSy:** mantener separadas. SIS distiende la cavidad endometrial para pólipos/miomas/sinequias/nicho; HyCoSy utiliza contraste y observa tránsito tubárico/derrame peritoneal. SIS no informa permeabilidad.
- **MES espontáneas vs prueba de shunt derecha-izquierda con microburbujas:** mantener separadas. MES monitoriza eventos espontáneos en vaso/tiempo definidos; shunt requiere contraste agitado y maniobra provocadora, y cuantifica paso de microburbujas.
- No se justifican splits ni fusiones adicionales.


## Triage de agrupaciones y duplicados — Tanda 239

- **Shunt derecha-izquierda TCD vs monitorización MES:** mantener separados. El shunt utiliza contraste agitado y Valsalva para detectar paso derecha-izquierda; MES espontáneas se monitorizan sin contraste durante un periodo prolongado. Ninguno sustituye al TCD de vasoespasmo.
- **Ecografía de implantes vs cribado mamario:** mantener objetivos separados. La integridad del implante evalúa cápsula/shell/seroma/silicona y no sustituye mamografía/DBT según edad/riesgo. Vigilancia de silicona asintomática tiene su propio calendario ACR/FDA; salinos asintomáticos no requieren imagen rutinaria.
- **Absceso, hematoma y cuerpo extraño:** mantener tres protocolos. Absceso/flegmón busca infección y colección; hematoma exige temporalidad y descartar flujo vascular; cuerpo extraño requiere localizar material, artefactos y relaciones para extracción. No fusionar por compartir región de partes blandas.


## Triage de agrupaciones y duplicados — Tanda 240

- **Hernia de pared abdominal vs hernia inguinal/femoral: DESAGREGAR.** Se crea una plantilla nueva para ingle. Pared abdominal incluye defectos umbilicales/ventrales/incisionales/lumbares/Spigel y evalúa capas musculares, peritoneo y contenido. La ingle requiere diferenciar directa/indirecta con vasos epigástricos inferiores y femoral con ligamento inguinal/vasos femorales, además de exploración dinámica de pie si es necesario. ACR clasifica por separado hernia de pared y hernia de ingle, con protocolos anatómicos distintos. El catálogo aumenta realmente en una plantilla.
- **Ganglión vs masa de partes blandas:** mantener separados. El ganglión tiene evaluación dirigida de origen articular/vaina y cuello/comunicación; una masa sólida/vascular requiere otro algoritmo.
- **Ecografía MSK mano vs pie:** mantener separadas por estructuras y maniobras específicas; no fusionar con muñeca/tobillo ni con neurosonografía focal.
- **TCD drepanocitosis vs TCD general/MES/shunt/vasoespasmo:** mantener separado. La estratificación se basa en TAMMV/TAMX en vasos/edades/genotipos definidos; MES y shunt son preguntas distintas.
- **Ecografía 11–14 semanas vs datación temprana o morfológica 2.º trimestre:** mantener separada. TN requiere ventana CRL 45–84 mm y técnica validada; la anatomía temprana tiene alcance propio y no reemplaza morfológica del segundo trimestre.


## Triage de agrupaciones y duplicados — Tanda 238

- **Hernia dinámica vs masa superficial:** mantener separadas. Hernia requiere Valsalva/bipedestación, defecto/cuello, contenido y reducibilidad; masa superficial es caracterización estática/dinámica sin defecto fascial.
- **Ganglión vs quiste/masa superficial inespecífica:** mantener separado por relación periarticular/vaina, cuello de comunicación y maniobras dinámicas; si no se demuestra comunicación, no presumirla.
- **Mano MSK vs muñeca MSK:** mantener separadas por FOV y estructuras: mano (dedos, metacarpianos, poleas, placas volares, MCP/IP) vs muñeca (carpo, compartimentos extensores, túnel carpiano/Guyon).
- **Pie MSK vs tobillo MSK:** mantener separadas por fascia plantar, placas plantares, MTP/espacios intermetatarsianos frente a tendones/ligamentos/recesos del tobillo.
- **TCD drepanocitosis vs TCD general/vasoespasmo:** mantener separado por edad/fenotipo, vasos, métrica TAMMV/TAMX y umbrales específicos de riesgo de ictus; no reutilizar criterios de vasoespasmo.
- No se justifican splits ni fusiones adicionales.
