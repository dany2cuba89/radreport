# Auditoría clínica externa del catálogo de plantillas

## Alcance y criterio de validación

La auditoría se realiza sobre cada definición de estudio/protocolo, no sobre la mera estructura JSON. Se contrastan: identidad del procedimiento, indicación y modalidad, técnica/proyecciones o secuencias, anatomía evaluada, descriptores, clasificación, limitaciones y recomendaciones de seguimiento. Se separan protocolos cuando la diferencia modifica la adquisición, el objetivo o la interpretación.

Las fuentes de protocolo de hospitales sirven como ejemplos técnicos locales; no se convierten en parámetros universales. Los parámetros de adquisición que dependen del fabricante, equipo, paciente o institución no deben fijarse como valores universales. Las recomendaciones terapéuticas no deben aparecer como instrucciones automáticas en una plantilla de informe.

**Estado histórico:** el párrafo original de Tanda 159 y las tandas anteriores se conserva como registro cronológico, no como inventario vigente.

**Estado vigente reconciliado tras Tanda 242 (2026-12-25):** el catálogo contiene **430 plantillas activas y 430 UUID únicos**. El ledger conserva **431 filas** porque una fila es el registro histórico consolidado de elastografía tiroidea y no representa una plantilla activa. La segunda pasada semántica está completada (**431/431 filas; 0 pendientes**), incluyendo las revisiones por tandas y sus contrastes con fuentes clínicas externas descritos en este documento y en `docs/PLAN_AUDITORIA_CLINICA_PENDIENTE.md`. T241 cerró la revisión semántica de hernia dinámica, ganglión, mano/pie MSK y TCD de drepanocitosis; T242 completó el barrido global de defaults heredados (152 eliminados: 116 CR, 33 NM, 3 PT). La validación clínica final independiente permanece en **0 aprobadas** y la liberación institucional en **0 aprobadas**. La segunda pasada, las fuentes citadas y la limpieza estructural no equivalen a aprobación clínica ni autorización de producción. Para el estado operativo por UUID, prevalecen `docs/PLAN_AUDITORIA_CLINICA_PENDIENTE.md` y `docs/REGISTRO_ESTADO_AUDITORIA_CLINICA.csv`.

## Tanda 1 — Mamografía y procedimientos mamarios (MG)

**Resultado:** 10 de 10 definiciones revisadas y corregidas en `backend/app/data/radiology_templates/mg.json`.

| ID | Plantilla | Resultado de la revisión |
|---|---|---|
| `09acd410-0fe5-430a-b53e-548a5e32e045` | Galactografía | Se limita a ductografía para secreción patológica; se exige identificar el conducto con secreción activa; se eliminan diagnósticos histológicos (p. ej. carcinoma in situ) como conclusión directa y términos de realce inapropiados. |
| `be1fb0a1-1d49-4700-b564-44318ba4a7bc` | Tomosíntesis | Se eliminan ángulos y espesores universales dependientes del equipo; se separan descriptores de mamografía 2D y tomosíntesis; se elimina «realce» como descriptor de DBT convencional. |
| `748df0e9-4e44-49f8-ad9d-1de1f8452923` | Mamografía bilateral de tamizaje | Se restringe a pacientes asintomáticas y vistas rutinarias CC/MLO; las vistas adicionales pasan a evaluación diagnóstica. |
| `10238549-36d6-470f-9185-ffaf011ce44d` | Biopsia percutánea con aguja de corte estereotáxica/DBT | Se corrige el uso incorrecto de BAAF: se diferencia muestreo citológico de biopsia con aguja de corte; se elimina la obligación universal de clip y de radiografía de espécimen; se exige concordancia radiológico-patológica. |
| `3240b4b3-7ff7-4b4d-b207-05443a62fd54` | Biopsia asistida por vacío | Se corrige el nombre para no llamar BAAF a la BAV; se especifica muestreo asistido por vacío y correlación radiológico-patológica, sin recomendar cirugía o intervalos fijos automáticamente. |
| `0772e1c4-0d15-481b-b09f-c4409cdb7c27` | Mamografía postratamiento | Se retira el intervalo universal de 6–12 meses durante 2–3 años; se exige comparar con estudios previos y adaptar seguimiento al tratamiento y protocolo oncológico. |
| `b13072d2-9142-4a21-b85f-617b2d464c1c` | Mamografía diagnóstica | Se distingue de tamizaje; se admite unilateral o bilateral según indicación y vistas complementarias dirigidas. |
| `91d25915-31ab-4fbe-a454-c6e96bc172f8` | Mamografía con contraste (CEM) | Se corrige la concentración de yodo fija e incorrecta; se sustituye por pauta de referencia ACR de 1–1,5 mL/kg (máximo 150 mL), con agente/protocolo local, y ventana de adquisición aproximada de 2–2,5 min; se eliminan exclusiones automáticas por embarazo, función renal o alergia sin evaluación individual. |
| `485008db-5b8a-4f75-bd95-aa9143dbf645` | Proyecciones adicionales | Se eliminan ángulos universales y seguimientos automáticos; se registra qué vista se hizo y si el hallazgo persiste o se resuelve. |
| `16d138f0-9773-4eee-9146-45b87bf8e2e7` | Mamografía con implantes | Se aclara que la mamografía no descarta rotura intracapsular de implante de silicona; las vistas de desplazamiento mejoran la evaluación del tejido mamario, y la evaluación de integridad requiere modalidad apropiada (US/RM según indicación). |

### Fuentes externas contrastadas

#### Tamizaje, diagnóstico y terminología

1. ACR — Breast Imaging Frequently Asked Questions (2021): el tamizaje rutinario se limita ordinariamente a CC y MLO; el estudio diagnóstico responde a síntomas/hallazgos y puede requerir vistas adicionales. https://cs.acr.org/-/media/ACR/Files/Advocacy/2021-Breast-Imaging-Frequently-Asked-Questions.pdf
2. National Cancer Institute — Breast Cancer Screening (PDQ): describe las proyecciones CC y MLO para tamizaje y los estándares de calidad mamográfica. https://www.cancer.gov/types/breast/hp/breast-screening-pdq
3. FDA — Mammography Quality Standards Act (MQSA): requisitos de calidad y notificación de densidad mamaria vigentes. https://www.fda.gov/radiation-emitting-products/mammography-quality-standards-act-mqsa-and-mqsa-program/regulations-mammography-quality-standards-act-mqsa
4. ACR — BI-RADS v2025: terminología, estructura del informe, categorías y recomendaciones estandarizadas para mamografía, ecografía y RM mamaria. https://www.acr.org/Clinical-Resources/Clinical-Tools-and-Reference/Reporting-and-Data-Systems/BI-RADS

#### Biopsia mamaria guiada por estereotaxia/tomosíntesis

1. ACR — Practice Parameter for the Performance of Stereotactic/Tomosynthesis-Guided Breast Interventional Procedures: elección de guía/dispositivo, muestreo, concordancia y control de calidad. https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=65
2. Canadian Association of Radiologists — Practice Guidelines on Breast Imaging and Interventions: selección de aguja, biopsia asistida por vacío y preferencia por biopsia con aguja gruesa cuando sea segura. https://journals.sagepub.com/doi/10.1177/08465371261451254
3. Royal College of Pathologists — Non-operative reporting of breast cancer screening: describe la biopsia asistida por vacío y su uso en muestras mamarias guiadas por imagen. https://www.rcpath.org/static/4b16f19c-f7bd-456c-b212f557f8040f66/G150-Non-op-reporting-breast-cancer-screening.pdf

#### Mamografía con contraste (CEM)

1. ACR — Practice Parameter for the Performance of Contrast-Enhanced Mammography: agente yodado no iónico de baja osmolaridad, dosis de referencia 1–1,5 mL/kg (máximo 150 mL), inicio de adquisición no más de 2–2,5 min y protocolo local. https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=114&ReleaseId=2
2. EUSOBI — Contrast-enhanced mammography recommendations: variabilidad de protocolos, dosificación por peso, comienzo de adquisición alrededor de 2 min y reporte BI-RADS. https://link.springer.com/article/10.1007/s00330-026-13054-w
3. Canadian Association of Radiologists — Practice Guidelines on Contrast-Enhanced Mammography: concentración, técnica y seguridad de CEM. https://journals.sagepub.com/doi/10.1177/08465371261451253

#### Galactografía y secreción por el pezón

1. RadiologyInfo/ACR-RSNA — Galactography (Ductography): indicación principal y preparación del estudio. https://www.radiologyinfo.org/en/info/galactogram
2. ACR — Appropriateness Criteria, Evaluation of Nipple Discharge: selección de imágenes y limitaciones de ductografía. https://www.sciencedirect.com/science/article/pii/S1546144022006548
3. Canadian Association of Radiologists — Breast Imaging and Interventions: galactografía como alternativa en secreción patológica cuando RM no está disponible o está contraindicada; limitaciones técnicas. https://car.ca/wp-content/uploads/2025/02/Breast-Imaging-Intervention-EN-2025.pdf
4. European Society of Radiology — Multimodality approach to the nipple-areolar complex: indicación y técnica de canalización del conducto. https://link.springer.com/article/10.1186/s13244-020-00896-1

#### Implantes mamarios

1. RadiologyInfo/ACR-RSNA — Breast Implant Evaluation: RM sin contraste para rotura intracapsular de silicona; mamografía/DBT para cribado según edad y riesgo. https://www.radiologyinfo.org/en/info/acs-breast-implant-evaluation
2. ACR — Appropriateness Criteria, Breast Implant Evaluation (2025 update): la mamografía no detecta rotura intracapsular de silicona; deben distinguirse evaluación del implante y cribado de cáncer. https://www.sciencedirect.com/science/article/pii/S1546144026000359
3. American Academy of Family Physicians — Breast Implants: Common Questions and Answers: vistas de desplazamiento Eklund y limitaciones de la mamografía para valorar el implante. https://www.aafp.org/afp/2021/1100/p500
4. NCBI Bookshelf — Breast Implants: revisión de las modalidades de imagen para integridad y complicaciones del implante. https://www.ncbi.nlm.nih.gov/sites/books/NBK441998/

## Tanda 113 — Enema opaco de contraste único y doble contraste (CR)

**Resultado:** se desagrupó la plantilla `e9a123ef-5120-406b-bb9b-d587d5fb6481` en dos definiciones independientes. La plantilla original ahora representa el enema de contraste único (bario de baja densidad o contraste hidrosoluble según contexto); la nueva plantilla `391952be-6cd5-41cf-ba9a-2328f75770ee` representa el doble contraste con bario de alta densidad y aire. Se separan los objetivos y controles técnicos: opacificación luminal y selección de contraste en el primero; recubrimiento mucoso, distensión y visualización por segmentos en el segundo. No se fijan concentraciones ni parámetros de equipo como universales.

**Fuentes externas contrastadas:**
1. ACR — *Practice Parameter for the Performance of Contrast Enema Examination in Adults*: diferencia las técnicas de contraste único y doble, sus indicaciones/contextos, preparación y criterios de calidad; describe contraste hidrosoluble en escenarios de fuga/perforación, obstrucción/volvulus y segmentos posquirúrgicos. https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=9
2. RadiologyInfo (ACR/RSNA) — *Lower GI X-ray (Barium Enema)*: describe el estudio de colon, uso de bario/contraste y aire, proyecciones y precauciones ante sospecha de perforación. https://www.radiologyinfo.org/en/info/lowergi

**Límite:** esta tanda valida la separación y los campos de informe contra esas fuentes; no equivale a validación clínica prospectiva ni aprobación institucional.

## Tanda 114 — Radiografía dental (DX)

**Resultado:** se revisaron las cinco plantillas DX activas. Se corrigieron cinco puntos de alcance clínico: (1) la periapical diagnóstica ya no ofrece bitewing u oclusal como técnicas alternativas dentro del mismo protocolo; (2) el control endodóntico queda limitado a periapical comparativa reproducible; (3) la bitewing ya no incluye periapicales ni se describe como revisión radiográfica de toda la boca; (4) las panorámicas no contienen kVp/mA/tiempos universales ni atribuyen a la imagen capacidades cefalométricas o periapicales que no tiene; (5) se eliminan recomendaciones de tratamiento y controles a intervalos fijos. Se precisa que la selección y frecuencia de imágenes dependen de historia, examen clínico, riesgo y estudios previos; CBCT no se propone para detección de caries ni como primera línea rutinaria.

**Fuentes externas contrastadas:**
1. Benavides et al., ADA–AAOMR, *Patient selection for dental radiography and cone-beam computed tomography: Clinical recommendations* (2026): selección individualizada, indicaciones específicas de bitewing/periapical/panorámica, recomendaciones pediátricas y endodónticas, seguimiento posoperatorio y uso selectivo de CBCT. https://www.sciencedirect.com/science/article/pii/S2212440325013252
2. American Academy of Pediatric Dentistry, *Best Practices: Prescribing Dental Radiographs* (2026): selección por etapa de dentición, evaluación clínica previa y seguimiento basado en riesgo y hallazgos. https://www.aapd.org/globalassets/media/policies_guidelines/bp_radiographs26.pdf
3. American Association of Endodontists, *Use of Cone Beam Computed Tomography in Endodontics* (2015): radiografías intraorales como modalidad de elección para evaluar cicatrización cuando no hay signos/síntomas; CBCT selectiva según caso. https://www.aae.org/specialty/wp-content/uploads/sites/2/2017/07/conebeamstatement.pdf

**Límite:** esta revisión corrige alcance, campos de informe y guardarraíles contra las fuentes indicadas; no constituye diagnóstico odontológico ni aprobación institucional.

## Tanda 115 — Radiografía abdominal por proyección e indicación (CR)

**Resultado:** revisión semántica de cinco plantillas activas: abdomen supino, abdomen erecto, serie abdominal con proyección ortogonal, serie pediátrica por sospecha obstructiva y KUB para cálculos. Se confirma que la serie combinada es un conjunto de proyecciones complementarias del mismo examen y que el ACR contempla vistas supinas y/o de haz horizontal (erecta, decúbito o lateral cruzada); por tanto, no se desagrupa artificialmente. La plantilla KUB se mantiene como estudio dirigido a cálculos radiopacos/seguimiento, con limitación explícita para cálculos radiolúcidos y sin sustituir US/TC cuando estén indicadas. No se cambió el contenido de las cinco plantillas; se añadió una prueba que protege su separación y alcance.

**Fuentes externas contrastadas:**
1. ACR–SAR–SPR — *Practice Parameter for the Performance of Abdominal Radiography*: componentes de examen, vistas supinas y de haz horizontal, utilidad de una vista supina aislada en escenarios seleccionados, posiciones pediátricas y radiografía de cálculos. https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=163&ReleaseId=2
2. ACR — *Appropriateness Criteria: Acute Onset Flank Pain—Suspicion of Stone Disease (Urolithiasis)*: CT sin contraste suele ser apropiada para la evaluación inicial; la radiografía puede ser apropiada en escenarios seleccionados y seguimiento de cálculo conocido. https://acsearch.acr.org/docs/69362/Narrative/
3. ACR — *Appropriateness Criteria: Abdominal Pain–Child* (2026): radiografía abdomen/pelvis suele ser apropiada para sospecha inicial de obstrucción intestinal pediátrica. https://www.sciencedirect.com/science/article/pii/S1546144026000402

**Límite:** se verificó identidad, alcance y separación de las cinco plantillas; esta tanda no constituye validación prospectiva ni aprobación institucional.

## Tanda 116 — Radiografía de tórax y proyecciones complementarias (CR)

**Resultado:** se revisaron seis plantillas: AP portátil, PA/lateral estándar, lordótica apical, decúbito lateral, inspiración/espiración y telecardiograma. Se corrigieron tres alcances: (1) el decúbito lateral ahora distingue lado dependiente para derrame libre y lado sospechoso hacia arriba para neumotórax; (2) la vista espiratoria se orienta a atrapamiento aéreo/obstrucción endobronquial, se explicita su utilidad limitada para neumotórax y se evita que un estudio normal excluya aspiración; (3) el telecardiograma queda definido como PA erecta de distancia foco-receptor larga, sin incluir una lateral que corresponde a otra proyección. AP portátil, PA/lateral y lordótica mantienen sus funciones específicas. Prueba de no regresión añadida.

**Fuentes externas contrastadas:**
1. ACR–SPR–STR — *Practice Parameter for the Performance of Chest Radiography* (revisado 2023): PA y lateral como estudio estándar; decúbito para neumotórax/derrame móvil; lordótica apical para localizar anomalías; vistas espiratorias para atrapamiento aéreo, con utilidad limitada para neumotórax; diferencia entre AP portátil y PA erecta. https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=129&ReleaseId=2
2. European Respiratory Society — *Imaging of pleural disease* (2023): sensibilidad de la radiografía para neumotórax según posición y ausencia de beneficio de rutina de las vistas espiratorias para aumentar sensibilidad. https://publications.ersnet.org/lookup/doi/10.1183/20734735.0172-2023
3. Organización Panamericana de la Salud — material docente de radiología: telecardiograma como proyección PA de tórax a distancia foco-receptor larga para reducir magnificación cardíaca. https://www.paho.org/sites/default/files/CursoNacionaldeRayosX.pdf

**Límite:** revisión de alcance/proyección y guardarraíles; no reemplaza la validación clínica por el equipo tratante ni aprobación institucional.

## Tanda 117 — Radiografía lumbar dinámica de flexión-extensión (CR)

**Alcance revisado:** siete plantillas CR de columna: columna total/escoliosis, cervical estática, cervical dinámica, torácica, lumbar estática, lumbosacra y unión craneocervical. Se contrastaron los alcances y proyecciones con el parámetro ACR–ASSR–SPR–SSR.

**Resultado:** se detectó que la plantilla lumbar AP/lateral permitía introducir flexión-extensión como una opción dentro del mismo estudio estático. Se separó en una nueva plantilla específica (`d97107fd-91f2-4e13-9d90-ba9108ae9570`), con proyecciones laterales dinámicas, registro de excursión/cooperación y limitaciones, mediciones reproducibles y cautela contra umbrales universales de inestabilidad. La plantilla lumbar estática ya no incluye flexión-extensión; la plantilla cervical estándar también deja de listar flexión-extensión como una vista opcional porque existe una plantilla dinámica cervical dedicada. La plantilla cervical dinámica permanece separada. Las plantillas torácica AP/lateral, lumbosacra dirigida, columna total para deformidad y unión craneocervical se mantienen independientes por región y objetivo, sin agruparlas en una plantilla espinal genérica.

**Fuentes externas contrastadas:**
1. ACR — *Appropriateness Criteria: Low Back Pain*: radiografías de flexión-extensión pueden utilizarse para evaluar movilidad anormal/estabilidad en escenarios seleccionados; la interpretación depende del contexto. https://acsearch.acr.org/list/TopicNarrativePdf?topicId=141
2. North American Spine Society — *Appropriate Use Criteria for Degenerative Lumbar Spondylolisthesis*: radiografía lateral en carga y evaluación de movilidad como parte del estudio de espondilolistesis degenerativa; no existe un criterio universal simple que sustituya la evaluación clínica. https://www.spine.org/Portals/0/Assets/Downloads/ResearchClinicalCare/DegLumbarSpondyAUC.pdf
3. ACR–ASSR–SPR–SSR — *Practice Parameter for the Performance of Spine Radiography*: proyecciones dinámicas cervicales se reservan para la evaluación de inestabilidad; limitación de movimiento impide excluirla de forma fiable. https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=152&ReleaseId=2

**Límite:** la plantilla registra movilidad observada; no diagnostica por sí sola inestabilidad clínica ni determina tratamiento quirúrgico.

## Tanda 118 — Esofagograma de contraste único y bifásico (CR)

**Resultado:** la plantilla `3948e695-fc22-4144-966f-b59887220691` que permitía «simple o doble contraste» se dividió en dos definiciones. La original ahora es exclusivamente esofagograma de contraste único, centrado en morfología, tránsito y motilidad, con contraste hidrosoluble cuando se sospecha fuga/perforación. La nueva plantilla `eeed4092-ac2f-4927-b951-33daf66dbb1b` es bifásica: combina fase de contraste único y fase de doble contraste con agente efervescente y bario de alta densidad para valorar mucosa. Incluye precauciones para disfagia líquida/posible acalasia antes de administrar efervescente, tolerancia/cooperación, sospecha de fuga y recubrimiento mucoso insuficiente. Se mantiene separada la evaluación orofaríngea modificada; el esofagograma no la sustituye.

**Fuentes externas contrastadas:**
1. ACR — *Practice Parameter for the Performance of Esophagrams and Upper Gastrointestinal Examinations in Adults*: especifica técnicas separadas de contraste único y doble contraste/bifásica; describe la fase de motilidad, el uso de bario de baja densidad, agente efervescente y bario de alta densidad, y las precauciones cuando hay sospecha de fuga o posible acalasia. https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=46&ReleaseId=2
2. ACR — *Appropriateness Criteria: Dysphagia*: distingue esofagograma de contraste único, bifásico y estudio modificado de deglución; la selección depende de la localización y tipo de disfagia. https://acsearch.acr.org/docs/69471/Narrative
3. RadiologyInfo (ACR/RSNA) — *Dysphagia*: resume selección de estudios según disfagia orofaríngea/retrosternal y contexto posquirúrgico. https://www.radiologyinfo.org/en/info/dysphagia

**Límite:** la separación sigue la técnica realmente realizada y la pregunta clínica; no reemplaza la selección individual del protocolo ni la aprobación institucional.

## Tanda 119 — Intervenciones biliares percutáneas (CR)

**Resultado:** la plantilla que combinaba colangiografía transhepática, drenaje y evaluación de catéter se dividió en cinco procedimientos independientes: (1) PTC diagnóstica (`8b5f2da3-6e74-4081-ab32-4d7f9a1b3c56`); (2) drenaje biliar transhepático PTBD (`76b199d3-c370-4b1c-882d-dde4ed8689f4`); (3) colocación de stent biliar (`e47bdc17-8d07-4f72-b9c6-589ece56341e`); (4) extracción percutánea de cálculos (`4b6088fd-4efa-4a1a-abb6-5904c758f7f2`); y (5) colangiografía por catéter biliar existente con recambio (`524ef15e-5750-448e-87b7-f716a6bd8fa4`). La PTC se limita a punción diagnóstica y opacificación; PTBD incorpora guía/catéter y objetivo de descompresión; stent y extracción son intervenciones terapéuticas distintas; el control/recambio se realiza por un drenaje ya existente y no implica nueva punción transhepática. Se añade prueba de regresión para las cinco definiciones.

**Fuentes externas contrastadas:**
1. Society of Interventional Radiology — *Quality Improvement Standards for Percutaneous Cholecystostomy and Percutaneous Transhepatic Biliary Interventions* (2020): define por separado PTC diagnóstica, PTBD terapéutica, colocación de stent y extracción de cálculos; también contempla manejo longitudinal del catéter. https://www.jvir.org/article/S1051044320305923/pdf
2. ACR — *Appropriateness Criteria: Radiologic Management of Biliary Obstruction*: indica cuándo puede ser apropiado un catéter biliar percutáneo interno/externo, según etiología y anatomía. https://acsearch.acr.org/docs/69344/Narrative/
3. *Percutaneous Management of Benign Biliary Strictures* (2021): describe PTC inicial, cruce de estenosis, colocación de drenaje y sesiones posteriores de colangiografía/recambio/upsizing como etapas distintas. https://pmc.ncbi.nlm.nih.gov/articles/PMC8354718/

**Límite:** los informes separados describen procedimientos realmente realizados; no implican que todos deban efectuarse en un mismo paciente ni que la indicación de stent/extracción sea automática.

## Tanda 120 — Radiografía de miembro superior (CR)

**Alcance:** diez plantillas revisadas: antebrazo, clavícula, codo, escápula, articulación acromioclavicular, hombro, húmero, mano, muñeca y dedos.

**Resultado:** se corrigieron siete plantillas. La serie de mano ahora especifica PA, oblicua y lateral; muñeca y dedos también quedan nombrados con sus tres vistas recomendadas. El codo conserva AP/lateral como base y deja las vistas adicionales para indicación clínica. El hombro exige al menos dos proyecciones, una AP o Grashey. Se corrigió una confusión anatómica relevante: la proyección Serendipity corresponde a la articulación esternoclavicular (SC), no a la acromioclavicular (AC). La plantilla AC ahora incluye AP erecta y vista outlet/lateral, con Zanca/estrés solo si indicadas; Serendipity se trasladó a la plantilla SC como vista selectiva, con advertencia de que la TC define mejor una luxación sospechada y sus relaciones mediastínicas. Las otras tres plantillas se mantienen diferenciadas y sin cambios.

**Fuentes externas contrastadas:**
1. ACR–SPR–SSR — *Practice Parameter for the Performance of Radiography of the Extremities*: vistas mínimas recomendadas para escápula, clavícula, AC, hombro, húmero, codo, antebrazo, muñeca, mano y dedos. https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=12&ReleaseId=2
2. ACR — *Appropriateness Criteria: Acute Hand and Wrist Trauma*: radiografía inicial y evaluación adicional cuando las vistas iniciales son negativas/equívocas; una serie de solo dos vistas puede ser insuficiente en mano/muñeca. https://acsearch.acr.org/docs/69418/Narrative
3. *Sternoclavicular joint* (review, 2018): describe Serendipity como proyección de la articulación esternoclavicular y el papel de CT cuando hay sospecha significativa de malalineación. https://pmc.ncbi.nlm.nih.gov/articles/PMC6134528/
4. *Sternoclavicular joint dislocation and its management: A review of the literature* (2016): destaca la dificultad de la radiografía simple y la TC como estudio de elección para definir la luxación y estructuras vecinas. https://pmc.ncbi.nlm.nih.gov/articles/PMC4832225/

**Límite:** se corrigieron proyecciones y alcance anatómico; no se infieren lesiones de partes blandas ni estabilidad ligamentaria a partir de radiografías simples.

## Tanda 121 — Radiografía de rótula/patelofemoral (CR)

**Resultado:** la plantilla de rodilla incluía la proyección axial patelofemoral junto con AP/lateral y túnel intercondíleo. Se separó la evaluación dedicada de rótula en una nueva plantilla (`49b9074c-ab38-4b96-ae88-4c2a2e711aaa`) con proyección lateral y axial (Merchant/Skyline/Sunrise), descripción de alineación/congruencia patelofemoral y límites para cartílago/retináculos. La plantilla de rodilla conserva AP/lateral y túnel intercondíleo solo si indicado; ya no presenta la axial patelofemoral como parte del protocolo estándar. Se añadió prueba de regresión.

**Fuentes externas contrastadas:**
1. ACR–SPR–SSR — *Practice Parameter for the Performance of Radiography of the Extremities*: distingue las vistas mínimas de rodilla (AP/lateral) y de rótula (lateral y axial/patelofemoral). https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=12&ReleaseId=2
2. ACR — *Appropriateness Criteria: Acute Knee Trauma*: selección de radiografía inicial y estudios adicionales según mecanismo, examen y hallazgos. https://acsearch.acr.org/docs/69419/Narrative/

**Límite:** la plantilla de rótula describe hallazgos óseos y alineación visibles; no sustituye RM para cartílago/retináculos ni establece por sí sola indicación quirúrgica.

## Tanda 122 — Radiografía de miembro inferior (CR)

**Alcance:** nueve plantillas revisadas: cadera, calcáneo, fémur, pelvis, pie, rodilla/rótula, sacro-cóccix, tibia-peroné y tobillo.

**Resultado:** las plantillas permanecen separadas por región anatómica y objetivo. La cadera conserva lateral cross-table cuando hay trauma/sospecha de fractura y evita la posición en rana en ese escenario; pelvis AP no sustituye vistas dirigidas de cadera; fémur y tibia-peroné describen articulaciones adyacentes solo si están incluidas; calcáneo, pie y tobillo tienen proyecciones propias; sacro-cóccix no se confunde con pelvis ni columna lumbar. La proyección patelofemoral axial ya está en su plantilla específica desde Tanda 121, separada de la serie estándar de rodilla. No se detectaron otras mezclas que justificaran cambios en esta tanda. Se añadió prueba de regresión para la identidad y el alcance de las nueve plantillas.

**Fuentes externas contrastadas:**
1. ACR–SPR–SSR — *Practice Parameter for the Performance of Radiography of the Extremities*: vistas mínimas por región para cadera, pelvis, fémur, rodilla, patela, tibia-peroné, tobillo, calcáneo y pie. https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=12&ReleaseId=2
2. ACR — *Appropriateness Criteria: Acute Trauma to the Knee*: radiografía inicial y selección de vistas adicionales patelofemorales según sospecha de fractura/subluxación; RM/TC cuando radiografías no resuelven el escenario. https://acsearch.acr.org/docs/69419/Narrative/

**Límite:** esta tanda confirma alcance y separación anatómica; no sustituye la evaluación clínica ni la selección individual de proyecciones.

## Tanda 123 — Cráneo, cefalometría y estudios craneofaciales (CR)

**Alcance:** diez plantillas revisadas: cráneo AP/lateral, cefalometría lateral, cefalometría PA, mastoides, mandíbula, senos paranasales, órbitas, ATM, costillas y esternón.

**Resultado:** se corrigieron tres alcances. La telerradiografía cefalométrica de ortodoncia/cirugía ortognática queda exclusivamente lateral, con mediciones sagitales y verticales (SNA/SNB/ANB/Wits solo si trazadas). La segunda plantilla queda como PA para asimetría y dimensión transversal; se eliminan de ella las medidas sagitales que no corresponden a esa proyección. La radiografía simple de senos paranasales se limita a indicaciones excepcionales y se prohíbe como imagen inicial rutinaria para rinosinusitis aguda no complicada o enfermedad crónica; se explicita que no distingue etiología viral/bacteriana ni debe guiar antibióticos. Las plantillas de cráneo, mastoides, mandíbula, órbitas, ATM, costillas y esternón mantienen sus objetivos específicos y las limitaciones ya documentadas.

**Fuentes externas contrastadas:**
1. NCBI Bookshelf — *Orthodontics, Cephalometric Analysis*: lateral cephalometry evaluates sagittal/vertical dimensions; PA cephalometry evaluates transverse dimensions and asymmetry. https://www.ncbi.nlm.nih.gov/books/NBK594272/
2. ACR — *Appropriateness Criteria: Sinonasal Disease*: radiography of paranasal sinuses is usually not appropriate for acute uncomplicated rhinosinusitis and is not recommended as routine imaging for chronic disease; CT is preferred for selected chronic/complicated/surgical scenarios. https://acsearch.acr.org/docs/69502/Narrative/
3. AAO-HNS — *Clinical Practice Guideline: Adult Sinusitis Update*: imaging is not indicated for uncomplicated acute rhinosinusitis; sinus X-rays are not clinically indicated and CT is used for selected chronic disease. https://aao-hnsfjournals.onlinelibrary.wiley.com/doi/10.1002/ohn.1344
4. British Orthodontic Society — *Orthodontic Radiographs*: lateral cephalometry should be clinically justified and not used to predict facial growth; PA views are selected for facial asymmetry. https://www.bos.org.uk/wp-content/uploads/2022/03/Orthodontic-Radiographs-2016-2.pdf

**Límite:** las proyecciones cefalométricas son bidimensionales y dependientes de trazado/posicionamiento; no predicen crecimiento ni reemplazan evaluación clínica. La radiografía simple de senos no diagnostica etiología bacteriana.

## Tanda 124 — TC abdominopélvica sin contraste y trauma (CT)

**Resultado:** la plantilla `2b33af14-a9ad-49d5-84a3-b1126b2cfa38` se renombró y delimitó a TC de abdomen/pelvis sin contraste para urolitiasis y otras indicaciones seleccionadas; se eliminaron trauma y hemorragia como usos intercambiables. Se creó `5ec0c70c-f899-495e-a4b5-298cad22f917` para TC de abdomen/pelvis en trauma con contraste IV, incluyendo fase portovenosa como base en trauma contuso estable, CTA arterial si se sospecha sangrado/lesión vascular y fase excretora tardía si se sospecha lesión pieloureteral. Se evita contraste oral rutinario y se limita la graduación AAST a casos donde las fases y criterios permiten asignarla. La TC abdominal contrastada de fase única queda explícitamente no traumática.

**Fuentes externas contrastadas:**
1. ACR — *Appropriateness Criteria: Major Blunt Trauma, Update 2025* (publicación 2026): TC de abdomen/pelvis con contraste IV suele realizarse en fase portovenosa en trauma contuso estable; TC sin contraste tiene sensibilidad inferior para lesiones viscerales/vasculares; CTA arterial se utiliza ante sospecha de sangrado activo y fase tardía ante posible lesión del sistema urinario. https://acsearch.acr.org/docs/3102405/Narrative/
2. ACR/JACR — *Major Blunt Trauma: Update 2025*: explica que contraste oral no mejora sensibilidad/especificidad en trauma abdominal y puede retrasar diagnóstico. https://www.jacr.org/article/S1546-1440%2826%2900057-8/pdf

**Prueba de no regresión:** verifica que la plantilla sin contraste no se use como protocolo de trauma, que el protocolo de trauma exija contraste IV y documente fase/CTA/delayed según indicación, y que los conteos de CT estén actualizados.

**Límite:** la fase y cobertura dependen de estabilidad, mecanismo y lesión sospechada; no se fuerza un protocolo multifásico universal ni se asigna grado de lesión sin criterios suficientes.

## Tanda 125 — Protocolos de TC craneal y vascular cerebral (CT)

**Alcance:** siete plantillas revisadas: TC sin contraste, TC postcontraste, TC simple + postcontraste, TC de perfusión (CTP), TC espectral, angio-TC arterial del círculo de Willis y venografía-TC (CTV).

**Resultado:** se corrigió la descripción de `b74a6a9a-115d-4f28-9f39-d799e1580c8b`: representa adquisición postcontraste IV y no debe sugerir que una fase simple fue realizada si no se adquirió. La plantilla `a80b9f54-8323-4010-a535-6babea61cd23` sigue siendo explícitamente pre y postcontraste. La CTA cerebral deja de fijar un espesor de 0,6 mm y pasa a exigir espesor fino/reconstrucciones solapadas ajustadas al territorio y equipo, documentando bolus tracking/test bolus y opacificación. CTP, CTA y CTV se mantienen separadas: perfusión tisular dinámica, circulación arterial y circulación venosa, respectivamente. La TC espectral no se confunde con perfusión ni sustituye angiografía.

**Fuentes externas contrastadas:**
1. ACR–ASNR–SPR — *Practice Parameter for the Performance of Computed Tomography Angiography (CTA) of the Head and Neck*: adquisición arterial con temporización individualizada (bolus tracking/test bolus), espesor de sección de 1,5 mm o menos según territorio, reconstrucciones solapadas y cobertura dirigida; describe retardo venoso específico para CTV. https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=72&ReleaseId=2
2. ACR–ASNR–SPR — *Practice Parameter for the Performance of CT Perfusion in Neuroradiologic Imaging*: CTP es una adquisición dinámica para perfusión tisular; parámetros de dosis y cobertura dependen del escáner y del protocolo validado. https://www.asnr.org/wp-content/uploads/2019/06/CT-Perfusion-1.pdf
3. AHA/ASA — *2026 Guideline for the Early Management of Patients With Acute Ischemic Stroke*: NCCT para excluir hemorragia; CTA vascular para identificar oclusión de gran vaso; CTP o RM de perfusión en escenarios seleccionados para selección de reperfusión, sin retrasar tratamiento cuando no es necesaria. https://www.ahajournals.org/doi/full/10.1161/STR.0000000000000513

**Prueba de no regresión:** confirma separación NCCT/postcontraste/pre-post/CTP/DECT/CTA/CTV, evita inferir fase simple no adquirida y bloquea parámetros CTA fijos no respaldados por protocolo local.

**Límite:** CTP no determina por sí sola elegibilidad terapéutica; CTA arterial no sustituye CTV; la TC contrastada convencional no excluye trombosis venosa. Los parámetros técnicos se validan por equipo/protocolo.

## Tanda 126 — Protocolos de TC torácica y nódulos pulmonares (CT)

**Alcance:** ocho plantillas revisadas: mediastino, trauma, cribado LDCT, nódulo incidental, HRCT, TC simple convencional, TC contrastada de fase única y TC oncológica.

**Resultado:** se corrigió una mezcla relevante entre dos vías de detección. La plantilla de nódulo incidental queda regida por Fleischner Society 2017, solo en adultos elegibles (≥35 años, sin cáncer primario conocido ni inmunosupresión, fuera de programa de cribado); se eliminan Lung-RADS, probabilidades Brock/Mayo no calculadas y frases de normalidad no verificadas. Lung-RADS v2026 permanece únicamente en la plantilla de cribado LDCT. También se elimina de la TC torácica convencional la selección de HRCT/espiración/prono, que corresponde a la plantilla HRCT dedicada. Los demás protocolos se mantienen diferenciados por objetivo y contraste/fase.

**Fuentes externas contrastadas:**
1. Fleischner Society — *Guidelines for Management of Incidental Pulmonary Nodules Detected on CT Images* (2017): aplica a nódulos incidentales en adultos ≥35 años; excluye cribado, cáncer conocido e inmunosupresión; recomienda secciones finas contiguas para caracterización. https://pubs.rsna.org/doi/pdf/10.1148/radiol.2017161659
2. ACR — *Lung-RADS v2026*: sistema de clasificación y manejo para TC de cribado de cáncer pulmonar, no para nódulos incidentales. https://www.acr.org/clinical-resources/clinical-tools-and-reference/reporting-and-data-systems/lung-rads
3. ACR — *Appropriateness Criteria: Major Blunt Trauma, Update 2025*: contexto para diferenciar protocolo torácico de trauma con contraste de TC torácica convencional. https://acsearch.acr.org/docs/3102405/Narrative/

**Prueba de no regresión:** confirma que la plantilla incidental no emita Lung-RADS, que el cribado mantenga v2026 y que la TC convencional no ofrezca HRCT/espiración/prono como alternativas.

**Límite:** Fleischner no se aplica a cáncer conocido, inmunosupresión, menores de 35 años ni cribado; en estos escenarios la conducta requiere guía específica y contexto clínico.

## Tanda 127 — Mamografía e intervenciones mamarias (MG)

**Alcance:** las diez plantillas MG activas: galactografía, tomosíntesis, tamizaje bilateral, biopsia con aguja de corte, biopsia asistida por vacío, control postquirúrgico/postradioterapia, mamografía diagnóstica, CEM, proyecciones adicionales y mamografía con prótesis.

**Resultado:** se confirmó que las diez plantillas representan estudios/intervenciones diferenciados y no deben agruparse: tamizaje se reserva a pacientes asintomáticas; diagnóstico responde a síntomas/hallazgos; DBT y CEM son técnicas diferentes; core y BAV son métodos de muestreo distintos; galactografía requiere secreción patológica activa; las vistas adicionales completan una evaluación diagnóstica; postratamiento y prótesis tienen consideraciones propias. No se modificó el JSON en esta tanda. Se añade una prueba de regresión que protege los alcances y evita confundir mamografía con evaluación de integridad de implantes.

**Fuentes externas contrastadas:**
1. ACR — *BI-RADS v2025 Manual*: léxico y categorías actuales para mamografía, ecografía, RM y CEM; estructura de informe y conducta final. https://www.acr.org/Clinical-Resources/Clinical-Tools-and-Reference/Reporting-and-Data-Systems/BI-RADS
2. ACR — *Practice Parameter for the Performance of Contrast-Enhanced Mammography*: contraste yodado de baja osmolaridad, dosis orientativa 1–1,5 mL/kg (máximo 150 mL), inicio de adquisición no más tarde de 2–2,5 min y finalización dentro de 10 min; el protocolo local debe estar validado. https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=114&ReleaseId=2
3. ACR — *Breast Imaging and Intervention Resources*: estándares de evaluación y correlación radiológico-patológica para procedimientos mamarios. https://www.acr.org/Clinical-Resources/Breast-Imaging-Resources

**Límite:** esta revisión confirma separación y coherencia de las diez plantillas; no sustituye la concordancia radiológico-patológica ni la selección clínica individual.

## Tanda 128 — RM mamaria: cribado, problema diagnóstico y cáncer conocido (MR)

**Resultado:** se corrigió una agrupación que mezclaba tres rutas clínicas. La plantilla genérica `0f7ff885-7506-4b77-a8ae-0671def71814` queda como RM mamaria bilateral para problema diagnóstico bilateral, excluyendo cribado y estadificación. La plantilla de cribado de alto riesgo `a4582f70-d1f7-42a4-8f40-c3d7f7b5bc36` queda limitada a paciente asintomática con riesgo elevado documentado; se eliminan campos de enfermedad conocida y respuesta neoadyuvante y se refuerza que RM complementa, no reemplaza automáticamente, la mamografía. La plantilla de estadificación/respuesta `f55add54-2558-4bbb-9bb1-af9e01b66ef7` se limita a cáncer histológicamente confirmado y evaluación basal/post-neoadyuvancia; se elimina problema diagnóstico y cribado, y se aclara que respuesta patológica completa requiere histología. La plantilla unilateral focal permanece separada. Se limpiaron metadatos `defaults` heredados que contenían texto genérico contradictorio y se añadieron pruebas de regresión.

**Fuentes externas contrastadas:**
1. ACR — *Appropriateness Criteria: Female Breast Cancer Screening, 2025 Update*: RM con y sin contraste suele ser apropiada para cribado de alto riesgo, definido por riesgo vitalicio estimado >20% u otros factores de alto riesgo; se recomienda junto con mamografía/DBT. https://www.sciencedirect.com/science/article/pii/S1546144025004983
2. ACR — *Appropriateness Criteria: Monitoring Response to Neoadjuvant Systemic Therapy for Breast Cancer*: RM con y sin contraste es apropiada para determinar extensión basal y monitorizar respuesta en cáncer conocido; RM no sustituye evaluación histopatológica de respuesta. https://acsearch.acr.org/docs/3099208/Narrative/
3. ACR — *BI-RADS v2025 Manual*: terminología y evaluación final estandarizada para RM mamaria, incluida clasificación y manejo. https://www.acr.org/Clinical-Resources/Clinical-Tools-and-Reference/Reporting-and-Data-Systems/BI-RADS

**Prueba de no regresión:** comprueba que la plantilla de cribado no contenga estadificación/neoadyuvancia, la de estadificación requiera cáncer conocido y no declare respuesta patológica completa, y la diagnóstica bilateral no se utilice como cribado.

**Límite:** la RM puede estimar extensión y respuesta radiológica, pero no determina por sí sola respuesta patológica ni sustituye biopsia, correlación clínica o decisión multidisciplinaria.

## Tanda 129 — RM prostática: diagnóstico, mapeo prebiopsia y vigilancia activa (MR)

**Resultado:** se corrigieron tres plantillas que compartían campos y recomendaciones de forma confusa. La mpMRI diagnóstica (`c98e4348-63e0-4360-b932-505b838aa283`) queda para detección/localización de cáncer clínicamente significativo en paciente sin tratamiento radical; PI-RADS v2.1 y correlación PSA/PSAd/biopsia, sin PRECISE ni recomendaciones automáticas de vigilancia. La plantilla de mapeo prebiopsia (`91b5fb30-208d-430c-88ca-8ba82807d71c`) queda para sectorización, lesión índice y coordenadas de fusión; aclara que la biopsia es otro procedimiento y excluye vigilancia activa. La plantilla de vigilancia (`3f084798-38a3-44a8-8009-1abb77f4136b`) queda para cáncer localizado conocido en seguimiento, exige comparación con RM basal y previa, PI-RADS para lesión visible y PRECISE v2 para evolución (3-V/3-NonV/X). Se evita inferir progresión histológica o decidir tratamiento solo por RM. Se limpiaron defaults heredados contradictorios y se añadió prueba de regresión.

**Fuentes externas contrastadas:**
1. ACR/ESUR/AdMeTech — *PI-RADS v2.1 Report Template*: datos de PSA/biopsia previa, volumen y densidad de PSA, localización sectorial, hasta cuatro lesiones, lesión índice y extensión extraprostática. https://cs.acr.org/-/media/ACR/Files/RADS/PI-RADS/PIRADS-V2-1Report-Template.pdf
2. ACR — *PI-RADS*: estándar conjunto ACR–ESUR–AdMeTech para adquisición, interpretación y reporte de mpMRI prebiopsia. https://www.acr.org/Clinical-Resources/Clinical-Tools-and-Reference/Reporting-and-Data-Systems/PI-RADS
3. Englman et al. — *PRECISE Version 2: Updated Recommendations for Reporting Prostate MRI in Patients on Active Surveillance* (European Urology, 2024): PRECISE 1–5, subcategorías 3-V/3-NonV, categoría X por calidad no diagnóstica y comparación con RM basal y previa. https://pubmed.ncbi.nlm.nih.gov/38556436/

**Límite:** PI-RADS y PRECISE son sistemas distintos para preguntas distintas; PRECISE no sustituye biopsia ni determina por sí solo progresión histológica. La vigilancia integra MRI, PSA/PSAd, biopsias, comorbilidad y preferencias.

## Tanda 130 — RM de columna posquirúrgica, infección espinal y fuga de LCR (MR)

**Resultado:** la plantilla posquirúrgica que agrupaba hernia recidivante, fibrosis, infección y posible fístula de LCR se desglosó en tres protocolos. La plantilla original (`a9e1869a-6a0d-4a0e-afdf-8aed9b9adbe6`) queda para cambios posquirúrgicos, fibrosis epidural vs hernia recidivante y compresión residual; se eliminan infección y mielografía opcional, además del control fijo a 6–8 semanas. Se crean: (1) RM de columna para infección (`3dfa4f0a-883f-4c49-9b3a-0b2aec7da327`), con protocolo pre y poscontraste o sin contraste cuando esté indicado, para discitis-osteomielitis/absceso epidural; y (2) RM de columna para sospecha de fuga de LCR (`17e64cc2-38d7-4c3b-8dce-107f5454f8d4`), con secuencias 3D fuertemente T2 no invasivas, evaluación de SLEC y divertículos, sin gadolinio intratecal rutinario. Se explica que la MRM puede sugerir el sitio, pero la localización definitiva suele requerir CTM/DSM dinámica según patrón SLEC y sospecha de fístula venosa. Se limpian defaults heredados y se añade prueba de regresión.

**Fuentes externas contrastadas:**
1. ACR — *Appropriateness Criteria: Suspected Spine Infection*: MRI del segmento de interés sin y con contraste IV o sin contraste suele ser apropiada; MRI con contraste IV solamente no es apropiada. Incluye infección tras intervención reciente. https://acsearch.acr.org/docs/3148734/Narrative/
2. ACR–ASNR–SPR — *Practice Parameter for the Performance of Myelography and Cisternography*: mielografía RM sin contraste intratecal usa secuencias fuertemente T2 3D; la fuga extradural puede detectarse, pero seroma posquirúrgico y otras colecciones pueden simularla. El gadolinio intratecal es excepcional y off-label. https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=64&ReleaseId=2
3. Cheema et al. — *Multidisciplinary consensus guideline for the diagnosis and management of spontaneous intracranial hypotension* (2023): selección de CTM/DSM dinámica según SLEC; decúbito lateral cuando se sospecha fístula LCR-venosa; gadolinio intratecal no es primera ni segunda línea. https://pmc.ncbi.nlm.nih.gov/articles/PMC10511987/

**Límite:** RM no siempre localiza con precisión la fuga; no confundir hallazgos posoperatorios tempranos con infección sin contexto; PRECISE/PI-RADS no aplican a columna. El uso intratecal de gadolinio no se recomienda rutinariamente.

## Tanda 131 — RM cardíaca (MR)

**Alcance:** cinco plantillas: cardiopatía isquémica/viabilidad, perfusión miocárdica de estrés, miocarditis/inflamación, fenotipo de miocardiopatía y cardiopatía congénita/cuantificación de flujos.

**Resultado:** se confirma que los cinco protocolos no deben combinarse: LGE de infarto/viabilidad no presupone perfusión de estrés; perfusión de primer paso bajo estrés es una adquisición dinámica separada; miocarditis requiere dominios T1 y T2 para criterios Lake Louise revisados; miocardiopatía requiere fenotipo y caracterización tisular sin inferir etiología genética; cardiopatía congénita necesita anatomía y cuantificación de flujos/Qp:Qs solo si las mediciones son válidas. No se modifica el JSON; se añade prueba de regresión que protege la separación y los límites de interpretación.

**Fuentes externas contrastadas:**
1. Society for Cardiovascular Magnetic Resonance — *Standardized Cardiovascular Magnetic Resonance Imaging Protocols: 2020 Update*: protocolos diferenciados para cardiopatía isquémica, viabilidad, perfusión de estrés, miocardiopatías, inflamación y cardiopatía congénita. https://pmc.ncbi.nlm.nih.gov/articles/PMC7038611/
2. Ferreira et al. — *Cardiovascular Magnetic Resonance in Nonischemic Myocardial Inflammation: Expert Recommendations* (2018): criterios Lake Louise revisados requieren al menos un marcador T1-based y uno T2-based para evidencia fuerte de inflamación miocárdica. https://www.jacc.org/doi/10.1016/j.jacc.2018.09.072
3. Society for Cardiovascular Magnetic Resonance — *Guidelines for Reporting Cardiovascular Magnetic Resonance Examinations* (2021): elementos estructurales, funcionales, perfusionales y de caracterización tisular por enfermedad. https://pmc.ncbi.nlm.nih.gov/articles/PMC9052489/
4. SCMR — *Position Paper on Clinical Indications for Cardiovascular Magnetic Resonance* (2020): CMR para anatomía, función y cuantificación de flujo en cardiopatía congénita cuando la ecocardiografía no responde la pregunta. https://pmc.ncbi.nlm.nih.gov/articles/PMC7649060/

**Límite:** no inferir perfusión si no se adquirió; no aplicar Lake Louise si faltan dominios; no calcular Qp/Qs con planos o flujos discordantes; no establecer etiología genética solo por RM.

## Tanda 132 — Angio-RM y venografía-RM por territorio (MR)

**Alcance:** nueve plantillas: troncos supraaórticos, polígono de Willis, senos venosos cerebrales, runoff arterial de miembros inferiores, arterias renales, arterias mesentéricas, sistema venoso central/iliocavo, sistema portal/hepático y aorta torácica/abdominal.

**Resultado:** se confirma que los territorios arteriales y venosos se mantienen separados y que no se debe extrapolar cobertura cervical a intracraneal, runoff a aorta dedicada, renal a mesentérico ni central a portal. Se corrigió la plantilla de MRV cerebral: se explicita que hipoplasia y flujo lento/artefacto TOF pueden simular trombosis; se recomienda completar con MRV contrastada o CTV si la distinción cambia la conducta. Se eliminaron defaults heredados que sugerían anticoagulación y control a 3–6 meses automáticamente; la conducta clínica y el seguimiento quedan individualizados. Se añadió regresión para la separación de los nueve territorios.

**Fuentes externas contrastadas:**
1. ACR — *Appropriateness Criteria: Cerebrovascular Disease* (2024): MRV con contraste y CTV son pruebas apropiadas para confirmar trombosis venosa cerebral; TOF sin contraste tiene limitaciones por flujo lento/turbulento. https://acsearch.acr.org/docs/69478/Narrative/
2. AHA — *Diagnosis and Management of Cerebral Venous Thrombosis* (2024): MRV/CTV son pruebas óptimas para confirmar CVT; contraste mejora evaluación de venas pequeñas y diferencia flujo lento/hipoplasia. https://professional.heart.org/en/science-news/diagnosis-and-management-of-cerebral-venous-thrombosis/top-things-to-know
3. ACR — *Appropriateness Criteria: Renovascular Hypertension, Update 2026*: Doppler y MRA abdomen son apropiados para evaluación inicial/seguimiento de estenosis renal, con selección de contraste según función renal. https://acsearch.acr.org/docs/69374/Narrative/
4. ACR — *Appropriateness Criteria: Suspected and Known Renal or Splanchnic Artery Aneurysm*: MRA de abdomen/pelvis es apropiada para caracterizar aneurismas renales y esplácnicos. https://acsearch.acr.org/docs/3197181/Narrative/

**Límite:** no inferir trombosis por asimetría aislada de flujo; no recomendar anticoagulación o intervención por imagen aislada; documentar exactamente el territorio cubierto y no extrapolar a segmentos no adquiridos.

## Tanda 133 — Ecografía escrotal: plantilla genérica frente a protocolos dedicados (US)

**Resultado:** se eliminó `8dc117a3-b85d-4b8e-b666-177ae7d4d125` («Ecografía Escrotal/Testicular: tumor, varicocele, hidrocele, epididimitis, Doppler»), porque agrupaba escenarios ya cubiertos por dos plantillas específicas. Se mantienen: (1) Doppler escrotal no urgente (`82d7daa2-f751-4fce-a535-7d7c9e6ca697`) para varicocele, epidídimo, hidrocele y lesiones; y (2) Doppler urgente (`b8c9d012-4e3f-4a61-9b20-000000000001`) para escroto agudo/torsión, con evaluación bilateral de perfusión y cordón. Se protege la advertencia de que flujo conservado no excluye torsión y que la imagen no debe retrasar valoración quirúrgica. Se añade prueba de regresión y se actualiza inventario: 420 plantillas, US 107.

**Fuentes externas contrastadas:**
1. ACR–AIUM–SPR–SRU — *Practice Parameter for the Performance of Scrotal Ultrasound Examinations* (2025): evaluación bilateral, epidídimos/cordones, Valsalva y posición erecta para varicocele; Doppler color/power/espectral requerido en dolor escrotal agudo, con comparación bilateral y flujo arterial/venoso. https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=99&ReleaseId=2
2. ACR — *Appropriateness Criteria: Acute Onset of Scrotal Pain* (2024): ecografía escrotal y Doppler dúplex suelen ser apropiados como imagen inicial, pero la sospecha clínica de torsión requiere valoración urgente. https://acsearch.acr.org/docs/69363/Narrative/
3. Royal Children's Hospital — *Clinical Practice Guideline: Acute Scrotal Pain or Swelling*: las investigaciones no deben retrasar la revisión quirúrgica cuando la sospecha de torsión es alta. https://www.rch.org.au/clinicalguide/guideline_index/Acute_scrotal_pain_or_swelling/

**Límite:** la ecografía no excluye torsión parcial/intermitente si la clínica es preocupante; el protocolo urgente no debe retrasar decisión quirúrgica.

## Tanda 134 — Consolidación de duplicidad en Doppler de troncos supraaórticos (US)

**Resultado:** se detectó solapamiento funcional entre `616e8add-6a03-4aa1-a8fe-6f2dece5cbaa` («Eco-Doppler de Troncos Supraaórticos») y `9d0ac14e-7ceb-450c-8d09-120976e097f0` («Eco-Doppler Carotídeo/Vertebral»). Ambas cubrían carótidas, vertebrales y subclavias, con los mismos datos de velocidad, placa y clasificación de estenosis. Se eliminó la plantilla genérica y se amplió la segunda para representar una única evaluación completa de troncos supraaórticos, manteniendo placa, IMT si estandarizada, ICA/CCA, vertebrales y subclavias. Los criterios IAC modificados 2023 quedan condicionados a que el laboratorio los haya adoptado; en caso contrario, debe utilizarse un conjunto local escrito y validado. Se añade prueba de regresión y se actualiza el inventario a 419 plantillas (US 106).

**Fuentes externas contrastadas:**
1. Intersocietal Accreditation Commission — *Updated Recommendations for Carotid Stenosis Interpretation Criteria* (2023): eleva el umbral primario de PSV para estenosis ≥50% a 180 cm/s y exige integrar placa, ratio ICA/CCA y EDV; permite 125–180 cm/s con ratio ≥2 y placa significativa en casos seleccionados. https://intersocietal.org/document/carotid-stenosis-interpretation-criteria/
2. IAC — *Standards and Guidelines for Vascular Testing Accreditation* (2024): cada laboratorio debe tener un único conjunto de criterios diagnósticos escritos y validados; contempla criterios para CCA, ECA, vertebral y subclavia. https://intersocietal.org/wp-content/uploads/2024/09/IACVascularTestingStandards2024.pdf
3. Society of Radiologists in Ultrasound / IAC — *Optimization of Duplex Velocity Criteria for Diagnosis of Internal Carotid Artery Stenosis*: evidencia que el umbral SRU de 125 cm/s puede sobreestimar estenosis ≥50% y respalda criterios modificados. https://pmc.ncbi.nlm.nih.gov/articles/PMC8493430/

**Límite:** no mezclar criterios IAC/SRU antiguos con los modificados 2023; no aplicar umbrales de otro laboratorio sin validación; IMT aislado no gradúa estenosis.

## Tanda 135 — RM abdominal: MRCP, hígado, páncreas y riñón (MR)

**Resultado:** se corrigió el solapamiento entre cuatro protocolos. La MRCP (`c907427e-eb5f-49a6-af4a-13470ca39e1b`) queda centrada en el árbol biliar; se elimina el protocolo hepático gadoxetato multifásico de rutina, LI-RADS y el seguimiento de IPMN. La RM pancreática (`657d1962-d0af-4d71-8eab-a8f96bfd49a9`) queda para masas/quistes/IPMN y ducto pancreático; coledocolitiasis y fuga biliar dejan de ser su pregunta primaria. La RM hepática multifásica (`5f57416d-2c33-475f-a855-a62a735ced24`) queda para lesiones hepáticas y LI-RADS CT/MRI v2018 solo en población de riesgo elegible y con fases adecuadas; MRCP se añade únicamente si existe pregunta biliar adicional. La RM renal (`17d55fff-a8a9-451e-bfc4-781fe0308f97`) queda para masas sólidas/quísticas y Bosniak v2019; se elimina la caracterización suprarrenal, que tiene plantilla específica (`f4a5b6c7-d8e9-4f10-a2b3-c4d5e6f70819`). Se limpiaron defaults genéricos heredados y se añadieron pruebas de regresión.

**Fuentes externas contrastadas:**
1. ACR — *LI-RADS CT/MRI v2018 Core*: algoritmo diagnóstico solo en población de riesgo (cirrosis elegible, hepatitis B crónica o HCC actual/previo) y en estudios multifásicos técnicamente adecuados; el protocolo de MR puede usar contraste extracelular o hepatobiliar. https://www.acr.org/Clinical-Resources/Clinical-Tools-and-Reference/Reporting-and-Data-Systems/LI-RADS
2. Bosniak et al. — *Bosniak Classification of Cystic Renal Masses, Version 2019*: incorpora RM; la clasificación requiere caracterización completa y evaluación de realce, y no debe aplicarse a lesiones no completamente caracterizadas o de etiología infecciosa/vascular. https://pmc.ncbi.nlm.nih.gov/articles/PMC6677285/
3. European Association of Urology — *Renal Cell Carcinoma Guidelines, Diagnostic Evaluation*: Bosniak v2019 se aplica a masas quísticas renales y la imagen debe identificar la versión utilizada. https://uroweb.org/guidelines/renal-cell-carcinoma/chapter/diagnostic-evaluation
4. ACR — *LI-RADS*: identifica CT/MRI v2018 como release vigente del algoritmo de diagnóstico HCC; no se aplica a población sin factores de riesgo. https://www.acr.org/Clinical-Resources/Clinical-Tools-and-Reference/Reporting-and-Data-Systems/LI-RADS

**Límite:** LI-RADS no debe asignarse fuera de la población elegible ni con fases insuficientes; Bosniak no se asigna a una masa incompletamente caracterizada; MRCP no sustituye protocolos pancreáticos o hepáticos dedicados.

## Tanda 136 — RM rectal: estadificación basal y restadificación post-neoadyuvante (MR)

**Resultado:** la plantilla `4bf1d297-3d74-4e36-aa08-f9c8b053c79f` queda limitada a estadificación inicial, con cT/cN, MRF, EMVI, depósitos tumorales, ganglios y relación con esfínter/elevador; se eliminan respuesta/TRG y recomendaciones de restadificación. Se crea `4c1fc7fa-a233-427d-88f4-2c1f0bc00ee7` para restadificación después de quimiorradioterapia/TNT, con DWI obligatoria, microenema preparatorio recomendado, comparación basal, respuesta global (completa/near-complete/residuo menor/mayor), ycMRF/ycEMVI y cautelas actuales sobre ycT. La RM no declara cCR/pCR por sí sola; watch-and-wait requiere endoscopia, tacto rectal y comité. Se elimina el intervalo universal de 6–8 semanas; una segunda evaluación a 6–12 semanas solo se considera en near-complete response y por decisión MDT. Se añade regresión.

**Fuentes externas contrastadas:**
1. ESGAR Rectal Imaging Guideline Group — *MRI to guide clinical management of rectal cancer: updated consensus recommendations, Part I—Primary staging* (European Radiology, 2026): adquisición T2 alta resolución en tres planos, mediciones tumorales, MRF ≤1 mm, EMVI, ganglios y depósitos. https://pmc.ncbi.nlm.nih.gov/articles/PMC13212678/
2. ESGAR Rectal Imaging Guideline Group — *Part II—Restaging and response evaluation* (European Radiology, 2026): DWI obligatoria, respuesta completa/near-complete/residuo menor/mayor, limitaciones de ycT en near-complete, evaluación ycMRF/ycEMVI y segunda evaluación seleccionada a 6–12 semanas. https://pmc.ncbi.nlm.nih.gov/articles/PMC13212783/
3. ESR Essentials — *Imaging in colorectal cancer: practice recommendations by ESGAR* (2024): MRI es la técnica más precisa para respuesta, pero near-complete response requiere correlación con endoscopia y evaluación clínica. https://pmc.ncbi.nlm.nih.gov/articles/PMC11364724/

**Límite:** MRI no demuestra respuesta patológica completa; ycT detallado en near-complete es poco fiable; watch-and-wait exige evaluación multimodal y programa estricto.

## Tanda 137 — Ecografía de datación del primer trimestre y TN de 11–14 semanas (US)

**Resultado:** la plantilla `5e70af6b-c85b-40b2-9b62-be876608eb45` queda exclusivamente para datación/viabilidad del primer trimestre mediante CRL, con posición fetal neutra, plano medio-sagital, tres mediciones y consideración de FIV/estudio previo; se eliminan TN y cribado de aneuploidía. Se crea `311abde2-3249-4533-b1a7-b035b3282f9d` para el estudio de 11+0 a 14+0 semanas, con CRL 45–84 mm, técnica estandarizada de translucencia nucal (tres mediciones y mayor valor), anatomía temprana mínima y marcadores adicionales solo si el programa/operador están validados. Se aclara que TN aislada no diagnostica aneuploidía y que esta ecografía no sustituye la morfológica de segundo trimestre. La ecografía transvaginal de embarazo temprano para localización/ectópico permanece separada. Se añade prueba de regresión.

**Fuentes externas contrastadas:**
1. ISUOG — *Practice Guidelines (updated): performance of 11–14-week ultrasound scan* (2023): ventana 11+0–14+0, CRL 45–84 mm, técnica de TN en plano medio-sagital con feto neutro, tres mediciones y uso de la mayor; evaluación anatómica temprana. https://obgyn.onlinelibrary.wiley.com/doi/10.1002/uog.26106
2. ACOG — *Methods for Estimating the Due Date*: CRL es el método más preciso para datación del primer trimestre; plano medio-sagital, posición neutra y media de tres mediciones cuando sea posible; no usar diámetro medio del saco para datar. https://www.acog.org/clinical/clinical-guidance/committee-opinion/articles/2017/05/methods-for-estimating-the-due-date
3. AIUM–ACR–ACOG–SMFM–SRU — *Practice Parameter for Standard Diagnostic Obstetric Ultrasound Examinations*: CRL de primer trimestre como método más preciso y no redatar tras una ecografía previa temprana adecuada. https://onlinelibrary.wiley.com/doi/10.1002/jum.14831

**Límite:** cribado de aneuploidía requiere algoritmo validado y consejería; la ecografía no diagnostica cromosomopatía. La datación no debe reemplazar FIV ni una ecografía previa fiable.

## Tanda 138 — Ecografía renal/vesical y medición prostática opcional (US)

**Resultado:** se eliminó `c5f35fbc-1ee4-46df-993e-e437a8662b21`, duplicado funcional de `195d715b-1c96-4b6c-b00a-c877dd8ee2eb`. La plantilla conservada se amplió para incluir medición prostática transabdominal solo cuando esté solicitada y sea técnicamente posible. Se aclara que esta estimación no equivale a ecografía prostática transrectal ni a biopsia; ambas siguen con sus plantillas dedicadas. Se conservan campos de residuo postmiccional solo si se mide y advertencia de no asignar Bosniak por ecografía convencional. Se añadió prueba de regresión. Inventario: 420 plantillas, US 106.

**Fuentes externas contrastadas:**
1. AIUM — *Practice Parameter for the Performance of an Ultrasound Examination of the Abdomen and/or Retroperitoneum*, revisión 2026: la evaluación completa del tracto urinario incluye imágenes longitudinales y transversales de vejiga distendida; el residuo postmiccional puede cuantificarse y reportarse, y puede intentarse medir próstata cuando corresponda. https://onlinelibrary.wiley.com/doi/pdfdirect/10.1002/jum.70430
2. AIUM — *Practice Parameter for the Performance of Ultrasound Evaluation of the Prostate and Surrounding Structures*, revisión 2025: el abordaje transrectal ofrece mejor calidad; el transabdominal puede estimar tamaño en algunos contextos, con limitaciones, y no debe confundirse con el estudio transrectal dedicado. https://www.aium.org/docs/default-source/official-statements-or-practice-parameters/prostate_2025.pdf
3. ACR — *Appropriateness Criteria: Hydronephrosis on Prior Imaging—Unknown Cause* (2023): el dúplex de riñones y vejiga puede ser apropiado según el contexto clínico, pero la ecografía abdominal genérica no es equivalente al estudio urinario dirigido. https://acsearch.acr.org/docs/3193974/Narrative/

**Límite:** la estimación prostática transabdominal no sustituye el protocolo transrectal ni permite PI-RADS; el residuo solo se informa si se midió; no convertir un estudio renal/vesical en examen urológico completo si no se adquirieron todas las estructuras.


La siguiente tanda debe revisar CR/DX (radiografía convencional, dental y estudios fluoroscópicos/intervencionistas) separando cada procedimiento que tenga objetivo o técnica distinta. Después: CT, MR, NM y US. Las fuentes genéricas de una modalidad no bastan para declarar validado un estudio específico; cada definición debe quedar vinculada a referencias pertinentes y a un estado explícito de auditoría.


## Triage estructural — PET/CT (PT)

Se detectó que cuatro definiciones PET/CT estaban guardadas dentro del archivo de CT convencional. Se trasladaron a `pt.json` y se cambió su modalidad a `PT` (valor admitido por el modelo). Dos plantillas paraguas que mezclaban FDG, PSMA, DOTATATE, FAPI, FLT y colina quedaron inactivas. Se mantienen dos plantillas FDG activas, diferenciadas por indicación general y por infección/inflamación.

**Revisión de las dos plantillas FDG activas:**
- Se eliminó el error «60 minutos postingesta»: el intervalo de captación se cuenta desde la administración del radiofármaco.
- Se eliminó la actividad fija universal de 4–5 MBq/kg y el umbral glucémico rígido. Se registran actividad neta, glucemia, hora de inyección e intervalo de captación; la actividad y los límites dependen del protocolo y equipo.
- Se separó la preparación de FDG de las instrucciones incorrectas de DOTATATE.
- Se añadió la cautela de que FDG no es específico de neoplasia: infección, inflamación y reparación tisular también pueden captar.
- Se retiraron intervalos de repetición y recomendaciones terapéuticas automáticas.

**Fuentes externas:**
1. EANM — [18F]FDG PET/CT: Procedure Guidelines for Tumour Imaging, version 3.0 (2025): preparación, ayuno, glucemia, actividad, tiempo de captación, adquisición e interpretación. https://www.sciencedirect.com/science/article/pii/S3051292125000065
2. EANM — Technologist Guide 2023, Oncological Studies (SPECT & PET): actividad y tiempo de captación, control glucémico, adquisición y cobertura. https://eanm.org/wp-content/uploads/2024/06/EANM_2023_TechGuide.pdf
3. EANM/SNMMI — Joint practice guideline/procedure standard for [18F]FDG PET/CT in infection and inflammation (2024): datos clínicos previos, tratamientos, preparación y descripción de hallazgos inflamatorios. https://sites.snmmi.org/common/Uploaded%20files/Web/Clinical%20Practice/Procedure%20Standards/2024/EANM%20SNMMI%20Guideline%20FDG%20Infection%20and%20Inflammation_SNMMI%20BOD%20FINAL.pdf
4. SNMMI — Procedure Guideline for Tumor Imaging with 18F-FDG PET/CT: fundamentos de preparación y adquisición (referencia histórica; se usa como apoyo, no por encima de guías actuales). https://sites.snmmi.org/common/Uploaded%20files/Web/Centers/PET%20Center%20of%20Excellence/SNM%20Procedure%20Guideline%20for%20Tumor%20Imaging%20with%2018F-FDG%20PETCT%201.0%202006.pdf

**Pendiente:** no se han creado todavía plantillas individuales para PSMA, SSTR/DOTATATE, FAPI, FLT o colina. Las dos plantillas paraguas inactivas se mantienen como registros históricos, no como protocolos utilizables. Las fuentes de PSMA y SSTR se recopilarán en la tanda específica antes de activar plantillas separadas.


## Tanda 2 — TAC abdominal por órgano y fase (CT)

**Resultado:** 5 plantillas abdominales revisadas y corregidas.

| ID | Plantilla tras la revisión | Resultado |
|---|---|---|
| `2b33af14-a9ad-49d5-84a3-b1126b2cfa38` | TAC de abdomen simple | Se limita a adquisición sin contraste y se explicitan las limitaciones para caracterizar masas y vasos; se eliminan hallazgos normales precargados. |
| `6daa2090-f5b8-4e97-9f62-d2b6dfadf55a` | TAC de abdomen con contraste IV (fase única) | Se corrige la idea de que todo estudio abdominal requiere fase simple + contraste; se documenta la fase efectivamente adquirida. |
| `88d5ce51-211d-4a48-8543-c471f875b6c7` | TAC hepático multifásico | Se restringe a caracterización hepática; se eliminan protocolos pancreáticos y renales del mismo registro; LI-RADS solo en población elegible y estudio adecuado. |
| `526d38a7-aef1-41ff-ab28-1436dd9a002a` | TAC pancreático multifásico | Se separa de hígado y riñón; se centra en lesión pancreática y relaciones vasculares. No se presenta como protocolo inicial genérico de pancreatitis. |
| `6cfd1027-fa6d-4674-aacc-01c3269bd83a` | TAC renal multifásico (masa renal) | Se separa del protocolo hepático/pancreático y de litiasis/uro-TAC; se describen fases renal y limitaciones de caracterización. |

### Fuentes externas contrastadas

1. ACR–SABI–SAR–SPR — Practice Parameter for CT of the Abdomen and Pelvis: la mayoría de las preguntas clínicas pueden resolverse con una sola fase; las fases múltiples se reservan para indicaciones concretas como caracterización de lesiones o sangrado. https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=168&ReleaseId=2
2. ACR — Appropriateness Criteria, Liver Lesion–Initial Characterization: define cuándo es apropiada la CT multifásica para lesiones hepáticas y cuándo se prefieren alternativas. https://acsearch.acr.org/docs/69472/Narrative
3. ACR Accreditation Support — CT Adult Abdomen Module (revisado 2026): diferencia estudios unifásicos de protocolos específicos hepáticos, pancreáticos y renales; incluye requisitos de fase y cobertura. https://accreditationsupport.acr.org/support/solutions/articles/11000049638-technique-parameters-and-anatomic-coverage-ct-adult-abdomen-module-revised-11-10-2022-
4. Society of Abdominal Radiology / American Pancreatic Association — Pancreatic Ductal Adenocarcinoma Radiology Reporting Template: protocolo pancreático dedicado y reporte de relación con vasos, fase pancreática y portal. https://www.gastrojournal.org/article/S0016508513015886/pdf
5. Skagit Radiology — Body CT Protocols: ejemplo institucional de fases y cobertura para protocolo pancreático, con advertencia de que no es el protocolo inicial de pancreatitis. https://skagitradiology.com/wp-content/uploads/2024/01/Protocols-Body-CT-1.23.24.pdf
6. ACR — Appropriateness Criteria, Indeterminate Renal Mass: CT sin y con contraste es una opción apropiada para caracterizar una masa renal indeterminada; alternativas según contraindicación. https://acsearch.acr.org/docs/69367/Narrative
7. RadiologyInfo/ACR-RSNA — Indeterminate Renal Mass: resume las modalidades apropiadas y cuándo usar CT, RM o ecografía con contraste. https://www.radiologyinfo.org/en/info/acs-indeterminate-renal-mass
8. ACR Manual on Contrast Media: cribado individual de antecedentes y factores de riesgo; evita restricciones o premedicación por alergias no relacionadas sin indicación. https://www.acr.org/Clinical-Resources/Clinical-Tools-and-Reference/Contrast-Manual

**Nota de alcance:** esta tanda no valida aún las otras plantillas CT de tórax, cráneo, columna, pelvis, vascular, colonografía, cuello, corazón ni extremidades.


## Tanda 3 — TAC torácica (CT)

**Resultado:** 7 plantillas torácicas revisadas y corregidas.

| ID | Plantilla tras la revisión | Resultado |
|---|---|---|
| `67323a6b-6fc2-483b-8174-d6966cff554d` | TAC de tórax urgente (trauma) | Se diferencia CT simple de CT contrastada según sospecha; se elimina la prescripción automática de toracostomía/descompresión y se centra el informe en lesiones demostrables y comunicación crítica. |
| `09ec57ae-3d1c-4035-b992-0630996ca8f1` | TAC de baja dosis para cribado | Se restringe a cribado en asintomáticos elegibles y a Lung-RADS; se eliminan recomendaciones de Fleischner y criterios no propios del cribado. |
| `3828ab9d-5ef6-4bc7-b133-d49928c88fbc` | Nódulo pulmonar incidental | Se separa del cribado y se limita Fleischner a adultos/contextos incluidos en la guía; se eliminan Lung-RADS y recomendaciones universales. |
| `007085d3-2add-451e-b107-53f2939a2814` | HRCT (EPID/vía aérea) | Se separa de seguimiento de nódulos; se ajustan cortes finos, inspiración y uso selectivo de prono/espiración; se elimina el intervalo fijo de 6–12 meses. |
| `8427e723-1925-4a85-aad6-5ed42a56ad34` | TAC de tórax simple convencional | Se separa de HRCT y se explicita que el estudio sin contraste no caracteriza de forma fiable todos los vasos. |
| `af7826a3-bdcb-4386-8167-d1956bbcc918` | TAC de tórax con contraste IV (fase única) | Se elimina la adquisición simple + contrastada de rutina; se registra fase según indicación. |
| `9141f885-5762-4b37-84a4-e1e9aef25a50` | TAC de tórax oncológico con contraste | Se separa de angio-TAC pulmonar; se reserva RECIST para evaluación seriada y se elimina Deauville fuera de linfoma. |

### Fuentes externas contrastadas

1. ACR — Practice Parameter for the Performance of Thoracic CT: objetivos, indicaciones, evaluación anatómica y documentación de CT torácica. https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=13
2. ACR — Practice Parameter for HRCT of the Lungs: cortes finos, algoritmo de alta frecuencia, adquisición inspiratoria y uso selectivo de prono/espiración; el contraste suele aportar poco en enfermedad pulmonar difusa. https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=83&ReleaseId=2
3. ACR — Lung-RADS v2022: categorías y manejo de hallazgos en cribado de cáncer pulmonar. https://www.acr.org/Clinical-Resources/Clinical-Tools-and-Reference/Reporting-and-Data-Systems/Lung-RADS
4. USPSTF — Lung Cancer Screening: población elegible y cribado anual mediante LDCT, con decisión compartida y balance de beneficios/daños. https://uspstf.ahrq.gov/uspstf/recommendation/lung-cancer-screening
5. CHEST — ACR Lung-RADS v2022 Assessment Categories and Management Recommendations: detalles de categorías y manejo de hallazgos de cribado. https://journal.chestnet.org/article/S0012-3692(23)05673-8/fulltext
6. RSNA/Fleischner Society — Guidelines for Management of Incidental Pulmonary Nodules Detected on CT Images (2017): seguimiento de nódulos incidentales y ámbito de aplicación. https://pubs.rsna.org/doi/pdf/10.1148/radiol.2017161659
7. NCBI Bookshelf — CT Diagnosis and Management of Focal Lung Disease: resumen de umbrales y seguimiento Fleischner, incluidos nódulos sólidos y subsólidos. https://www.ncbi.nlm.nih.gov/books/NBK553863/
8. Society of Thoracic Surgeons — Follow-Up of Lung Nodules: recuerda que Fleischner aplica a nódulos incidentales fuera del cribado y que el riesgo individual importa. https://www.sts.org/follow-lung-nodules
9. ACR — Appropriateness Criteria, Major Blunt Trauma (2025): diferencia el valor de CT simple y contrastada en trauma torácico, especialmente para lesión vascular. https://www.jacr.org/article/S1546-1440(26)00057-8/pdf
10. American College of Surgeons — TQIP Best Practices Guidelines: Spine Injury: CT como modalidad inicial para trauma óseo de columna; RM para médula/tejidos neurales. https://www.facs.org/media/3iknlu30/acs-tqip-best-practices-spine-injury-guidelines.pdf

**Nota de alcance:** esta tanda no valida todavía las plantillas de CT de cráneo, cara/órbitas, columna, pelvis, cuello, corazón, vascular, colonografía, enterografía, mastoides ni extremidades.


## Tanda 4 — CT cardíaca y vascular estructural (CT)

**Resultado:** 3 plantillas revisadas y separadas por objetivo.

| ID | Plantilla tras la revisión | Resultado |
|---|---|---|
| `53b6386f-6f3c-47db-ade4-6a5abae6a824` | Angio-TAC coronario (CCTA) | Se limita a anatomía coronaria y reporte CAD-RADS 2.0; se eliminan evaluación universal de válvulas, FEVI, orejuela y venas pulmonares. |
| `3525bc4e-99fc-4609-8386-9df78b4e2d2a` | TAC de calcio coronario (CAC/Agatston) | Se separa la puntuación de calcio (sin contraste) de la angiografía; no se infiere estenosis ni ausencia de placa no calcificada. |
| `66a8d05b-a506-4a97-b74a-b4e2bbf748d0` | Angio-TAC para planificación TAVI/TAVR | Se convierte en protocolo dedicado de raíz aórtica y accesos iliofemorales, con medidas de anillo, ostia coronarios, raíz y vasos de acceso; se elimina la mezcla con CAD-RADS y score CAC. |

### Fuentes externas contrastadas

1. SCCT — Interpretation and Reporting of Coronary CT Angiography (2026 update): consenso vigente de interpretación, limitaciones, carga de placa, estenosis y CAD-RADS 2.0. https://www.journalofcardiovascularct.com/article/S1934-5925(26)00480-6/fulltext
2. SCCT/ACC/ACR/NASCI — CAD-RADS 2.0 (2022): categorías de estenosis, carga de placa P1–P4 y modificadores. https://www.jacc.org/guidelines/doi/10.1016/j.jcmg.2022.07.002
3. ACR — Appropriateness Criteria, Chest Pain–Possible Acute Coronary Syndrome: selección de CCTA y limitaciones del score de calcio como prueba aislada en dolor torácico agudo. https://acsearch.acr.org/docs/69403/Narrative/
4. SCCT/NASCI — Expert Consensus on Coronary CT Imaging of Atherosclerotic Plaque: documentación de carga de placa y puntuación CAC; distingue la cuantificación de calcio de la evaluación de estenosis. https://www.journalofcardiovascularct.com/article/S1934-5925(20)30474-3/fulltext
5. SCCT — CT Imaging Before TAVI/TAVR: adquisición ECG-sincronizada de raíz aórtica, valoración del anillo, alturas coronarias y evaluación de accesos vasculares. https://www.jacc.org/doi/full/10.1016/j.jcmg.2018.12.003
6. European Society of Cardiovascular Radiology (ESCR) — CT and MR Imaging Prior to TAVI: estandarización de adquisición, mediciones y reporte. https://link.springer.com/article/10.1007/s00330-019-06357-8
7. Canadian Association of Radiologists / Canadian Society of Thoracic Radiology — Cardiac CT Practice Guidelines, Part 2: Non-Coronary Imaging: planificación de intervenciones estructurales y TAVR. https://journals.sagepub.com/doi/10.1177/08465371241233228

**Nota de alcance:** esta tanda no valida aún angio-TAC de aorta, carótidas, arterias pulmonares, vasos viscerales ni miembros; tampoco CT cardíaca para otras intervenciones estructurales.


## Tanda 5 — CT craneal, perfusión, órbitas, peñascos y senos (CT)

**Resultado:** 10 plantillas revisadas y corregidas.

| ID | Plantilla tras la revisión | Resultado |
|---|---|---|
| `cf8d1d77-42b2-4917-ac71-f12888030d39` | TAC de cráneo simple | Se retiran afirmaciones normales precargadas y recomendaciones de alta/controles automáticos; se advierte que una CT normal no excluye isquemia temprana. |
| `d0ece97e-97e6-4cf3-955e-6a87189c67d8` | TAC de cráneo espectral/dual energy | Se limita a reconstrucciones espectrales realmente adquiridas; se evita confundir mapas de yodo con perfusión o CTA. |
| `759e759d-c52a-4048-92ca-3cf1e7d5c075` | TAC de perfusión cerebral (CTP) | Se eliminan volumen de cobertura y umbrales universales; se exige identificar software, mapas, calidad y limitaciones. Se aclara que CTP no debe retrasar reperfusión cuando no es necesaria. |
| `a80b9f54-8323-4010-a535-6babea61cd23` | TAC de cráneo sin y con contraste | Se reserva a indicaciones seleccionadas; se excluye como protocolo rutinario de ictus o trauma y se evita recomendar tratamiento. |
| `b74a6a9a-115d-4f28-9f39-d799e1580c8b` | TAC de cráneo con contraste | Se especifica el uso en indicaciones seleccionadas; una fase convencional no se presenta como venografía ni angiografía. |
| `39006ba9-430a-4231-bf07-73255a8b3ab9` | TAC de macizo facial/órbitas sin contraste | Se centra en trauma óseo y órbita; se eliminan umbrales quirúrgicos y antibióticos automáticos. |
| `a9c3708f-bcdd-4b9a-84c5-f097fdfd87e1` | TAC de órbitas/macizo facial con contraste | Se limita a infección/masa y extensión de tejidos blandos; trauma óseo queda en plantilla sin contraste. |
| `92639c7e-0464-4faf-9590-9a062f546ce9` | TAC de peñascos/mastoides HRCT | Se corrigen reconstrucciones y cobertura; se distingue ocupación inespecífica de criterios óseos y se indica RM-DWI cuando la pregunta sea colesteatoma residual. |
| `fa0975c1-e460-4e61-b8c1-f1ddf0c35cad` | TAC de base de cráneo/silla turca (ósea) | Se elimina el diagnóstico de microadenoma por CT como si fuera fiable; se limita a anatomía ósea y se prioriza RM dedicada para lesión hipofisaria. |
| `137ea584-7ecd-43e8-90b0-93cd2ffcc539` | TAC de senos paranasales sin contraste | Se restringe a enfermedad crónica/anatomía preoperatoria; se elimina la indicación de imagen para rinosinusitis aguda no complicada y tratamiento médico prescrito por el informe. |

### Fuentes externas contrastadas

1. ACR — Appropriateness Criteria, Head Trauma: CT craneal sin contraste para escenarios donde está indicada la imagen; no usar contraste rutinario en trauma craneal leve. https://acsearch.acr.org/docs/69481/Narrative
2. ACR — Appropriateness Criteria, Cerebrovascular Diseases–Stroke and Stroke-Related Conditions: NCCT para excluir hemorragia y selección de CTA/CTP según escenario. https://acsearch.acr.org/docs/3149012/Narrative
3. AHA/ASA — 2026 Guideline for the Early Management of Patients With Acute Ischemic Stroke: imagen inicial, CTA/CTP, ventanas extendidas y límites de perfusión avanzada. https://www.ahajournals.org/doi/10.1161/STR.0000000000000513
4. ASNR/ACR/SNIS — Imaging Recommendations for Acute Stroke and TIA Patients: protocolos de imagen vascular y perfusión, con variabilidad entre software y centros. https://www.asnr.org/wp-content/uploads/2021/08/Acute-Stroke.pdf
5. Canadian Stroke Best Practices — Imaging Selection Criteria for Endovascular Therapy (6–24 h): uso de CTP automatizada y criterios de mismatch en escenarios seleccionados. https://www.strokebestpractices.ca/-/media/1-stroke-best-practices/acute-stroke-management/csbpr7-asm-box4c.pdf
6. ACR — Practice Parameter for CT of the Head and Neck: adquisición y reconstrucciones de estudios craneales y temporales. https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=169
7. ACR Accreditation Support — CT Adult Head and Neck Module (2026): cobertura, series y parámetros técnicos de huesos temporales y senos. https://accreditationsupport.acr.org/support/solutions/articles/11000049636-technique-parameters-and-anatomic-coverage-ct-adult-head-and-neck-module-revised-5-6-2026-
8. ACR — Appropriateness Criteria, Orbits, Vision, and Visual Loss: CT orbitaria fina sin contraste para trauma óseo y evaluación de fracturas. https://acsearch.acr.org/docs/69486/Narrative/
9. ACR — Appropriateness Criteria, Sinonasal Disease: no recomienda imagen en rinosinusitis aguda no complicada; CT sin contraste en planificación quirúrgica y otras indicaciones seleccionadas. https://acsearch.acr.org/docs/69502/narrative
10. RadiologyInfo/ACR-RSNA — Sinonasal Disease: selección de CT/RM según enfermedad no complicada, complicación, masa o planificación quirúrgica. https://www.radiologyinfo.org/en/info/acs-sinonasal-disease
11. ACR — Appropriateness Criteria, Neuroendocrine Imaging (Pituitary): RM de silla turca como estudio preferido; CT puede ser alternativa seleccionada y CT sin/con contraste no es estudio inicial de rutina. https://acsearch.acr.org/docs/69485/Narrative/
12. Pituitary Society — International Consensus Guideline on Pituitary Incidentaloma (2025): RM con protocolo hipofisario para caracterización; CT no es sustituto rutinario de RM. https://www.nature.com/articles/s41574-025-01134-8

**Nota de alcance:** siguen pendientes los protocolos CT de columna, pelvis, cuello, CBCT dental/ATM, colonografía, enterografía, urotac, mediastino, pared torácica, vasos, aorta y extremidades.


## Tanda 6 — Columna: trauma, degenerativa y mielo-TAC (CT)

**Resultado:** 3 plantillas revisadas y separadas por protocolo.

| ID | Plantilla tras la revisión | Resultado |
|---|---|---|
| `d4ee5551-c158-4958-8cc6-725ecf0200ce` | Mielo-TAC de columna (contraste intratecal) | Se separa de CT simple; se documenta administración intratecal, técnica convencional/dinámica y limitaciones para localizar fugas. Se elimina la instrucción incorrecta de sedestación universal. |
| `c8d53135-230d-415d-99cd-4069e4f03986` | TAC de columna por trauma | Se centra en trauma y evaluación ósea; MRI queda para lesión ligamentosa, medular o radicular; se elimina tratamiento automático. |
| `10e7264a-c7b5-4995-8e98-a5a655ad8dd5` | TAC de columna degenerativa | Se centra en osteofitos, canal óseo y forámenes; se elimina Modic como descriptor CT y se aclara que CT no sustituye RM para tejidos neurales. |

### Fuentes externas contrastadas

1. ACR — Appropriateness Criteria, Acute Spinal Trauma (revisado 2024): CT sin contraste como imagen inicial apropiada en trauma de alto riesgo; RM para lesión ligamentosa, medular o radicular. https://acsearch.acr.org/docs/69359/Narrative/
2. American College of Surgeons — TQIP Best Practices Guidelines: Spine Injury: MDCT sin contraste como modalidad inicial en trauma cervical/toracolumbar; RM para estructura interna de médula. https://www.facs.org/media/3iknlu30/acs-tqip-best-practices-spine-injury-guidelines.pdf
3. RadiologyInfo/ACR-RSNA — Suspected Spine Trauma: selección de CT, RM y CT-mielografía según sospecha y limitaciones. https://www.radiologyinfo.org/en/info/acs-spine-trauma
4. ACR–ASNR–SPR — Practice Parameter for Myelography and Cisternography: contraste intratecal no iónico, control fluoroscópico, selección del nivel y CT posmielografía. https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=64&ReleaseId=2
5. ACR — Appropriateness Criteria, Myelopathy (2026): RM como estudio preferido para médula; CT-mielografía en preguntas seleccionadas, por ejemplo cuando hay artefacto de material. https://acsearch.acr.org/docs/69484/Narrative/
6. Neurology: Clinical Practice — Diagnosis and Treatment of Spontaneous Intracranial Hypotension: diferencia mielografía convencional de técnicas dinámicas/decúbito para localizar fístulas de LCR. https://www.neurology.org/doi/10.1212/CPJ.0000000000200290
7. American Roentgen Ray Society — Finding the Leak: Tips for CSF Leak and Venous Fistula Localization: utilidad de mielografía dinámica y hallazgos que deben documentarse. https://r3journal.arrs.org/finding-the-leak-tips-for-csf-leak-and-venous-fistula-localization/

**Nota de alcance:** falta auditar CT de cuello, pelvis, CBCT, colonografía, enterografía, urotac, mediastino, pared torácica, vascular, aorta, extremidades y otros protocolos craneales.


## Tanda 7 — Colonografía, enterografía, uro-TAC y pelvis (CT)

**Resultado:** 6 plantillas revisadas; una plantilla paraguas adicional fue desactivada por mezclar procedimientos incompatibles.

| ID | Plantilla tras la revisión | Resultado |
|---|---|---|
| `6d2a5247-290e-4dfb-97d1-ce7d36050eb2` | Colonografía por CT | Se incorpora C-RADS v2023 para hallazgos colónicos y extracolónicos; se evita clasificar como negativo un estudio inadecuado y se retiran recomendaciones automáticas de colonoscopia/intervalos. |
| `60b0d76f-a042-483c-96aa-90f7e269768b` | Enterografía por CT | Se corrige el tiempo/volumen oral rígido, se elimina MaRIA (índice de MR) y se prioriza MR/US para controles repetidos por radiación acumulada. |
| `658b78f9-395a-4595-a163-0a7a557fa2bd` | Uro-TAC con contraste (hematuria/urotelio) | Se separa de litiasis simple; se documentan fases realmente adquiridas y segmentos ureterales no opacificados; se retira furosemida universal. |
| `2b51055a-5838-486c-9e23-359e9ae2beec` | TAC de pelvis con contraste IV (fase única) | Se elimina la mezcla de fase simple, angiografía y colonografía; se reserva a indicación pélvica contrastada. |
| `404ba098-fbe4-4168-9ff7-f87e746b17d1` | TAC de pelvis simple | Se explicitan limitaciones sin contraste y se eliminan hallazgos normales/seguimiento automáticos. |
| `1b7134cb-e4b6-4a2e-8a6d-52a27be5beb0` | TAC de pelvis oncológico/ginecológico/urológico con contraste | Se exige registrar cobertura y tumor/indicación; se evita asignar TNM completo con cobertura parcial y se retiran intervalos de control universales. |
| `7d9f84cc-1435-4c78-917a-cd711f4ed024` | Plantilla paraguas de pelvis | Desactivada: mezclaba CT pélvica, angio-TAC ilíaca y colonografía, ya separadas en protocolos dedicados. No se considera validada. |

### Fuentes externas contrastadas

#### Colonografía por CT

1. ACR — C-RADS®: sistema de reporte con categorías colónicas y extracolónicas y versión actual. https://www.acr.org/Clinical-Resources/Clinical-Tools-and-Reference/Reporting-and-Data-Systems/C-RADS
2. RSNA — CT Colonography Reporting and Data System (C-RADS): Version 2023 Update: define C0–C4, hallazgos extracolónicos y manejo por categoría. https://pubs.rsna.org/doi/10.1148/radiol.232007
3. RadiologyInfo/ACR-RSNA — CT Colonography: preparación, insuflación, adquisición de baja dosis y posiciones. https://www.radiologyinfo.org/en/info/ct_colo
4. NIDDK — Virtual Colonoscopy: explica el procedimiento y diferencia con colonoscopia óptica. https://www.niddk.nih.gov/health-information/diagnostic-tests/virtual-colonoscopy

#### Enterografía por CT

1. ACR–SABI–SAR–SPR — Practice Parameter for CT Enterography: indicaciones, preparación oral, fase única para inflamación/masa y uso multifásico solo para pregunta vascular. https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=75&ReleaseId=2
2. ACR — Appropriateness Criteria, Crohn Disease: CTE/MRE para sospecha y actividad; alternativas según escenario clínico. https://acsearch.acr.org/docs/69470/Narrative/
3. ECCO–ESGAR–ESP–IBUS — Guideline on Diagnostics and Monitoring of IBD (2025), Part 2: CT debe reservarse principalmente para escenarios donde RM/US no están disponibles por exposición a radiación; oral contrast y fase enteric/portal. https://academic.oup.com/ecco-jcc/article/19/7/jjaf107/8220327

#### Uro-TAC

1. ACR — Appropriateness Criteria, Hematuria: selección de CT urográfica según riesgo y escenario clínico; no toda microhematuria requiere CTU. https://acsearch.acr.org/docs/69490/narrative
2. European Association of Urology — Upper Tract Urothelial Carcinoma, Diagnosis: CT urography como técnica de mayor exactitud y uso de fases excretoras para urotelio. https://uroweb.org/guidelines/upper-urinary-tract-urothelial-cell-carcinoma/chapter/diagnosis
3. American Urological Association — Diagnosis and Management of Non-Metastatic UTUC: imagen contrastada del tracto superior con imágenes retardadas del sistema colector/uréter. https://www.auanet.org/documents/Guidelines/PDF/UTUC%202023/UTUC%20Unabridged%20FINAL%2011-07-23.pdf
4. RadiologyInfo/ACR-RSNA — Urography: indicaciones de CTU/MRU para hematuria, cálculos y tumores del tracto urinario. https://www.radiologyinfo.org/en/info/urography

#### Pelvis

1. ACR — Appropriateness Criteria, Major Blunt Trauma: CT abdomen-pelvis con contraste y CT-cistografía en escenarios seleccionados de trauma genitourinario. https://acsearch.acr.org/docs/3102405/Narrative
2. ACR — Appropriateness Criteria, Female Chronic Pelvic Pain: CT con contraste en situaciones seleccionadas cuando la ecografía no resuelve la pregunta. https://acsearch.acr.org/docs/3102399/Narrative
3. ACR — Appropriateness Criteria, Pelvic Pain in the Reproductive Age Group: selección de ecografía, CT y RM según etiología probable y resultado de la ecografía. https://acsearch.acr.org/docs/69503/narrative

**Nota de alcance:** quedan pendientes CT de cuello, CBCT dental/ATM, mediastino, pared torácica, angiografía de aorta/vasos, extremidades y otros protocolos.


## Tanda 8 — Cuello: partes blandas y protocolo vascular separado (CT)

**Resultado:** 1 plantilla revisada; una plantilla paraguas adicional fue desactivada.

| ID | Plantilla tras la revisión | Resultado |
|---|---|---|
| `619a4de5-eac0-4674-8049-41e6819f102a` | TAC de cuello con contraste IV (masa/infección) | Se limita a partes blandas, masas, adenopatías e infección; se eliminan fases simples + contrastadas de rutina y recomendaciones automáticas de drenaje/antibióticos/biopsia. |
| `1d9f766d-8a64-4ff8-a291-91d8cb4b759a` | Plantilla paraguas de cuello | Desactivada: mezclaba CT de partes blandas con angio-TAC carotídea/vertebral. El protocolo vascular se mantiene separado en las plantillas CTA dedicadas. No se considera validada. |

### Fuentes externas contrastadas

1. ACR — Appropriateness Criteria, Neck Mass/Adenopathy: CT de cuello con contraste suele ser apropiada para masa cervical no pulsátil; CTA se reserva para sospecha vascular. https://acsearch.acr.org/docs/69504/Narrative/
2. American Academy of Otolaryngology–Head and Neck Surgery — Clinical Practice Guideline: Evaluation of the Neck Mass in Adults: CT/MR con contraste ante masa de riesgo; evita CT simple + contrastada de rutina por radiación duplicada. https://journals.sagepub.com/doi/full/10.1177/0194599817722550
3. RadiologyInfo/ACR-RSNA — Neck Mass/Adenopathy: selección de CT, RM y ecografía según localización y sospecha. https://www.radiologyinfo.org/en/info/acs-neck-mass-adenopathy
4. ACR — Appropriateness Criteria, Cerebrovascular Diseases–Stroke and Stroke-Related Conditions: CTA de cuello en TIA/ictus y escenarios vasculares seleccionados. https://acsearch.acr.org/docs/3149012/Narrative
5. ESVS — 2023 Clinical Practice Guidelines on Atherosclerotic Carotid and Vertebral Artery Disease: método NASCET para cuantificar estenosis carotídea y evitar equivalencias entre sistemas. https://www.ejves.com/article/S1078-5884(22)00237-4/pdf

**Nota de alcance:** la CTA de troncos supraaórticos, carótidas, vertebrales y arco aórtico aún debe auditarse como plantilla vascular independiente.


## Tanda 9 — Angio-TAC vascular por territorio (CT)

**Resultado:** 8 protocolos vasculares revisados y dos plantillas paraguas desactivadas.

| ID | Plantilla tras la revisión | Resultado |
|---|---|---|
| `5c095ef1-59a4-4d2b-8b91-38ef4571b114` | Angio-TAC aortoilíaca/femoropoplítea | Se limita al territorio anatómico indicado y a la cobertura efectivamente adquirida; se eliminan prescripciones de estatina/antiagregante/revascularización. |
| `dd8a2d08-82af-41cc-9a20-1613700bea82` | Angio-TAC de aorta abdominal/EVAR | Se corrige medición perpendicular al eje central, se distingue aneurisma/disección/rotura y se exige fase tardía cuando se evalúa endofuga; se elimina Crawford para aneurisma abdominal aislado. |
| `98e0af4b-721c-4a43-8275-c1b054547599` | Angio-TAC de aorta torácica | Se añade medición segmentaria con sincronización ECG para raíz/ascendente y se retiran diámetros «normales» universales y recomendaciones quirúrgicas automáticas. |
| `e0414a93-5dfb-46ee-ab68-be7dff2f671e` | Angio-TAC de arco y troncos supraaórticos | Se exige método NASCET para estenosis carotídea cuando proceda; se elimina indicación automática de endarterectomía/stent por porcentaje aislado. |
| `212c4a66-08c3-4d3f-8e4a-e8cfc9aeb114` | Angio-TAC cerebral | Se separa CTA arterial de venografía; no se afirma permeabilidad de senos durales ni se prescribe embolización/trombectomía o intervalos por tamaño aislado. |
| `c3dd6123-8fe4-4c65-b5b0-de9bfd9e78a7` | Angio-TAC pulmonar (CTPA) | Se eliminan parámetros fijos universales; se informa por nivel arterial, calidad y signos de sobrecarga derecha, sin prescribir anticoagulación/trombólisis. |
| `2c4c884b-8d07-4f34-9935-7fa7b198eb9a` | Angio-TAC ilíaca/pélvica | Se delimita cobertura y se describen lesiones por vaso/lado; se eliminan tratamientos y seguimiento automáticos. |
| `9c0f877a-9b6c-440e-8889-319f6777ac59` | Angio-TAC mesentérica | Se restringe a isquemia mesentérica; se elimina mezcla con arterias renales/suprarrenales y se especifican fases arterial/portal sin contraste oral rutinario. |
| `61ef82e9-8245-4c61-bee1-54326a1cba8f` | Plantilla paraguas vascular multiterritorial | Desactivada: mezclaba aorta, ramas viscerales, ilíacas y runoff. |
| `6fd9dbce-7ffe-44d2-bc12-cd00af519292` | Plantilla paraguas arterial/venosa multiterritorial | Desactivada: combinaba territorios y fases incompatibles. |

### Fuentes externas contrastadas

#### Aorta torácica y abdominal

1. ACR — Appropriateness Criteria, Thoracic Aortic Aneurysm or Dissection–Treatment Planning and Follow-Up (2024): selección de CTA/MRA y seguimiento según reparación, síntomas y anatomía. https://acsearch.acr.org/docs/3099659/Narrative/
2. ACC/AHA — 2022 Guideline for the Diagnosis and Management of Aortic Disease: medición por CT/MR, sincronización ECG de raíz/ascendente y vigilancia individualizada por diámetro, crecimiento y etiología. https://www.ahajournals.org/doi/10.1161/CIR.0000000000001106
3. ESVS — 2024 Clinical Practice Guidelines on the Management of Abdominal Aorto-Iliac Artery Aneurysms: seguimiento post-EVAR por riesgo, sellado y endofuga. https://cprv.fr/aneurism-esvs-2024.pdf
4. Society for Vascular Surgery — AAA Practice Guidelines: seguimiento por imagen y evaluación de endofuga después de EVAR. https://www.vascularsociety.gr/wp-content/uploads/2017/12/2018-SVS-guidelines.pdf

#### Carótidas y vasos supraaórticos

1. ACR — Appropriateness Criteria, Cerebrovascular Diseases–Stroke and Stroke-Related Conditions: CTA/MRA de cabeza/cuello según TIA, ictus o sospecha de disección. https://acsearch.acr.org/docs/3149012/Narrative/
2. ESVS — 2023 Clinical Practice Guidelines on Atherosclerotic Carotid and Vertebral Artery Disease: adopción del método NASCET y diferencias con ECST. https://www.ejves.com/article/S1078-5884(22)00237-4/pdf
3. Radiology Partners — Stroke Head & Neck CTA Interpretation Reporting Pearls: documentación de oclusiones y medición NASCET. https://www.radpartners.com/wp-content/uploads/2023/08/2023-08-Neuroradiology-Stroke-Clinical-Pathway.pdf

#### Arterias pulmonares / TEP

1. ACR — Appropriateness Criteria, Suspected Pulmonary Embolism: CTPA solo en escenarios de probabilidad clínica/D-dímero apropiados; diferencia CTA pulmonar de CT torácica convencional. https://acsearch.acr.org/docs/69404/Narrative/
2. ESC/ERS — 2019 Guidelines for the Diagnosis and Management of Acute Pulmonary Embolism: CTPA, relación VD/VI y signos de sobrecarga derecha; la imagen no sustituye la estratificación clínica. https://academic.oup.com/eurheartj/article/41/4/543/5556136
3. RadiologyInfo/ACR-RSNA — Suspected Pulmonary Embolism: algoritmo diagnóstico y selección de CTPA frente a V/Q según contexto. https://www.radiologyinfo.org/en/info/acs-suspected-pe

#### Enfermedad arterial periférica y runoff

1. ACR — Appropriateness Criteria, Lower Extremity Arterial Claudication–Imaging Assessment for Revascularization: CTA abdomen/pelvis con runoff como una opción de imagen anatómica; alternativas Doppler/MRA. https://acsearch.acr.org/docs/69411/Narrative/
2. ACR — Appropriateness Criteria, Lower Extremity Arterial Disease: utilidad de CTA para estenosis/oclusión y planificación anatómica. https://acsearch.acr.org/docs/69411/Narrative/
3. ESVS — Clinical Practice Guidelines on the Management of Atherosclerotic Carotid and Vertebral Artery Disease: marco vascular para evaluación arterial y mediciones de estenosis; las decisiones terapéuticas no se derivan solo del porcentaje de CTA. https://www.ejves.com/article/S1078-5884(22)00237-4/pdf

#### Isquemia mesentérica

1. ACR — Appropriateness Criteria, Imaging of Mesenteric Ischemia: CTA abdomen/pelvis con contraste como prueba inicial apropiada en sospecha aguda y crónica. https://acsearch.acr.org/docs/70909/Narrative/
2. World Society of Emergency Surgery — Acute Mesenteric Ischemia: Updated Guidelines (2022): CTA urgente, fases arterial y venosa, MPR y ausencia de contraste oral rutinario. https://wjes.biomedcentral.com/articles/10.1186/s13017-022-00443-x
3. ACR — Appropriateness Criteria, Major Blunt Trauma: distingue CTA de abdomen/pelvis frente a CT venosa rutinaria según sospecha vascular/traumática. https://acsearch.acr.org/docs/3102405/Narrative/

**Nota de alcance:** siguen pendientes otros protocolos CT de extremidades, mediastino, pared torácica y CBCT, además de los registros CT inactivos que aún requieren decidir si deben conservarse o sustituirse.


## Tanda 10 — Extremidades, CBCT dental/ATM, mediastino y pared torácica (CT)

**Resultado:** 7 definiciones revisadas. Se añadieron tres protocolos CBCT separados y se retiraron dos plantillas paraguas.

| ID | Plantilla tras la revisión | Resultado |
|---|---|---|
| `c7b627cb-ef1a-444a-a263-c77d642c49c1` | TAC de extremidad/articulación por trauma | Se limita a fractura/luxación y planificación ósea; RM/US se reservan para tejidos blandos. |
| `ae3bbcc1-ec01-4775-a696-892037160dd9` | TAC articular preoperatoria/evaluación de prótesis | Se centra en stock óseo, componentes, osteólisis y artefactos; se eliminan Kellgren-Lawrence como clasificación CT y controles/tratamientos automáticos. |
| `c6b2a1d4-5e7f-4a8b-9c0d-1e2f3a4b5c6d` | CBCT dentoalveolar (implantología/endodoncia) | Nueva plantilla: FOV mínimo, parámetros específicos del equipo, medidas dentoalveolares y relación con estructuras de riesgo; no declara automáticamente «apto para implante». |
| `d7c3b2e5-6f80-4b9c-a1d2-2f3a4b5c6d7e` | CBCT de senos maxilares/piso nasal (planificación dentoalveolar) | Nueva plantilla: limitada a anatomía ósea y relación dento-sinusal; no se usa como sustituto de CT convencional para sinusitis, masas o complicaciones. |
| `e8d4c3f6-7a91-4cad-b2e3-3a4b5c6d7e8f` | CBCT de ATM | Nueva plantilla: evaluación ósea; se aclara que disco y tejidos blandos requieren RM. |
| `41744b66-d5f1-4152-a7b0-2b18bcdcf5a8` | TAC de mediastino (masa/adenopatías) | Se elimina simple + contraste de rutina; se ordena por compartimento y se evita inferir histología o indicar biopsia/PET automáticamente. |
| `cae16721-e990-4cd9-9c44-996634bbf8aa` | TAC de pared torácica/malla/quirúrgico | Se adapta contraste y reconstrucción a la pregunta (fractura/hardware vs colección) y se eliminan recomendaciones terapéuticas automáticas. |
| `65115462-0ad4-486b-a03a-f1f8ff61ee3c` | Plantilla articular multirregional | Desactivada: agrupaba múltiples articulaciones, tomografía lineal y reconstrucciones 3D en un solo protocolo. |
| `bc2c0e00-d516-41fc-b6d8-87d5b9356afb` | CBCT multirregional dental/maxilofacial/ATM | Desactivada: mezclaba implantología, senos y ATM; se sustituyó por tres protocolos independientes. |

### Fuentes externas contrastadas

#### Extremidad y prótesis

1. ACR — Appropriateness Criteria, Acute Shoulder Pain (2024 update): CT sin contraste para caracterización ósea de fracturas complejas/ocultas; MRI para tejidos blandos. https://acsearch.acr.org/docs/69433/Narrative/
2. ACR — Appropriateness Criteria, Imaging After Total Hip Arthroplasty: CT sin contraste en escenarios seleccionados de fractura periprotésica, osteólisis o planificación, no como seguimiento rutinario asintomático. https://acsearch.acr.org/docs/3094200/Narrative/
3. ACR — Appropriateness Criteria, Imaging After Total Knee Arthroplasty: radiografía inicial; CT sin contraste en sospecha de fractura periprotésica o complicación ósea seleccionada. https://acsearch.acr.org/docs/69430/Narrative/
4. RadiologyInfo/ACR-RSNA — Imaging After Total Knee Arthroplasty: selección de CT, MRI y radiografía según complicación. https://www.radiologyinfo.org/en/info/acs-imaging-total-knee-arthroplasty

#### CBCT dental, endodoncia y ATM

1. AAOMR — Position Statement on Selection Criteria for Dental Implantology with Emphasis on CBCT: CBCT para evaluación transversal preimplantológica, FOV mínimo y evitar CBCT rutinario en implantes asintomáticos. https://aaomr.org/common/Uploaded%20files/Position%20Papers/aaomr_implants_position_paper.pdf
2. AAE/AAOMR — Joint Position Statement: Use of Cone-Beam Computed Tomography in Endodontics, 2025 Update: CBCT solo si la pregunta no puede resolverse con radiografía 2D de menor dosis; FOV y voxel según tarea. https://www.oooojournal.net/article/S2212-4403(25)01213-1/fulltext
3. European Commission — Radiation Protection 172: Cone Beam CT for Dental and Maxillofacial Radiology: justificación, optimización, FOV y protección radiológica. https://www.nvdmfr.nl/bestanden/european-guidelines-on-cbct-radiation-protection-172.pdf
4. American College of Prosthodontists — Position Statement on Diagnostic Imaging in Implant Dentistry: CBCT para evaluación preoperatoria selectiva, no como cribado inicial ni seguimiento rutinario asintomático. https://www.prosthodontics.org/about-acp/position-statement-diagnostic-imaging-treatment-planning-surgical-prosthodontic-aspects-implant-dentistry/
5. ADA/AAOMR — Patient Selection for Dental Radiography and CBCT (2025/2026): CBCT de ATM para componentes óseos; RM para disco y patología de tejidos blandos. https://www.sciencedirect.com/science/article/pii/S2212440325013252
6. ITI — Consensus Statement: Accuracy of Linear Measurements on CBCT for Presurgical Implant Planning: selección de voxel/FOV y márgenes de seguridad; evitar sobredimensionar resolución/dosis. https://network.iti.org/academy/consensus-database/consensus-statement/-/consensus/accuracy-of-linear-measurements-on-cbct-images-related-to-presurgical-implant-treatment-planning/1819

#### Mediastino

1. ACR — Appropriateness Criteria, Imaging of Mediastinal Masses: CT con o sin contraste o RM según pregunta; CT sin y con contraste no suele ser apropiada de rutina. https://acsearch.acr.org/docs/3157912/Narrative/
2. ACR/RSNA — RadiologyInfo, Mediastinal Masses: selección de CT/RM y evaluación de masas por compartimento. https://www.radiologyinfo.org/en/info/acs-mediastinal-mass
3. RSNA — Imaging of Mediastinal Masses: compartimentos, características de atenuación y rol de CT/RM en caracterización. https://pubs.rsna.org/doi/10.1148/rg.2021200127

#### Pared torácica y reconstrucción

1. American College of Surgeons — TQIP Best Practices Guidelines: Chest Wall Injury (2025): seguimiento de fracturas/hardware y uso de CT con reconstrucción 3D cuando persisten síntomas o se evalúa consolidación. https://www.facs.org/media/qdgliayt/2025_tr_bestpracticesguidelines_chest-wall.pdf
2. ACR — Practice Parameter for the Performance of Thoracic CT: cobertura y técnica de CT torácica según pregunta clínica. https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=13
3. Radiology Clinics / RSNA — Imaging of Chest Wall Trauma and Reconstruction: evaluación de fracturas, fijación, mallas y complicaciones posquirúrgicas. https://pubs.rsna.org/doi/10.1148/rg.2021200122

**Nota de alcance:** con esta tanda queda revisado el grupo CT activo. Los 10 registros CT inactivos deben conservarse solo como historial/paraguas; no se presentan como protocolos clínicamente validados.


## Tanda 11 — Radiografía dental intraoral y panorámica (DX)

**Resultado:** 5/5 plantillas DX revisadas y separadas por indicación.

| ID | Plantilla tras la revisión | Resultado |
|---|---|---|
| `252520e0-810c-4b2e-913c-8b553252751b` | Ortopantomografía general | Se eliminan parámetros universales de kVp/mA/tiempo; se limita la interpretación a estructuras visibles y se evita diagnosticar sinusitis/ATM por panorámica. |
| `5ddfaa18-bd4b-43c9-9f15-b9a73e43ffd9` | Ortopantomografía para dentición mixta/erupción | Se separa de panorámica general; se retira la asignación de clase esquelética I/II/III, que no se determina con panorámica. |
| `a318c600-0c80-422b-a85c-b1baee8ab841` | Periapical diagnóstica de pieza sintomática | Se centra en una pieza/región y hallazgos visibles; no diagnostica vitalidad pulpar ni absceso por imagen aislada. |
| `d99b501b-6241-453f-9736-bf059f314ede` | Periapical de control endodóntico | Se exige comparación con estudio basal y evolución temporal; se elimina CBCT de rutina y profilaxis antibiótica automática. |
| `9a5a150a-9df7-431f-aa7f-80d19dacefed` | Bitewing para caries/cresta alveolar | Se limita a superficies proximales y hueso crestal; la frecuencia depende del riesgo de caries y no de un intervalo universal. |

### Fuentes externas contrastadas

1. FDA — The Selection of Patients for Dental Radiographic Examinations: selección según historia, examen clínico, etapa dentaria y riesgo; intervalos de bitewing individualizados. https://www.fda.gov/radiation-emitting-products/medical-x-ray-imaging/selection-patients-dental-radiographic-examinations
2. ADA/AAOMR — Patient Selection for Dental Radiography and Cone-Beam CT (2026): examen clínico previo, selección individual de periapical, bitewing, panorámica y CBCT; evitar screening radiográfico rutinario. https://www.sciencedirect.com/science/article/pii/S2212440325013252
3. American Dental Association — X-Rays/Radiographs: recomendaciones actualizadas de selección y protección radiológica para imagen dental 2D/3D. https://www.ada.org/resources/ada-library/oral-health-topics/x-rays-radiographs
4. European Society of Endodontology — S3 Clinical Practice Guideline on Treatment of Pulpal and Apical Disease: periapical con técnica de paralelismo, correlación clínica y seguimiento de curación endodóntica. https://onlinelibrary.wiley.com/doi/full/10.1111/iej.13974
5. AAE/AAOMR — 2025 Update on CBCT in Endodontics: la radiografía periapical sigue siendo parte esencial de evaluación; CBCT limitado solo ante signos/síntomas contradictorios o pregunta compleja no resuelta. https://www.oooojournal.net/article/S2212-4403(25)01213-1/fulltext

**Nota de alcance:** esta tanda cubre DX completo. La panorámica y las intraorales no deben usarse como sustituto de CBCT/CT cuando la pregunta tridimensional lo requiera, ni CBCT para caries rutinaria.


## Tanda 12 — RM abdominal, MRCP, hígado, páncreas, riñón y suprarrenal (MR)

**Resultado:** 5 plantillas revisadas; se añadió un protocolo suprarrenal independiente y se desactivó una plantilla vascular abdominal paraguas.

| ID | Plantilla tras la revisión | Resultado |
|---|---|---|
| `c907427e-eb5f-49a6-af4a-13470ca39e1b` | Colangio-RM (MRCP) de vías biliares | Se separa del protocolo hepático/pancreático dinámico; MRCP fuertemente T2 suele bastar para litiasis/obstrucción y el contraste se añade solo si la pregunta lo requiere. |
| `5f57416d-2c33-475f-a855-a62a735ced24` | RM hepática multifásica (LI-RADS CT/MRI) | Se corrige «Primovial» y se condiciona LI-RADS a población de riesgo y técnica adecuada; se eliminan recomendaciones de trasplante/tratamiento y AFP como diagnóstico. |
| `657d1962-d0af-4d71-8eab-a8f96bfd49a9` | RM pancreática/MRCP (quistes/IPMN/ductos) | Se separa de hígado y colédoco; se elimina CPRE por diámetro aislado y vigilancia universal a 6–12 meses. |
| `17d55fff-a8a9-451e-bfc4-781fe0308f97` | RM renal (masa sólida/quística) | Se separa de suprarrenal; Bosniak v2019 se limita a masas quísticas y estudio técnicamente adecuado; se eliminan diagnósticos histológicos y cirugía automática. |
| `f4a5b6c7-d8e9-4f10-a2b3-c4d5e6f70819` | RM suprarrenal (masa/incidentaloma) | Nueva plantilla dedicada a chemical-shift; se evita considerar T2 hiperintenso o caída heterogénea de señal como diagnóstico específico y se exige correlación endocrina. |
| `5766f468-d443-4b82-8659-faeba9559d06` | RM vascular abdominal multiterritorial | Desactivada: mezclaba sistema porta, venas hepáticas, arterias renales y mesentéricas en un solo protocolo. No se considera validada. |

### Fuentes externas contrastadas

#### MRCP y vía biliar

1. ACR — Appropriateness Criteria, Jaundice: MRI con y sin gadolinio y MRCP como opción apropiada en ictericia/obstrucción sospechada; MRCP sin contraste puede ser suficiente para litiasis. https://acsearch.acr.org/docs/69497/Narrative/
2. ESGE — Endoscopic Management of Common Bile Duct Stones: recomienda EUS o MRCP para confirmar coledocolitiasis cuando US no es concluyente y la sospecha persiste. https://www.esge.com/endoscopic-management-of-common-bile-duct-stones-esge-guideline
3. ACR–SAR–SPR — Practice Parameter for MRI of the Abdomen (excluding liver): MRCP utiliza secuencias 2D/3D fuertemente T2; contraste hepatobiliar debe adquirirse después de MRCP para evitar opacificación ductal prematura. https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=87&ReleaseId=2
4. European Society of Gastrointestinal Endoscopy — Guideline on Diagnosis of Bile Duct Strictures (2024): MRI/MRCP como primera línea en estenosis biliar sospechosa. https://www.esge.com/assets/downloads/pdfs/guidelines/2024_biliary-stricture-esge-guidelines.pdf

#### RM hepática y LI-RADS

1. ACR — LI-RADS CT/MRI v2018 / Current Releases: terminología y categorías solo para pacientes en riesgo de HCC; protocolo técnico según agente y calidad. https://www.acr.org/Clinical-Resources/Clinical-Tools-and-Reference/Reporting-and-Data-Systems/LI-RADS
2. ACR–SAR–SPR — Practice Parameter for MRI of the Liver: fases dinámicas, agentes extracelulares/hepatobiliares, adquisición de fase hepatobiliar y artefactos. https://cs.acr.org/-/media/ACR/Files/Practice-Parameters/MR-Liver.pdf
3. AASLD — Practice Guidance on Prevention, Diagnosis, and Treatment of Hepatocellular Carcinoma: LI-RADS se aplica a población de riesgo; AFP aislada no diagnostica HCC; conducta LR-3/LR-4/LR-M se individualiza. https://pmc.ncbi.nlm.nih.gov/articles/PMC10663390/
4. EASL — Clinical Practice Guidelines on the Management of Hepatocellular Carcinoma (2024): LI-RADS para estandarizar adquisición, descripción e informe y criterios de diagnóstico no invasivo. https://www.journal-of-hepatology.eu/article/S0168-8278(24)02508-X/fulltext

#### RM pancreática/MRCP

1. ACR — Appropriateness Criteria, Pancreatic Cyst: MRI/MRCP sin y con contraste es generalmente apropiada para evaluación inicial de quistes incidentales; EUS complementa en hallazgos de riesgo. https://acsearch.acr.org/docs/3127236/Narrative/
2. International Evidence-Based Kyoto Guidelines for the Management of IPMN (2024): criterios de riesgo y vigilancia individualizada para IPMN, no un intervalo único para todos. https://pubmed.ncbi.nlm.nih.gov/38182527/
3. RadiologyInfo/ACR-RSNA — Pancreatic Cyst: explica elección de MRCP y cuándo considerar EUS/CT según características. https://www.radiologyinfo.org/en/info/acs-pancreatic-cyst
4. AJR Expert Panel — Secretin-Enhanced MRCP: How and Why: secuencias fuertemente T2, indicaciones seleccionadas y evaluación del conducto pancreático. https://pmc.ncbi.nlm.nih.gov/articles/PMC8068672/

#### RM renal

1. ACR — Appropriateness Criteria, Indeterminate Renal Mass: RM sin y con contraste como alternativa apropiada para masa renal indeterminada y cuando CT yodada está contraindicada. https://acsearch.acr.org/docs/69367/Narrative/
2. Bosniak et al. — Bosniak Classification of Cystic Renal Masses, Version 2019: actualización que incorpora MRI y exige realce para categorías quísticas superiores. https://pubs.rsna.org/doi/10.1148/radiol.2019182646
3. Canadian Urological Association — 2023 Guideline: Management of Cystic Renal Lesions: recomienda clasificar quistes con Bosniak v2019 y discutir casos dudosos multidisciplinariamente. https://pmc.ncbi.nlm.nih.gov/articles/PMC10263289/
4. Silverman et al. — Update on MRI of Cystic Renal Masses Including Bosniak v2019: secuencias, realce, limitaciones por movimiento y clasificación MRI. https://pmc.ncbi.nlm.nih.gov/articles/PMC8017011/

#### RM suprarrenal

1. ACR — Appropriateness Criteria, Adrenal Mass Evaluation: selección de CT/RM según tamaño, antecedentes oncológicos y características de la lesión. https://acsearch.acr.org/list/TopicNarrativePdf?topicId=30
2. European Society of Endocrinology/ENSAT — Clinical Practice Guideline on Adrenal Incidentalomas (2023): chemical-shift MRI y criterios para lesiones benignas; la caída de señal debe interpretarse en contexto. https://academic.oup.com/ejendo/article/189/1/G1/7198474
3. Canadian Urological Association/AUA — Diagnosis, Management and Follow-Up of the Incidentally Discovered Adrenal Mass: chemical-shift MRI como alternativa a washout CT en lesiones indeterminadas. https://www.auajournals.org/doi/full/10.1097/JU.0000000000003644
4. NCBI — Adrenal Incidentaloma: revisión de limitaciones de señal T2 y utilidad de chemical-shift MRI. https://www.ncbi.nlm.nih.gov/sites/books/NBK279021/

**Nota de alcance:** quedan pendientes las otras 66 definiciones MR, incluidas cerebro, columna, articulaciones, cardíaca, mama, pelvis, próstata, vascular y espectroscopía.


## Tanda 13 — RM prostática y rectal (MR)

**Resultado:** 4 plantillas revisadas y diferenciadas por indicación.

| ID | Plantilla tras la revisión | Resultado |
|---|---|---|
| `c98e4348-63e0-4360-b932-505b838aa283` | RM multiparamétrica de próstata diagnóstica (PI-RADS v2.1) | Se limita a próstata sin tratamiento radical previo; PI-RADS no se aplica tras prostatectomía/radioterapia/ablación. Se separan hallazgos anatómicos de PSA density y estadio clínico. |
| `91b5fb30-208d-430c-88ca-8ba82807d71c` | RM de próstata para biopsia dirigida (mapeo) | Se aclara que la biopsia es un procedimiento independiente; se enfatiza localización sectorial y lesión índice para fusión RM-US. |
| `3f084798-38a3-44a8-8009-1abb77f4136b` | RM de próstata en vigilancia activa (PI-RADS/PRECISE) | Se incorpora comparación longitudinal y PRECISE; se evita confundirlo con PI-RADS o decidir tratamiento solo por MRI. |
| `4bf1d297-3d74-4e36-aa08-f9c8b053c79f` | RM rectal (estadificación/restadificación) | Se actualiza al consenso ESGAR 2026: localización respecto a reflexión peritoneal/sigmoid take-off, MRF+ ≤1 mm y EMVI; se elimina categoría «MRF amenazada 1–2 mm» y se evita indicar TME/watch-and-wait automáticamente. |

### Fuentes externas contrastadas

#### RM prostática

1. ACR — PI-RADS v2.1: sistema de adquisición, interpretación y reporte para próstata sin tratamiento previo; mapa sectorial, secuencias dominantes por zona y categorías. https://www.acr.org/Clinical-Resources/Clinical-Tools-and-Reference/Reporting-and-Data-Systems/PI-RADS
2. ACR–SABI–SAR — Practice Parameter for MRI of the Prostate: criterios técnicos, requisitos de reporte y distinción de PI-RADS en pacientes tratados; recomienda usar PI-RR para recurrencia tras tratamiento radical. https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=40
3. EAU — Guidelines on Prostate Cancer, Diagnostic Evaluation: no usar MRI como screening poblacional; MRI antes de biopsia cuando está indicada y selección de biopsia dirigida/perilesional según contexto. https://uroweb.org/guidelines/prostate-cancer/chapter/diagnostic-evaluation
4. ESUR/ESR — ESR Essentials: Using the Right Scoring System in Prostate MRI: PI-RADS para glándula no tratada y PI-RR para recurrencia local tras terapia radical; DWI dominante en zona periférica y T2 en zona transicional. https://link.springer.com/article/10.1007/s00330-024-10792-7
5. PI-RADS v2.1: What Has Changed and How to Report: parámetros de DWI, T2, DCE, medición y mapa sectorial. https://pmc.ncbi.nlm.nih.gov/articles/PMC8252188/
6. EAU — Guidelines on Prostate Cancer, Active Surveillance: vigilancia integra PSA, DRE, biopsias y MRI; no basar cambio de tratamiento únicamente en MRI. https://uroweb.org/guidelines/prostate-cancer/chapter/treatment

#### RM rectal

1. ESGAR — MRI to Guide Clinical Management of Rectal Cancer: Updated Consensus Recommendations, Part I (2026): plantilla estructurada, localización, reflexión peritoneal, sigmoid take-off, MRF y EMVI. https://pmc.ncbi.nlm.nih.gov/articles/PMC13212678/
2. Society of Abdominal Radiology — Rectal Cancer Lexicon 2023: high-resolution T2, DWI/ADC, EMVI, MRF y nomenclatura actualizada. https://pmc.ncbi.nlm.nih.gov/articles/PMC10444656/
3. ESGAR Rectal Imaging Guideline Group — Structured MRI Reporting Template for Primary Staging (2026): campos y categorías de reporte actualizadas. https://pure.amsterdamumc.nl/ws/files/213154972/Mri-to-guide-clinical-management-of-rectal-cancer.pdf
4. Siemens Healthineers / ESGAR protocol resource — High Resolution Rectal Cancer Protocols: cortes T2 finos, FOV reducido y DWI para estadificación/restadificación. https://www.magnetomworld.siemens-healthineers.com/clinical-corner/protocols/body-pelvis/esgar
5. SAR — User Guide to the Rectal MR Synoptic Report: documentación de MRF, EMVI, ganglios y depósitos tumorales. https://abdominalradiology.org/wp-content/uploads/2024/05/s00261-022-03578-2-2.pdf

**Nota de alcance:** quedan pendientes 53 definiciones MR adicionales, incluyendo RM cerebral, columna, articulaciones, cardíaca, mama, pelvis ginecológica/MSK, espectroscopía, vascular, órbitas, glándulas salivales, ATM y otros protocolos.


## Tanda 14 — RM cerebral: rutina, ictus, epilepsia, EM, tumor, demencia y LCR (MR)

**Resultado:** 9 plantillas activas revisadas, una cisternografía nueva añadida y una plantilla paraguas desactivada.

| ID | Plantilla tras la revisión | Resultado |
|---|---|---|
| `036d461f-e063-4b59-9619-caf09aacc9a3` | RM cerebral simple de rutina | Se eliminan hallazgos normales precargados, afirmaciones de permeabilidad venosa y seguimientos genéricos. |
| `44c0ec85-c107-45bd-b0b4-030b11fee599` | RM cerebral con contraste (meninges/pares craneales/lesión) | Se exige secuencia pre y postcontraste y se separa de MRA/MRV; no se atribuye histología por realce. |
| `8fa79cf2-1624-4aba-84e2-4bf3b6c28d95` | RM cerebral sin y con contraste (lesión/infección/tumor) | Se limita a caracterización anatómica; perfusión/MRS y angiografía solo cuando se soliciten; se retiran biopsia/antibióticos/controles automáticos. |
| `3aaa2fdb-814a-4f75-a02c-efb7ce465870` | RM cerebral de ictus (DWI/FLAIR/SWI) | Se separa de protocolos generales; se indica que MRI avanzada no debe retrasar reperfusión y que DWI negativa no excluye todos los ictus. |
| `51c52205-3e95-4d0d-a329-d997d128b8b5` | RM cerebral de epilepsia (HARNESS-ILAE) | Se alinea con HARNESS-MRI: T1 3D, FLAIR 3D y T2 coronal oblicuo hipocampal; se evita recomendar cirugía por imagen aislada. |
| `b04a19ef-8738-423f-a416-57b2ff9d0938` | RM cerebral/médula para esclerosis múltiple | Se actualiza a consenso MAGNIMS–CMSC–NAIMS 2024 y criterios McDonald 2024; se elimina McDonald 2017 como versión vigente y controles automáticos. |
| `a82bc5f4-8882-4eab-a5e0-833ab3e4d1b1` | RM cerebral para tumor | Se limita RANO 2.0 a gliomas adultos y cuando se dispone de datos; perfusión/MRS opcionales; se retira biopsia automática al mayor rCBV. |
| `c1554187-3913-4a39-8cd6-8e7b2e15c213` | RM cerebral para demencia/atrofia | Se aclara que MRI sin contraste suele bastar inicialmente; volumetría solo con referencia validada; no diagnosticar Alzheimer por atrofia ni indicar RM anual. |
| `bb399104-2010-442b-9989-c0a3625a9996` | RM cine de flujo de LCR (fase-contraste) | Se separa de cisternografía de fuga; se exige documentar VENC/plano/software y no inferir flujo de todas las salidas con un plano acueductal. |
| `f5b6c7d8-e9f0-4a12-b3c4-d5e6f708192a` | RM cisternografía (fuga de LCR/base de cráneo) | Nueva plantilla no invasiva 3D T2; MRI negativa no excluye fuga intermitente; no se recomienda gadolinio intratecal/radionúclidos como primera línea. |
| `39bcd97c-48a1-4c93-bd1d-451bbfecbbd6` | RM cerebral multidiagnóstico | Desactivada: mezclaba epilepsia, demencia y EM en un único protocolo incompleto. |

### Fuentes externas contrastadas

#### Rutina, ictus y lesión cerebral

1. ACR — Appropriateness Criteria, Headache/Brain Tumors/Cerebrovascular Disease: selección de MRI sin y con contraste según la pregunta clínica; secuencias de difusión y vascular cuando corresponda. https://acsearch.acr.org/list
2. AHA/ASA — 2026 Guideline for the Early Management of Acute Ischemic Stroke: MRI DWI-FLAIR/PWI en escenarios seleccionados; CT/CTA suele ser más eficiente y MRI no debe retrasar reperfusión. https://www.ahajournals.org/doi/10.1161/STR.0000000000000513
3. ASNR/ACR/SNIS — Imaging Recommendations for Acute Stroke and TIA Patients: secuencias DWI/ADC, FLAIR, GRE/SWI y evaluación vascular. https://www.asnr.org/wp-content/uploads/2021/08/Acute-Stroke.pdf
4. RANO — RANO 2.0: Update to Response Assessment in Neuro-Oncology Criteria: medición y respuesta de gliomas, con comparación basal y criterios específicos; no extrapolar a todos los tumores. https://pmc.ncbi.nlm.nih.gov/articles/PMC10860967/

#### Epilepsia

1. ILAE — Recommendations for the Use of Structural MRI in the Care of Patients With Epilepsy (HARNESS-MRI): T1 3D, FLAIR 3D y T2 coronal hipocampal de alta resolución. https://www.ilae.org/files/ilaeGuideline/RecommendationsForUseOf-StructuralMRI-Bernasconi_et_al-2019-Epilepsia.pdf
2. ACR — Appropriateness Criteria, Seizures and Epilepsy: MRI cerebral sin contraste generalmente apropiada en evaluación no urgente de nueva crisis; CT en emergencia/trauma. https://acsearch.acr.org/docs/69479/Narrative/
3. NCBI — Imaging the Patient with Epilepsy or Seizures: descripción de HARNESS, indicaciones y secuencias complementarias. https://www.ncbi.nlm.nih.gov/books/NBK608615/

#### Esclerosis múltiple

1. MAGNIMS–CMSC–NAIMS — 2024 Consensus Recommendations on MRI for Diagnosis of MS: cerebro y médula, nervio óptico, susceptibilidad, protocolo estandarizado y criterios 2024. https://www.sciencedirect.com/science/article/pii/S1474442225003047
2. Lancet Neurology — Diagnosis of Multiple Sclerosis: 2024 Revisions of the McDonald Criteria (publicado 2025): cinco localizaciones anatómicas y biomarcadores de apoyo (central vein sign, PRL, kappa free light chains). https://www.sciencedirect.com/science/article/pii/S1474442225002704
3. ECTRIMS — McDonald Diagnostic Criteria: confirma que la revisión 2024 es la actualización vigente publicada en 2025. https://ectrims.eu/mcdonald-diagnostic-criteria

#### Demencia

1. ACR — Appropriateness Criteria, Dementia (2024): MRI cerebral sin contraste suele ser apropiada como estudio inicial de deterioro cognitivo; MRI con contraste solo en escenarios seleccionados. https://acsearch.acr.org/docs/3111292/Narrative
2. Alzheimer's Association — DETeCD-ADRD Clinical Practice Guideline: evaluación diagnóstica integra historia, examen, pruebas cognitivas y neuroimagen; no diagnosticar etiología por atrofia aislada. https://www.alz.org/professionals/professional-providers/deteCD-ADRD
3. RadiologyInfo/ACR-RSNA — Dementia: rol de MRI/CT y limitaciones de imagen estructural. https://www.radiologyinfo.org/en/info/acs-dementia

#### Flujo de LCR y cisternografía

1. ACR — Appropriateness Criteria, CSF Leak: MRI con 3D T2 fuertemente ponderada puede demostrar trayecto de LCR y encefalocele; CT de alta resolución complementa el defecto óseo. https://acsearch.acr.org/list/TopicNarrativePdf?topicId=160
2. Multidisciplinary Consensus Guideline for Spontaneous Intracranial Hypotension (2023): MRI de cerebro/columna como primera evaluación; CTM/DSM dinámicas para localización, gadolinio intratecal off-label no es primera/segunda línea. https://pmc.ncbi.nlm.nih.gov/articles/PMC10511987/
3. Canadian Consensus Guidelines for Spontaneous Intracranial Hypotension: MRI cerebral contrastada y secuencias 3D T2; MRI no suele localizar con precisión el punto de fuga. https://www.cambridge.org/core/journals/canadian-journal-of-neurological-sciences/article/canadian-consensus-guidelines-for-the-diagnosis-and-management-of-spontaneous-intracranial-hypotension/FBADBE741C610C17D922762189E73B28
4. Practical Neurology — Spontaneous Intracranial Hypotension: brain MRI signs, whole-spine MRI and limitations for leak localization. https://pn.bmj.com/content/early/2023/12/22/pn-2023-003986

**Nota de alcance:** siguen pendientes 62 definiciones MR adicionales (columna, articulaciones, cardíaca, mama, pelvis ginecológica, vascular, espectroscopía, órbitas y otros).


## Tanda 15 — RM de columna segmentaria, postoperatoria y neuroeje (MR)

**Resultado:** 6 plantillas activas revisadas y una plantilla paraguas desactivada.

| ID | Plantilla tras la revisión | Resultado |
|---|---|---|
| `a9e1869a-6a0d-4a0e-afdf-8aed9b9adbe6` | RM de columna postquirúrgica | Se especifica contraste pre/post solo si hay sospecha de infección/recurrencia; se retira el control universal a 6–8 semanas y el drenaje automático. |
| `cf0ff502-8a6a-4421-ab12-ba65e32dd63d` | RM de columna para mielopatía/compresión medular | Se adapta cobertura y contraste a la sospecha; DWI se añade ante posible isquemia; se eliminan recomendaciones automáticas de descompresión/PL. |
| `3500d979-8299-4d00-bbd4-cddf25566354` | RM de neuroeje completo (metástasis/compresión medular) | Se limita a sospecha de enfermedad multisegmentaria o compresión; se añade ESCC/Bilsky y SINS solo cuando se pueden aplicar; se exige comunicación urgente. |
| `52e0d7da-27c5-43b8-9ed9-395056a332ef` | RM cervical | Se separa del protocolo de columna completo; MRI sin contraste como estudio habitual de radiculopatía crónica sin banderas rojas; MRA/flexión-extensión no son rutina. |
| `64df8672-1a2c-4441-a342-42b5a4f08da2` | RM dorsal | Se limita a evaluación degenerativa/estructural por segmento; contraste solo para tumor/infección/inflamación seleccionados. |
| `c7c9ef86-891f-43f3-8bc7-16cf83ceb66a` | RM lumbar/lumbosacra | Se centra en disco, canal, recesos y forámenes; se eliminan recomendaciones de fisioterapia, infiltración, cirugía y control fijo. |
| `a8bdc8a0-5348-4e38-ace6-b64f8fcd16e1` | RM de columna multisegmentaria | Desactivada: mezclaba cervical, dorsal y lumbar; se mantienen protocolos segmentarios separados. |

### Fuentes externas contrastadas

1. ACR — Appropriateness Criteria, Cervical Pain or Cervical Radiculopathy (2024): MRI cervical sin contraste para radiculopatía crónica; no se recomienda MRI con contraste ni MRA de rutina sin banderas rojas. https://acsearch.acr.org/docs/69426/Narrative/
2. ACR — Appropriateness Criteria, Low Back Pain (2024): MRI lumbar sin contraste suele ser apropiada en síntomas persistentes/progresivos y candidatos a intervención; no se recomienda MRI de rutina en dolor agudo sin banderas rojas. https://acsearch.acr.org/docs/69483/Narrative/
3. ACR — Appropriateness Criteria, Myelopathy (2026): MRI del segmento de interés sin o con contraste según sospecha; CT-mielografía si MRI no es posible o está limitada por hardware. https://acsearch.acr.org/docs/69484/Narrative/
4. ACR — Appropriateness Criteria, Suspected Spine Infection: MRI sin y con contraste o sin contraste como alternativas apropiadas, incluso en postoperatorio; el contraste debe compararse con precontraste. https://acsearch.acr.org/docs/3148734/Narrative/
5. NICE — Spinal Metastases and Metastatic Spinal Cord Compression (NG234): MRI de columna completa con T1/STIR/T2 y axiales dirigidos ante sospecha de compresión medular metastásica, urgente según síntomas. https://www.nice.org.uk/guidance/ng234/chapter/Recommendations
6. ACR — Appropriateness Criteria, Low Back Pain / Postoperative Spine: MRI sin y con contraste puede ayudar a diferenciar fibrosis epidural de hernia recurrente y valorar infección/colección; el intervalo depende de síntomas y cirugía. https://acsearch.acr.org/docs/69483/Narrative/
7. AJNR — Imaging of Lumbar Spinal Surgery Complications: contraste, secuencias de reducción de artefacto metálico y diferenciación de tejido cicatricial frente a fragmento discal recurrente. https://www.ajnr.org/content/early/2021/05/20/ajnr.A7115
8. ACR — Appropriateness Criteria, Cervical Pain or Radiculopathy: MRI evalúa canal, forámenes y médula; CT complementa para estructuras óseas. https://acsearch.acr.org/docs/69426/Narrative/

**Nota de alcance:** quedan pendientes 47 definiciones MR adicionales; las próximas tandas abarcarán articulaciones, mama, pelvis ginecológica, cardíaca, vascular, órbitas, cuello y espectroscopía.


## Tanda 16 — RM musculoesquelética: hombro, codo, muñeca, cadera, rodilla, tobillo y ATM (MR)

**Resultado:** 7 plantillas regionales revisadas; se desactivó una plantilla articular paraguas.

| ID | Plantilla tras la revisión | Resultado |
|---|---|---|
| `9e3b1235-d09d-46e4-9794-30543d9a45e7` | RM de hombro | Se ordenan manguito, labrum, bíceps y articulación; artro-RM solo para indicaciones seleccionadas; no se prescriben cirugías/infiltraciones. |
| `506e9c61-9356-4a92-8028-69f13c9499b3` | RM de codo | Se describen tendones, ligamentos, nervio cubital y lesiones osteocondrales por región; se retiran recomendaciones automáticas. |
| `ce49695b-391b-4e0d-89d6-5700d0d99170` | RM de muñeca | Se separa evaluación estática de inestabilidad dinámica; artro-RM solo si la pregunta lo justifica. |
| `4485e17c-dbcc-4cf4-aa77-f9428ba73f7d` | RM de cadera | Se diferencia morfología FAI de síndrome clínico y se reserva artro-RM a sospecha labral seleccionada. |
| `7128d087-e578-4489-9503-2c182bfe2b6a` | RM de rodilla | Se precisa lectura de meniscos/raíces, ligamentos, cartílago y osteocondral; se evita inferir rotura por degeneración intrasustancia. |
| `e08dc2c9-200d-4794-b859-f09685cc8548` | RM de tobillo/pie | Se separan ligamentos, tendones, lesión osteocondral y fractura por estrés; contraste no es rutina. |
| `b969d09d-d5e5-42f0-bc5a-be309edcc857` | RM de ATM | Se especifican boca cerrada/abierta y posición discal; CT/CBCT para hueso y RM para disco/tejidos blandos. |
| `84fe74ff-e648-4914-8816-521b9e90f2c0` | RM articular multirregional | Desactivada: mezclaba seis articulaciones con protocolos anatómicos y FOV distintos. |

### Fuentes externas contrastadas

1. ACR — Appropriateness Criteria, Chronic Shoulder Pain: MRI sin contraste para sospecha de lesión de manguito/labrum tras radiografías; artro-RM solo en escenarios seleccionados. https://acsearch.acr.org/docs/3101482/Narrative/
2. ACR — Appropriateness Criteria, Chronic Knee Pain: MRI sin contraste después de radiografías cuando persiste sospecha de menisco/ligamento/osteocondral. https://acsearch.acr.org/docs/69432/Narrative/
3. ACR — Appropriateness Criteria, Chronic Hip Pain: MRI sin contraste o artro-RM según sospecha labral/FAI y radiografías. https://acsearch.acr.org/docs/69425/Narrative/
4. ACR — Appropriateness Criteria, Chronic Elbow Pain: MRI sin contraste en escenarios seleccionados de lesión tendinosa/ligamentosa, lesión osteocondral o fractura oculta. https://acsearch.acr.org/docs/69423/Narrative/
5. ACR — Appropriateness Criteria, Chronic Wrist Pain: MRI/arthro-MRI según sospecha TFCC o ligamentos intrínsecos tras radiografías. https://acsearch.acr.org/docs/69427/Narrative/
6. ACR — Appropriateness Criteria, Chronic Ankle Pain: MRI sin contraste para lesión osteocondral, tendones y ligamentos cuando radiografías no resuelven. https://acsearch.acr.org/docs/69422/Narrative/
7. European Society of Musculoskeletal Radiology (ESSR) — MRI Protocol Recommendations: secuencias, planos y FOV dedicados por articulación. https://www.essr.org/subcommittees/msk-radiology/
8. ACR — Appropriateness Criteria, Temporomandibular Disorders: MRI para disco/tejidos blandos y CT/CBCT para cambios óseos. https://acsearch.acr.org/docs/3171448/Narrative/
9. AAOMR/AAOP — Clinical Recommendations Regarding Use of CBCT in TMJ: CBCT para componente óseo; MRI para disco y tejidos blandos. https://aaomr.org/common/Uploaded%20files/Position%20Papers/aaomr_aaop_tmj_position_paper.pdf
10. DC/TMD — Diagnostic Criteria for Temporomandibular Disorders: diagnóstico clínico y límites de imagen para dolor/disfunción. https://www.rdc-tmdinternational.org/TMDAssessmentDiagnosis/DCTMD.aspx

**Nota de alcance:** quedan pendientes 40 definiciones MR adicionales; incluyen mama, pelvis ginecológica, cardíaca, vascular, espectroscopía, órbitas, cuello y otros.


## Tanda 17 — RM mamaria: diagnóstico, cribado, estadificación, biopsia y marcaje (MR)

**Resultado:** 5 plantillas existentes revisadas y 1 plantilla nueva de localización prequirúrgica.

| ID | Plantilla tras la revisión | Resultado |
|---|---|---|
| `0f7ff885-7506-4b77-a8ae-0671def71814` | RM mamaria bilateral diagnóstica | Se actualiza al léxico BI-RADS MRI v2025; se retiran dosis/fases universales, fecha menstrual obligatoria y diagnósticos automáticos de multifocalidad/carcinoma. |
| `a4582f70-d1f7-42a4-8f40-c3d7f7b5bc36` | RM mamaria bilateral de cribado (alto riesgo) | Se limita a riesgo elevado definido por modelo/condición de riesgo; no mezcla estadificación ni neoadyuvancia; MRI complementa, no sustituye mamografía. |
| `f55add54-2558-4bbb-9bb1-af9e01b66ef7` | RM mamaria bilateral (estadificación/respuesta neoadyuvante) | Se separa del cribado y del problema diagnóstico; se exige comparación basal y no se declara respuesta patológica completa por MRI. |
| `6f73529b-35c7-452c-b396-f690653e64ac` | RM mamaria unilateral (problema diagnóstico/seguimiento focal) | Se limita a indicaciones unilaterales concretas; se documenta la limitación de no evaluar la mama contralateral. |
| `3dcf55f7-c6ca-4920-9ecc-964cfeb2436b` | Biopsia mamaria guiada por RM (lesión MRI-only) | Se limita a lesiones BI-RADS 4/5 visibles solo en MRI tras second-look; incluye cancelación si el blanco no realza, clip y correlación radiológico-patológica. |
| `f6c7d8e9-f012-4a3b-8c5d-6e7f8091a2b3` | Marcaje prequirúrgico mamario guiado por RM | Nueva plantilla separada de biopsia; documenta blanco, dispositivo, coordenadas y verificación postprocedimiento. |

### Fuentes externas contrastadas

1. ACR — BI-RADS v2025: terminología, evaluación final y recomendaciones de manejo; en MRI se elimina «focus» y se describen hallazgos pequeños por morfología. https://www.acr.org/Clinical-Resources/Clinical-Tools-and-Reference/Reporting-and-Data-Systems/BI-RADS
2. ACR — Practice Parameter for the Performance and Interpretation of Breast MRI: bobina dedicada, protocolo dinámico, indicaciones, calidad, interpretación y correlación con biopsia. https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=123&ReleaseId=2
3. EUSOBI/ESR — ESR Essentials: Screening for Breast Cancer: General Recommendations: MRI anual en riesgo genético elevado/lifetime risk ≥20% y en radioterapia torácica joven; complemento de mamografía. https://link.springer.com/article/10.1007/s00330-024-10740-5
4. American Cancer Society — Breast Cancer Screening Recommendations: riesgo alto y límites de evidencia en riesgo intermedio; MRI se realiza junto con mamografía, no en sustitución. https://www.cancer.org/cancer/types/breast-cancer/screening-tests-and-early-detection/american-cancer-society-recommendations-for-the-early-detection-of-breast-cancer.html
5. Royal College of Radiologists — Guidance on Screening and Symptomatic Breast Imaging (2025): MRI dinámica para estadificación y respuesta neoadyuvante; clip tumoral antes de terapia y comparación basal/final. https://backoffice.rcr.ac.uk/media/043jyjqj/guidance-on-screening-and-symptomatic-breast-imaging-2025.pdf
6. ASCO — NeoSTEEP: Standardized Definitions for Efficacy End Points in Neoadjuvant Breast Cancer Clinical Trials: MRI puede evaluar respuesta, pero el protocolo debe mantenerse consistente y la respuesta patológica se determina en pieza quirúrgica. https://ascopubs.org/doi/10.1200/JCO.23.00435
7. ACR — Practice Parameter for MRI-Guided Breast Interventions: indicación en lesiones MRI-only sospechosas, técnica, muestreo, clip y correlación radiológico-patológica. https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=123&ReleaseId=2
8. Canadian Association of Radiologists — Breast Imaging and Intervention Practice Guidelines (2025): biopsia MRI-guided con vacío, clip postbiopsia, mamografía de confirmación y localización prequirúrgica cuando corresponde. https://car.ca/wp-content/uploads/2025/03/Breast-Imaging-and-Intervention-2025-EN.pdf
9. UCLA Health — MRI-Guided Breast Biopsy: secuencia práctica de targeting, vacuum-assisted biopsy, clip y mamografía postprocedimiento. https://www.uclahealth.org/departments/radiology/education/breast-imaging-teaching-resources/procedures/how-perform-mri-guided-breast-biopsy

**Nota de alcance:** quedan pendientes 35 definiciones MR adicionales, incluidas cardíaca, pelvis ginecológica/MSK, vascular, espectroscopía, órbitas, cuello, glándulas salivales y otras.


## Tanda 18 — Proyección de base de cráneo «Carrasquilla» (CR)

**Resultado:** retirada del selector activo; se conserva como registro histórico inactivo para no romper referencias de estudios previos.

| ID | Plantilla | Resultado |
|---|---|---|
| `9b1b0766-2702-4ab6-8d1b-c26e05b9ac13` | Radiografía de base de cráneo (nombre heredado «Carrasquilla») | No se encontró documentación técnica independiente que identifique «Carrasquilla» como proyección radiográfica estándar ni que defina posición, dirección/angulación del rayo, centrado o criterios de imagen. Se desactiva; no se sustituye automáticamente por Hirtz o Towne. |

La búsqueda externa sí encuentra descripciones diferenciadas de Hirtz/submentovértice y Towne, que no son intercambiables: Hirtz se describe como incidencia submentovértice con hiperextensión cervical; Towne es una incidencia AP axial/semiaxial con angulación caudal. La documentación del Hospital Profesor Jorge Cavelier describe para base de cráneo la proyección submentovértice y otras incidencias, pero no Carrasquilla.

**Fuentes externas consultadas:**
1. Clínica Universidad de Navarra — [Proyección de Hirtz](https://www.cun.es/diccionario-medico/terminos/proyeccion-hirtz): definición, técnica y diferenciación respecto de Towne.
2. Clínica Universidad de Navarra — [Proyección de Towne](https://www.cun.es/diccionario-medico/terminos/proyeccion-towne): técnica AP axial/semiaxial y anatomía evaluada.
3. E.S.E. Hospital Profesor Jorge Cavelier — [Manual de procedimientos para la toma de imágenes diagnósticas ionizantes](https://hospitalcajica.com.co/intranet/wp-content/uploads/2023/08/M-ADT-IMG-M-10-MANUAL-DE-PROCEDIMIENTOS-PARA-LA-TOMA-DE-IMAGENES-DIAGNOSTICAS-IONIZANTES.pdf): protocolo institucional de base de cráneo mediante submentovértice.
4. Revista Médica Clínica Las Condes — [Manejo del trauma facial: una guía práctica](https://www.sciencedirect.com/science/article/pii/S0716864010705034): distingue Hirtz, Towne y Waters como proyecciones diferentes.

**Decisión:** «Carrasquilla» se trata como denominación no verificable o posible error de transcripción del catálogo heredado. No hay base para afirmar que sea sinónimo de Hirtz, Towne ni otra técnica. Solo podría reactivarse si se aporta un protocolo institucional primario que describa la técnica con precisión.


## Tanda 19 — CR: plantillas paraguas que mezclaban procedimientos distintos

**Resultado:** cinco registros se desactivan en el selector. No se eliminan físicamente porque sus UUID pueden estar referenciados por informes históricos. La decisión no significa que los procedimientos individuales carezcan de respaldo: significa que no es clínicamente seguro ofrecer una sola plantilla para procedimientos con técnicas y anatomías diferentes.

| ID | Registro retirado | Motivo y resolución |
|---|---|---|
| `2b76eba3-9641-4d6a-a6a7-abd5354259b1` | Artrografía / Discografía / Fistulografía / Sialografía / Broncografía | Cinco procedimientos distintos; no comparten técnica ni criterios de informe. Hay registros específicos separados en el catálogo para varios de ellos. |
| `19e2fd3c-9a7c-42a9-8f6d-50385a6ec005` | Escaneograma / Scanograma / Survey óseo y articular | La medición de longitud/alineación y el survey esquelético tienen objetivos y coberturas diferentes. Se retira el paraguas; se mantienen los estudios específicos existentes. |
| `5e241ebf-96d6-4d4c-ae68-0e91dab8fc9a` | Galactografía / Quistografía / Mastografía / Termografía | Procedimientos diferentes; mamografía corresponde a una modalidad y protocolo propios. Se retira la mezcla. |
| `b7e689f5-f39a-4580-ad50-22a62db7cd59` | Radiografía craneofacial (cráneo, cara, mastoides, órbita, senos, Waters) | Agrupa regiones anatómicas y proyecciones distintas; se deben elegir plantillas específicas por región. |
| `5119b5a9-1b01-44ae-bca7-dee8f6974d60` | Radiografía simple (pelvis/cadera/fémur) | Agrupa regiones anatómicas distintas; ACR establece vistas mínimas diferenciadas para pelvis, cadera y fémur. |

**Fuentes externas consultadas:**
1. ACR–SPR–SSR, *Practice Parameter for the Performance of Radiography of the Extremities*, revisado en 2023: [documento oficial ACR](https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=12). La tabla de vistas mínimas distingue clavícula, articulación AC, hombro, húmero, codo, antebrazo, muñeca, mano, cadera, pelvis, fémur, rodilla, tibia-peroné, tobillo, calcáneo, pie y dedos. También establece que los protocolos deben definir posicionamiento, centrado y colimación por región anatómica.
2. UC Davis Health, *Fluoroscopy Imaging*: [lista de procedimientos fluoroscópicos](https://health.ucdavis.edu/radiology/mymri/myexam/myxray/FLUOROSCOPY/xrayfluoro.html), que identifica VCUG, UGI, esofagograma, tránsito intestinal, cistograma, enema baritado, RUG y procedimientos GU/GI como exámenes diferenciados.
3. RadiologyInfo/RSNA-ACR, *Upper GI x-ray*, revisado 2024: [descripción del estudio](https://www.radiologyinfo.org/en/info/uppergi), diferencia esofagograma de serie gastrointestinal superior y describe fluoroscopia, contraste oral y alcance anatómico.
4. International Society for Clinical Densitometry, *Official Adult Positions 2023*: [posiciones oficiales](https://iscd.org/official-positions-2023/), diferencia DXA central, VFA, TBS y dispositivos no centrales; no respalda tratar DXA y ultrasonido cuantitativo como una misma técnica.

**Límite de esta tanda:** no valida todavía cada plantilla CR activa ni sus placeholders. La auditoría continúa registro por registro. Los procedimientos intervencionistas que aparecen bajo CR se revisarán también por pertinencia de modalidad (fluoroscopia/angiografía/intervencionismo), sin asumir que la clasificación heredada sea correcta.


## Tanda 20 — Desagrupación de artrografías (CR)

**Problema detectado:** la plantilla «Artrografía (Hombro / Cadera / Rodilla / Tobillo / Muñeca)» compartía un único texto de hallazgos que mezclaba estructuras incompatibles entre articulaciones (por ejemplo, meniscos/labrum y referencias a discografía/sialografía). Esto podía inducir a seleccionar una plantilla genérica y dejar campos irrelevantes.

**Corrección aplicada:** se retiró del selector la plantilla paraguas y se añadieron cinco definiciones activas independientes, manteniendo la plantilla anterior en el catálogo para resolver informes históricos:

| ID | Nueva plantilla |
|---|---|
| `c5a1f9e2-6b37-4d18-9a42-0e71b6c3d801` | Artrografía de Hombro |
| `c5a1f9e2-6b37-4d18-9a42-0e71b6c3d802` | Artrografía de Cadera |
| `c5a1f9e2-6b37-4d18-9a42-0e71b6c3d803` | Artrografía de Rodilla |
| `c5a1f9e2-6b37-4d18-9a42-0e71b6c3d804` | Artrografía de Tobillo |
| `c5a1f9e2-6b37-4d18-9a42-0e71b6c3d805` | Artrografía de Muñeca |

Cada plantilla separa la documentación de la inyección guiada de los hallazgos de artro-TC/artro-RM cuando esa adquisición se haya realizado. Los campos específicos cambian por articulación: manguito rotador/labrum para hombro; labrum acetabular y unión cabeza-cuello para cadera; meniscos y compartimentos para rodilla; articulaciones opacificadas y superficies condrales para tobillo; CFCT y ligamentos intrínsecos para muñeca. Los placeholders indican qué estructuras describir y prohíben dar por evaluadas las que no estén incluidas en las imágenes.

**Fuentes externas contrastadas:**

1. Lungu E, Moser TP. *A practical guide for performing arthrography under fluoroscopic or ultrasound guidance*. Insights into Imaging (2015). Describe accesos y particularidades anatómicas de hombro, cadera, rodilla, tobillo y muñeca; sustenta que el procedimiento y el abordaje dependen de la articulación. https://link.springer.com/article/10.1007/s13244-015-0442-9
2. ACR/RSNA RadiologyInfo. *Direct Arthrography*. Diferencia artrografía directa e indirecta y explica la inyección intraarticular guiada, así como la posibilidad de evaluación posterior con técnicas de imagen. https://www.radiologyinfo.org/en/info/arthrog
3. European Society of Radiology, ECR 2023. *Fluoroscopic arthrography of the peripheral joints: a practical approach*. Describe la opacificación intraarticular y la variación de técnica según articulación. https://epos.myesr.org/poster/esr/ecr2023/C-11910/background

**Límite de validación:** estas fuentes respaldan la separación anatómica y los principios técnicos de la artrografía; no sustituyen el protocolo institucional ni constituyen validación de cada posible hallazgo patológico. Las plantillas se mantienen como guías editables, no como informes automáticos ni listas cerradas de diagnósticos.


## Tanda 21 — Separación de Angio-TAC renal y mesentérica (CT)

**Problema detectado:** la plantilla `Angio-TAC Mesentérica` incluía en técnica y hallazgos las arterias renales y suprarrenales, aunque el objetivo principal declarado era isquemia mesentérica. Esto mezclaba dos preguntas vasculares distintas y podía sugerir que el estudio mesentérico evaluaba de forma dedicada todos esos territorios.

**Corrección aplicada:**
- Se creó `Angio-TAC de Arterias Renales` (ID `d8a4b6c2-1f30-4e7a-9b51-6c2d8e0f4a71`) como plantilla activa independiente, con evaluación de arterias principales/accesorias, ostia, estenosis, oclusión, disección, aneurisma, variantes y perfusión renal.
- Se renombró y reescribió la plantilla mesentérica para limitarla al tronco celíaco, sus ramas y las arterias mesentéricas, con evaluación intestinal y venosa cuando las fases adquiridas lo permitan.
- Se retiraron de la plantilla mesentérica las referencias rutinarias a arterias renales y suprarrenales. No se inventó una plantilla independiente de «Angio-TAC suprarrenal»: la revisión no encontró base suficiente para convertir ese término ambiguo en un protocolo vascular estándar. Si la indicación es una lesión suprarrenal, debe seleccionarse un protocolo suprarrenal/abdominal específico, no asumir una angiografía suprarrenal.

**Fuentes externas contrastadas:**

1. ACR Appropriateness Criteria — *Imaging of Mesenteric Ischemia*. CTA abdomen/pelvis con contraste IV es usualmente apropiada en sospecha de isquemia mesentérica aguda y crónica; describe fases arteriales/venosas, reconstrucciones y hallazgos intestinales/vasculares. https://acsearch.acr.org/docs/70909/Narrative/
2. ACR Appropriateness Criteria — *Renovascular Hypertension* (revisión 2026). CTA abdominal con contraste IV es una opción usualmente apropiada en adultos con sospecha de hipertensión renovascular y función renal normal; la selección cambia con función renal y escenario clínico. https://acsearch.acr.org/docs/69374/Narrative/
3. ACR AC Portal — *Imaging of Mesenteric Ischemia*. Resume escenarios clínicos y adecuación de CTA/MRA/Doppler. https://gravitas.acr.org/ACPortal/GetDataForOneTopic?topicId=178

**Límite de validación:** las recomendaciones ACR apoyan la separación por territorio e indicación, pero no prescriben una única técnica universal. La plantilla exige registrar fases/cobertura realmente adquiridas y no atribuir al estudio territorios no evaluados.


## Tanda 22 — Medicina Nuclear: separación de estudios gastrointestinales y renales (NM)

**Problema detectado:** dos plantillas GI agrupaban vaciamiento gástrico, tránsito intestinal, reflujo, sangrado digestivo y Meckel en un solo informe. La plantilla renal mezclaba renograma dinámico MAG3/DTPA, prueba con captopril y gammagrafía cortical DMSA. Además, los placeholders incluían parámetros y conclusiones de varios procedimientos a la vez.

**Corrección aplicada:** se retiraron cuatro registros combinados del selector y se añadieron cinco protocolos independientes:

| ID | Plantilla nueva | Pregunta principal |
|---|---|---|
| `e21a6a10-9c3d-4a5b-8f21-001000000001` | Gammagrafía de Vaciamiento Gástrico | Retención gástrica según comida y protocolo estandarizados. |
| `e21a6a10-9c3d-4a5b-8f21-001000000002` | Gammagrafía para Divertículo de Meckel | Detección de mucosa gástrica ectópica funcionante con pertecnetato. |
| `e21a6a10-9c3d-4a5b-8f21-001000000003` | Gammagrafía de Sangrado Digestivo | Localización de sangrado activo/intermitente con eritrocitos marcados. |
| `e21a6a10-9c3d-4a5b-8f21-001000000004` | Renograma Dinámico (MAG3 / DTPA) | Perfusión, captación y drenaje renal; diurético/captopril solo si se administraron. |
| `e21a6a10-9c3d-4a5b-8f21-001000000005` | Gammagrafía Renal Cortical (DMSA) | Morfología cortical y función diferencial; no evalúa drenaje. |

Las plantillas nuevas no presuponen que todos los protocolos incluyan furosemida, captopril, SPECT/CT o una fase concreta. Exigen registrar el radiofármaco, preparación y adquisición realmente utilizados. Se eliminaron recomendaciones terapéuticas automáticas y umbrales universales no justificados por el protocolo.

**Fuentes externas contrastadas:**

1. SNMMI, *Gastrointestinal Bleeding Scintigraphy 2.0*: procedimiento específico con eritrocitos marcados y monitorización prolongada; distinto de la gammagrafía de Meckel. https://snmmi.org/Web/Clinical-Practice/Procedure-Standards/Standards/Gastrointestinal-Bleeding-Scintigraphy-2-0.aspx
2. SNMMI, *Meckel Diverticulum Scintigraphy 2.0*: Tc-99m pertecnetato para localizar mucosa gástrica ectópica funcionante; indica que el sangrado activo se estudia con eritrocitos marcados. https://snmmi.org/Web/Web/Clinical-Practice/Procedure-Standards/Standards/Meckel-Diverticulum-Scintigraphy-2.0.aspx
3. ACR–ACNM–SNMMI–SPR, *Practice Parameter for the Performance of Gastrointestinal Tract, Hepatic, and Splenic Scintigraphy*: describe la comida radiomarcada y adquisición seriada hasta 4 horas para vaciamiento gástrico, con referencias dependientes de la comida/protocolo. https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=80&ReleaseId=2
4. SNMMI/EANM, *Practice Guideline for Diuretic Renal Scintigraphy in Adults With Suspected Upper Urinary Tract Obstruction*: procedimiento dinámico para perfusión y drenaje; advierte que ningún parámetro aislado determina por sí solo obstrucción. https://pmc.ncbi.nlm.nih.gov/articles/PMC6020824/
5. SNMMI/EANM, *Meckel Diverticulum Scintigraphy 2.0* (PDF de guía): confirma la indicación y la distinción frente a sangrado activo. https://snmmi.org/common/Uploaded%20files/Web/Clinical%20Practice/Procedure%20Standards/2014/SNMMI%20and%20EANM%20Practice%20Guideline%20for%20Meckel%20Diverticulum%20Scintigraphy%202.0.pdf

**Límite de validación:** estas fuentes respaldan la separación de los procedimientos y sus objetivos, pero no establecen una receta universal de actividad, dosis, tiempos ni valores normales para todos los equipos y pacientes. Los parámetros se dejan condicionados al protocolo local validado. La gammagrafía cortical DMSA queda separada del renograma dinámico; la revisión de este lote no certifica todavía todos los protocolos renales existentes.


## Tanda 23 — Desagrupación de RM cardíaca, pelvis ginecológica y Doppler visceral (MR / US)

**RM cardíaca (MR):** se retiraron del selector tres plantillas paraguas que mezclaban viabilidad, perfusión de estrés, miocardiopatías, valvulopatías, pericardio y cardiopatías congénitas. Se añadieron cinco informes con objetivos delimitados:
- RM cardíaca de cardiopatía isquémica y viabilidad.
- RM cardíaca de perfusión miocárdica de estrés.
- RM cardíaca de miocarditis e inflamación miocárdica.
- RM cardíaca de miocardiopatías (fenotipo y caracterización tisular).
- RM cardíaca de cardiopatía congénita y cuantificación de flujos.

Los placeholders distinguen LGE/transmuralidad, perfusión de primer paso, criterios tisulares T1/T2, función/volúmenes y flujos/Qp:Qs. No se presupone que una adquisición se haya realizado si no consta en técnica.

**RM pélvica (MR):** se retiró la plantilla multiorgánica que agrupaba ginecología, recto y próstata, pues ya existen protocolos independientes para pelvis ginecológica, estadificación rectal, próstata y pelvis urológica. Se conserva como registro histórico.

**Ecografía (US):** se retiró la plantilla que mezclaba transvaginal ginecológica, embarazo temprano y cervicometría. Se añadieron plantillas independientes de ecografía transvaginal ginecológica y de embarazo temprano. También se sustituyó el agrupador de Doppler renal/suprarrenal/mesentérico por Doppler de arterias renales y Doppler mesentérico. No se creó un «Doppler suprarrenal» rutinario: la evaluación de una lesión suprarrenal no equivale a un estudio dúplex vascular renal o mesentérico.

**Fuentes externas contrastadas:**

1. SCMR, *Guidelines for reporting cardiovascular magnetic resonance examinations*. Define elementos de informe por escenario clínico y categorías anatómicas, funcionales, perfusionales y de caracterización tisular. https://www.journalofcmr.com/article/S1097-6647%2823%2901171-7/fulltext
2. SCMR, *Standardized cardiovascular magnetic resonance imaging (CMR) protocols*. Distingue módulos y protocolos para enfermedad valvular y cardiopatía congénita, con adquisición individualizada. https://www.journalofcmr.com/article/S1097-6647%2823%2901252-8/fulltext
3. AIUM/ACR/ACOG/SPR/SRU, *Practice Parameter for the Performance of Ultrasound of the Female Pelvis*, revisión 2024. Diferencia abordajes y documentación pélvica ginecológica; incluye embarazo de localización desconocida/ectópico como indicación, pero exige describir las estructuras y hallazgos realmente evaluados. https://onlinelibrary.wiley.com/doi/10.1002/jum.16556
4. NICE NG126, actualizado el 17-06-2026, diagnóstico de embarazo intrauterino viable y ectópico: recomienda ecografía transvaginal para localizar embarazo y evaluar polo fetal/actividad cardiaca cuando corresponda; distingue la vía transabdominal cuando se requiere. https://www.nice.org.uk/guidance/NG126/chapter/diagnosis-of-viable-intrauterine-pregnancy-and-of-tubal-ectopic-pregnancy
5. AIUM, *Practice Parameter for the Performance of Duplex Sonography of Native Renal Vessels* (2023). Define indicaciones y documentación de arterias renales como examen vascular específico, con corrección angular y evaluación de arterias intrarrenales. https://onlinelibrary.wiley.com/doi/10.1002/jum.16353
6. IAC, *Standards for Vascular Testing Accreditation* (2025), secciones de circulación visceral: identifica los sistemas mesentérico, hepatoportal y renal como exámenes distintos y exige documentación vascular específica. https://intersocietal.org/wp-content/uploads/2025/04/IACVascularTestingStandards2025.pdf
7. ACR Appropriateness Criteria, *Imaging of Mesenteric Ischemia*: Doppler dúplex abdominal puede utilizarse como estudio inicial en isquemia mesentérica crónica; la exploración es dependiente de ayuno, ventana y experiencia. https://acsearch.acr.org/docs/70909/Narrative/

**Límites:** los criterios de velocidades Doppler mesentéricas varían entre estudios y laboratorios; las plantillas no fijan umbrales universales ni diagnostican estenosis solo con un número. La interpretación debe utilizar criterios validados localmente y considerar respiración, ayuno, colaterales y limitaciones técnicas. Los protocolos CMR dependen de indicación y secuencias realmente adquiridas; no se deben completar criterios de Lake Louise, perfusión, LGE ni Qp/Qs si faltan las adquisiciones necesarias.


**Identificadores afectados en esta tanda (15):**
- RM cardíaca paraguas retiradas: `e924c38b-2989-4495-8c77-143b830ec709`, `4c917b58-b045-4e35-a98c-0efda9bb17d9`, `e247939b-beb8-4f81-8c2c-ccb906b49835`.
- RM pélvica paraguas retirada: `ef2a29b6-a818-4385-9fd6-70ee2848f1be`.
- Nuevas RM cardíacas: `f1a0c002-0001-4000-8000-000000000001` a `f1a0c002-0001-4000-8000-000000000007`.
- Ecografía pélvica/transvaginal paraguas retirada: `418a381f-28b8-4f77-8089-faf1fc675be8`.
- Doppler visceral paraguas retirado: `7259b488-c31a-4de2-bb9c-6c377e3733a9`.
- Nuevas ecografías: `f1a0c001-0001-4000-8000-000000000001` a `f1a0c001-0001-4000-8000-000000000004`.


## Tanda 24 — Angio-RM, espectroscopía, artro-RM y ecografía mamaria (MR / US)

### Resonancia magnética
Se retiraron del selector seis plantillas paraguas:
- Angio-RM cardiovascular que mezclaba coronarias, aorta y arterias pulmonares; además sugería excluir TEP con una técnica que no es el protocolo estándar para esa pregunta.
- Dos Angio-RM multiterritoriales que combinaban aorta, troncos supraaórticos, renales, mesentéricas, miembros y venas.
- Una Angio-RM renal/mesentérica combinada.
- Dos espectroscopías multiorgánicas duplicadas (cerebro, próstata, mama e hígado), cuyos metabolitos, localización de voxel y criterios no son intercambiables.

Se añadieron:
- `f1a0c002-0002-4000-8000-000000000001` — Angio-RM de arterias renales.
- `f1a0c002-0002-4000-8000-000000000002` — Angio-RM mesentérica.
- `f1a0c002-0002-4000-8000-000000000003` — Artro-RM de cadera, separada de RM nativa.

Se mantuvo la espectroscopía cerebral específica ya existente. No se crearon plantillas de MRS prostática, mamaria o hepática por el mero hecho de aparecer en un agrupador: requieren indicación y validación propias; la RM prostática diagnóstica debe seguir PI-RADS y no una plantilla espectroscópica genérica.

Se corrigió además la RM de mandíbula para que no incluya evaluación dinámica de ATM, que dispone de plantilla separada; y la RM nativa de cadera ya no afirma que incluye artrografía.

### Ecografía
Se retiraron del selector:
- Ecografía mamaria diagnóstica combinada con BAAF; el procedimiento de punción tiene plantilla independiente.
- Una plantilla bilateral redundante que mezclaba descriptores de densidad mamográfica con ecografía.
- Ecografía transvaginal ginecológica/obstétrica combinada, sustituida por las plantillas específicas creadas en la tanda anterior.

Se corrigió la plantilla bilateral de mama: alcance (dirigida/completa), localización, medidas, morfología, vascularidad y BI-RADS; elastografía como dato complementario, nunca como sustituto de la morfología ni como motivo aislado para cambiar la categoría. La plantilla MSK de cadera se delimitó a adultos y dejó de incluir Graf infantil, que tiene protocolos propios.

**Fuentes externas:**
1. SCMR, *Guidelines for reporting cardiovascular magnetic resonance examinations*: para cada territorio de Angio-RM se documentan dimensiones, localización de placa/estenosis y flujo solo cuando se adquirió; la guía estructura la evaluación por escenario clínico. https://pmc.ncbi.nlm.nih.gov/articles/PMC9052489/
2. SCMR, *Guidelines and protocols for cardiovascular magnetic resonance in congenital heart disease*: protocolos y elementos de informe específicos por lesión, no una plantilla multiterritorial genérica. https://www.journalofcmr.com/article/S1097-6647%2823%2900767-6/fulltext
3. ACR, *Practice Parameter for the Performance of a Diagnostic Breast Ultrasound Examination*: BI-RADS US, descripción de lesiones, mediciones, localización y correlación; la elastografía no debe anular los rasgos morfológicos. https://cs.acr.org/-/media/ACR/Files/Practice-Parameters/Breast-US.pdf
4. ACR, *Practice Parameter for the Performance of Whole-Breast Ultrasound for Screening and Staging*: distinguir exploración de screening y diagnóstica, áreas escaneadas, localización y descriptores BI-RADS. https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=61
5. ACR, BI-RADS v2025: terminología y estructura estandarizada para mamografía, ecografía y RM mamaria. https://www.acr.org/Clinical-Resources/Clinical-Tools-and-Reference/Reporting-and-Data-Systems/BI-RADS
6. ACR/SABI/SAR, *Practice Parameter for MRI of the Prostate*: PI-RADS y sector map para estudios diagnósticos prostáticos; no avala una plantilla espectroscópica multiorgánica. https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=40

**Límites:** la Angio-RM debe limitarse al territorio realmente cubierto y a las secuencias adquiridas; no es válido informar tromboembolismo pulmonar central como si fuera una Angio-TC pulmonar. La MRS no debe interpretar metabolitos de un órgano con parámetros de otro. La elastografía mamaria es complementaria y no sustituye los criterios morfológicos BI-RADS. La artro-RM de cadera presupone un procedimiento intraarticular y no debe mezclarse con RM nativa.

**UUID afectados:** `fd574132-ab3e-4fc0-a9df-57c27d82c55c`, `f9ce7a81-0351-4d16-823f-6202c2923cfa`, `700f5460-5213-4c49-88be-9113e9a80d25`, `7ed2664c-b7e1-43a7-b69b-4fdd4bd8941a`, `4843231f-b4fa-41b7-afcc-adf7ece07673`, `c33c8ed3-5a46-4b95-859b-c3837eb404c7`, `f10c7325-3fb9-4035-8797-bca34b975100`, `4485e17c-dbcc-4cf4-aa77-f9428ba73f7d`, `f1a0c002-0002-4000-8000-000000000001`, `f1a0c002-0002-4000-8000-000000000002`, `f1a0c002-0002-4000-8000-000000000003`, `1c621cb4-b070-469f-bc31-f24230bdd908`, `4f2dd023-4341-499f-bc2b-d7ffb17dc65c`, `6deb22a7-509f-4a20-bb68-496405fac28d`, `2fe10fa7-13fe-4518-afbf-6d521b0b84e9`, `3ba683fb-3c1d-4f14-b453-2d8e95d2fb03`.


## Tanda 25 — Ecografía duplicada y seguridad de contenido por defecto (US / CT)

### Desagrupación y duplicados de ecografía
Se retiraron del selector cuatro registros que no representan protocolos independientes:
- `a3d01d50-f825-40cd-bdca-d4237a4ff80d`: duplicado de ecografía abdominal completa; incluía estructuras/Doppler no necesariamente explorados y mediciones normales de ejemplo.
- `7102925a-a94f-4b48-b084-fd8ea5261a76`: duplicado de ecografía infantil Graf, con valores de ejemplo.
- `c47f3f08-2d6f-4756-88be-cc22d3c141aa`: mezclaba ecografía ginecológica con embarazo temprano; se mantienen los dos protocolos específicos.
- `670cea33-e120-4d84-8c3b-80076a0a96dd`: paraguas prenatal/fetal que mezclaba trimestre, biometría, Doppler y anomalías; se mantienen protocolos por trimestre y estudios especializados.

### Seguridad de plantillas y defaults
Se encontraron valores de ejemplo y recomendaciones clínicas directivas en placeholders de informes. Ejemplos: valores anatómicos normales escritos como si fueran hallazgos, intervalos de control fijos, umbrales genéricos para biopsia, recomendaciones de cirugía, fármacos y derivaciones que dependen de contexto clínico.

Para evitar que una plantilla induzca a copiar un hallazgo no observado o una conducta terapéutica no indicada:
- Se vació el objeto heredado `defaults` de las 71 plantillas US activas (4 tenían contenido).
- Se vació `defaults` de las 51 plantillas CT activas (48 tenían contenido, incluyendo ejemplos de normalidad y recomendaciones).
- Se sustituyó el placeholder de recomendaciones de las 71 US y 51 CT activas por una instrucción neutral: no prescribir tratamiento ni intervalos automáticos; correlacionar con indicación, hallazgos y protocolo institucional.
- Se conservaron los campos de técnica, hallazgos e impresión como estructura del informe; el placeholder no debe convertirse en texto prellenado del informe.

Esto es una medida de seguridad editorial, no una sustitución de guías clínicas ni una certificación de cada protocolo.

**Fuentes externas:**
1. ACR, *Practice Parameter for the Performance of a Diagnostic Breast Ultrasound Examination*: exige describir alcance, indicación, lesiones y mediciones, y recomienda sistemas de reporte aceptados como BI-RADS US. https://cs.acr.org/-/media/ACR/Files/Practice-Parameters/Breast-US.pdf
2. ACR, *BI-RADS v2025*: establece terminología y estructura de evaluación estandarizada; las recomendaciones dependen de categoría y contexto, no de una instrucción genérica fija. https://www.acr.org/Clinical-Resources/Clinical-Tools-and-Reference/Reporting-and-Data-Systems/BI-RADS
3. AIUM, *Practice Parameter for the Performance of Ultrasound of the Female Pelvis* (2024): distingue indicaciones y abordajes transabdominal/transvaginal, con documentación de estructuras efectivamente evaluadas. https://onlinelibrary.wiley.com/doi/10.1002/jum.16556
4. AIUM, *Practice Parameter for the Performance of the Musculoskeletal Ultrasound Examination*: el examen puede ser completo o dirigido según la pregunta clínica y estructura sintomática; las regiones articulares y maniobras dinámicas no deben asumirse como realizadas en todos los casos. https://onlinelibrary.wiley.com/doi/abs/10.1002/jum.16228
5. ACR, *Practice Parameters and Technical Standards*: marco general de consenso para protocolos y calidad; la parametrización concreta debe ajustarse a examen y centro. https://prod.acr.org/Clinical-Resources/Clinical-Tools-and-Reference/Practice-Parameters-and-Technical-Standards
6. ACR, *CT International Recognition Requirements*: identifica módulos y coberturas anatómicas CT diferenciados (cabeza/cuello, tórax, abdomen, cardíaco y pediátricos), lo que respalda no usar un único protocolo inespecífico para todos. https://accreditationsupport.acr.org/support/solutions/articles/11000132630-ct-international-recognition-requirements

**Hallazgo adicional de integración:** el cargador `backend/app/services/template_catalog.py` seguía exigiendo exactamente 416 plantillas aunque el catálogo ya había crecido a 439. Se corrigió a 439; sin esta corrección, el backend fallaría al importar/cargar el catálogo actualizado.



## Tanda 26 — CT cardíaca: score de calcio coronario y planificación TAVI/TAVR

### Hallazgos y correcciones
La plantilla **TAC de Calcio Coronario (CAC / Agatston)** mezclaba cuantificación de calcio con angio-TAC coronaria contrastada, evaluación de estenosis, función ventricular y asignación de CAD-RADS. Se corrigió para representar el estudio de calcio coronario sin contraste: score total y por vaso cuando esté disponible, distribución de calcio y limitaciones. Se especifica que el CAC no permite estimar la luz, estenosis ni placa no calcificada y que un score cero no excluye toda enfermedad coronaria.

La plantilla **Angio-TAC para Planificación de TAVI/TAVR** describía principalmente score de calcio y anatomía coronaria, omitiendo los elementos nucleares de planificación. Se corrigió para separar la adquisición ECG-sincronizada de raíz aórtica/corazón de la evaluación angiográfica aorto-ilio-femoral (habitualmente no sincronizada), e incorporar descripción del anillo (área, perímetro y diámetros), senos de Valsalva, unión sinotubular, alturas coronarias, calcificación y diámetros mínimos/tortuosidad/calcificación de accesos. Se evita recomendar tamaño de prótesis o vía de acceso automáticamente.

La cuantificación de calcio valvular sin contraste queda como componente opcional ante una pregunta clínica específica sobre gravedad de estenosis aórtica; no se presenta como requisito rutinario ni como método para medir el anillo.

**UUID corregidos:** `3525bc4e-99fc-4609-8386-9df78b4e2d2a` (CAC) y `66a8d05b-a506-4a97-b74a-b4e2bbf748d0` (TAVI/TAVR).

**Fuentes externas:**
1. SCCT, *Computed tomography imaging in the context of TAVI/TAVR: expert consensus document*. Define la adquisición ECG-sincronizada de raíz aórtica y la CTA aorto/ilio/femoral para accesos; el calcio valvular sin contraste es complementario en escenarios seleccionados y no sirve para sizing anular. https://www.journalofcardiovascularct.com/article/S1934-5925%2818%2930536-7/fulltext
2. SCCT, *Expert consensus document on CT imaging before TAVI/TAVR*, tabla de evaluación de accesos: CTA con contraste, reconstrucciones multiplanares/centerline, diámetro luminal mínimo, tortuosidad y calcificación. https://cdn.ymaws.com/scct.org/resource/resmgr/Media/News/Guidelines_TAVI_TAVR.pdf
3. SCCT, *2022 use of coronary CTA for patients presenting with acute chest pain*: el CAC no sustituye CCTA ni excluye síndrome coronario agudo/estenosis por placa no calcificada. https://www.journalofcardiovascularct.com/article/S1934592522002787/pdf

**Límite de esta tanda:** la corrección alinea los campos del informe con los elementos de adquisición e interpretación descritos por el consenso; no certifica parámetros técnicos para todos los escáneres ni sustituye el protocolo del centro o la discusión del Heart Team.


## Tanda 26 — CT torácica, coronaria, enterografía y uro-TAC

**Resultado:** cinco protocolos activos revisados individualmente y corregidos en `backend/app/data/radiology_templates/ct.json`.

| ID | Plantilla | Corrección |
|---|---|---|
| `53b6386f-6f3c-47db-ade4-6a5abae6a824` | Angio-TAC coronaria (CCTA) | Se restringe a evaluación coronaria. Se eliminan el score de calcio como si fuera parte obligatoria, la caracterización valvular/auricular extensa y los elementos TAVI. Se documentan segmentos, placa, estenosis, segmentos no evaluables y CAD-RADS cuando corresponda. |
| `af7826a3-bdcb-4386-8167-d1956bbcc918` | TAC de tórax con contraste IV | Se elimina la falsa adquisición rutinaria simple + contrastada y los parámetros universales de dosis/retardo. Se aclara que la evaluación de TEP exige protocolo de angio-TAC pulmonar y opacificación adecuados. |
| `9141f885-5762-4b37-84a4-e1e9aef25a50` | TAC de tórax oncológico | Se separa de angio-TAC pulmonar; se eliminan TEP y Deauville como elementos del informe anatómico rutinario. RECIST 1.1 queda condicionado a evaluación formal de respuesta. |
| `60b0d76f-a042-483c-96aa-90f7e269768b` | Enterografía por TAC | Se corrige el tiempo de adquisición: ACR describe inicio aproximado 45–70 min después de comenzar la ingesta, no 60–80 min después de terminarla. Se deja volumen y agente sujetos al protocolo; se refuerzan distensión, segmentos evaluables y complicaciones. |
| `658b78f9-395a-4595-a163-0a7a557fa2bd` | Uro-TAC | Se eliminan tiempos/fases obligatorios universales y la afirmación de que todo uréter quedó evaluado. Se exige registrar fases reales, opacificación por segmentos y limitaciones. |

### Fuentes externas contrastadas

1. ACR–SABI–SAR–SPR — *Practice Parameter for the Performance of CT Enterography*. Describe contraste oral neutro, ingesta distribuida durante 30–60 min y adquisición generalmente 45–70 min después de iniciar la ingesta (con ajustes según anatomía). https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=75&ReleaseId=2
2. SCCT — *Interpretation and Reporting of Coronary CT Angiography (2026 update)*. Establece componentes de reporte CCTA, calidad, datos de adquisición, evaluación coronaria estructurada y uso de CAD-RADS 2.0. https://www.journalofcardiovascularct.com/article/S1934-5925%2826%2900480-6/fulltext
3. SCCT — *Guidelines and Scientific Documents*. Identifica documentos distintos para CCTA, calcium scoring y evaluación cardíaca estructural; apoya no fusionar sus objetivos en una sola plantilla. https://scct.org/page/Guidelines
4. ACR — *Clinical Image Testing: CT (Revised 2026)*. Los protocolos deben reflejar indicación, cobertura, fase/retardo de contraste, sincronización ECG y parámetros/reconstrucciones del centro; no establece un único protocolo universal. https://accreditationsupport.acr.org/support/solutions/articles/11000049635-clinical-image-testing-ct-revised-7-29-2026-
5. ACR — *Manual on Contrast Media*, apartado de contraste enteral neutro. Explica su función para distensión luminal y evaluación del realce mural en enterografía. https://cs.acr.org/-/media/ACR/Files/Clinical-Resources/Contrast_Media.pdf

**Alcance pendiente:** esta tanda no valida el resto de plantillas CT ni equivale a una auditoría completa de la modalidad. Continúa pendiente revisar los protocolos vasculares, neuro-CT, musculoesqueléticos, colonografía y las plantillas obstétricas/vasculares de US. Las referencias de consenso no sustituyen la revisión de cada plantilla y del protocolo local.


## Tanda 27 — HRCT pulmonar y protocolos CT vasculares

**Resultado:** siete plantillas activas corregidas individualmente. Se corrigieron errores de contenido y se retiraron afirmaciones que podían sobreinterpretar lo que una adquisición CT permite concluir.

### Correcciones
- **HRCT pulmonar / EPID / pequeña vía aérea** (`007085d3-2add-451e-b107-53f2939a2814`): la plantilla estaba escrita como seguimiento de nódulo pulmonar. Se reemplazó por evaluación de patrón intersticial y enfermedad de pequeña vía aérea, con series inspiratorias y espiratorias/pronas solo cuando la indicación lo requiera y se hayan adquirido. Se aclara que no es plantilla de seguimiento de nódulos.
- **Angio-TAC aortoilíaca/femoropoplítea** (`5c095ef1-59a4-4d2b-8b91-38ef4571b114`): se limita la interpretación a los segmentos incluidos; runoff tibial/pedal no se presupone. Se eliminó Rutherford como clasificación derivable de CTA, porque es una clasificación clínica.
- **Angio-TAC de aorta abdominal** (`dd8a2d08-82af-41cc-9a20-1613700bea82`): se corrigió el protocolo de endoprótesis: las fases deben elegirse según la pregunta y vigilancia; una fase arterial aislada no excluye todas las endofugas. Se añadió medición ortogonal/centerline y comparación del saco. Crawford no se aplica a aneurisma abdominal aislado.
- **Angio-TAC de aorta torácica** (`98e0af4b-721c-4a43-8275-c1b054547599`): se eliminaron límites universales de normalidad de diámetro (<40/<35 mm) sin contexto; se exige medición ortogonal, registro de cobertura y extensión evaluada. Se diferencia protocolo torácico de evaluación completa de síndrome aórtico.
- **Angio-TAC de vasos supraaórticos** (`e0414a93-5dfb-46ee-ab68-be7dff2f671e`): se amplió la descripción de cobertura y se especificó medición NASCET con referencia distal; se evita concluir significación hemodinámica únicamente por CTA.
- **Angio-TAC cerebral** (`212c4a66-08c3-4d3f-8e4a-e8cfc9aeb114`): se eliminó la afirmación de que una CTA arterial excluye trombosis de senos durales (requiere CTV/MRV). ASPECTS no se asigna a partir de la CTA aislada, sino de la evaluación parenquimatosa correspondiente.
- **Angio-TAC pulmonar** (`c3dd6123-8fe4-4c65-b5b0-de9bfd9e78a7`): se eliminaron velocidad y umbral de bolo como universales; se requiere informar calidad de opacificación y segmentos diagnósticos/no evaluables. Qanadli queda opcional, no requisito.

### Fuentes externas contrastadas
1. ACR–SPR–STR, *Practice Parameter for the Performance of High-Resolution CT (HRCT) of the Lungs*. Define HRCT como estudio de enfermedad pulmonar difusa, describe inspiración completa y adquisiciones espiratorias/pronas según la indicación, no seguimiento de nódulos. https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=83&ReleaseId=2
2. ACR–ASNR–SPR, *Practice Parameter for the Performance of CTA of the Head and Neck*. Enumera indicaciones arteriales (aneurisma, ictus, estenosis, disección, vasculopatía y trauma) y exige justificar exposición y cobertura. https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=72&ReleaseId=2
3. ACR Appropriateness Criteria, *Cerebrovascular Disease*. Distingue CTA para enfermedad arterial de CTV para trombosis venosa de senos durales. https://acsearch.acr.org/docs/69478/Narrative/
4. ACR Appropriateness Criteria, *Abdominal Aortic Aneurysm or Dissection—Interventional Planning and Follow-Up, Update 2025*. Describe CTA de fase única, bifásica o trifásica según pregunta, reconstrucciones 3D/centerline y evaluación de endoprótesis. https://www.jacr.org/article/S1546-1440%2826%2900077-3/pdf
5. ACR Appropriateness Criteria, *Thoracic Aorta Interventional Planning and Follow-Up*. Describe la utilidad de fases sin contraste, arterial y tardía para evaluar endoprótesis y endofugas, según indicación. https://acsearch.acr.org/list/TopicNarrativePdf?topicId=237
6. ACR Appropriateness Criteria, *Suspected Acute Aortic Syndrome*. CTA torácica o CTA de tórax/abdomen/pelvis se selecciona según sospecha y extensión; no es correcto presuponer que una cobertura torácica aislada excluye enfermedad distal. https://acsearch.acr.org/docs/69402/narrative/
7. NASCET, *North American Symptomatic Carotid Endarterectomy Trial*. El porcentaje de estenosis carotídea se calcula comparando el diámetro mínimo luminal con el diámetro de referencia de la carótida interna distal normal. https://pubmed.ncbi.nlm.nih.gov/1852179/
8. CAD-RADS 2.0, consenso SCCT/ACC/ACR/NASCI. La clasificación incluye categoría de estenosis, carga de placa y modificadores; el estado no diagnóstico debe señalarse cuando segmentos relevantes no pueden evaluarse. https://www.jacc.org/doi/full/10.1016/j.jcmg.2022.07.002

**Límite:** no se certifican protocolos de adquisición para equipos concretos ni se fijan umbrales universales de inyección, diámetro vascular o clasificación clínica. Las plantillas solicitan que se documenten los parámetros realmente utilizados, el territorio cubierto y las limitaciones. La revisión no reemplaza validación por radiólogo responsable ni protocolos institucionales.


## Tanda 28 — Neuro-CT: perfusión cerebral y venografía intracraneal

**Resultado:** dos plantillas existentes corregidas y una plantilla oficial nueva añadida. El catálogo pasa de 439 a **440 definiciones**; las activas pasan de 364 a **365**. Las inactivas permanecen en 75.

### Correcciones y alta
- **TAC de Cráneo Perfusión (CTP) - Ictus** (`759e759d-c52a-4048-92ca-3cf1e7d5c075`): se retiraron el volumen/velocidad de contraste, duración y cobertura presentados como universales, así como el juicio automático de «favorable para reperfusión». Ahora exige registrar cobertura, muestreo, software/versión, mapas, umbrales y limitaciones reales. ASPECTS se informa en la TAC simple, no como resultado de CTP. CTA y NCCT se consignan por separado si se realizaron.
- **TAC de Cráneo con Contraste** (`b74a6a9a-115d-4f28-9f39-d799e1580c8b`): se eliminó la afirmación de que una TAC contrastada convencional evalúa/excluye trombosis de senos durales. Se diferencia de una CTV dedicada y se eliminaron parámetros universales de inyección/retardo.
- **Nueva: Venografía-TAC intracraneal (CTV de senos venosos)** (`f1a0c003-0001-4000-8000-000000000001`): protocolo independiente para evaluación de senos durales/sistema venoso cerebral, con registro de fase venosa, cobertura, variantes anatómicas, segmentos no evaluables y complicaciones parenquimatosas. No se reutiliza una plantilla arterial ni una TAC craneal convencional.

### Fuentes externas contrastadas
1. ACR, *Cerebrovascular Disease*, variante de sospecha de trombosis de senos venosos: CTV de cabeza con contraste es una opción apropiada y la temporización debe optimizarse para estructuras venosas; una TAC craneal contrastada no ofrece la misma evaluación. https://acsearch.acr.org/docs/69478/Narrative/
2. ACR, *Practice Parameter for the Performance of CT Perfusion in Neuroradiologic Imaging* (DocId 170): los mapas y volúmenes automatizados deben interpretarse conjuntamente, considerando calidad, movimiento, datos anatómicos y conocimiento del método. https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=170&ReleaseId=2
3. *CT perfusion in acute stroke: Practical guidance for implementation in clinical practice*: los algoritmos y paquetes de posprocesamiento difieren y pueden producir volúmenes de core/hipoperfusión no directamente comparables; los umbrales deben vincularse al software validado. https://pmc.ncbi.nlm.nih.gov/articles/PMC6727131/
4. ACR, *Head Trauma*: la TAC craneal sin contraste es la adquisición inicial habitual cuando está indicada; CTA/CTV son estudios vasculares específicos según sospecha. https://acsearch.acr.org/docs/69481/Narrative/

**Alcance:** esta tanda no valida todas las plantillas neuro-CT. Continúa pendiente la revisión individual del resto del catálogo CT y, en particular, la distinción de protocolos temporales, faciales, espinales y musculoesqueléticos.


## Tanda 29 — CT musculoesquelética y columna

**Resultado:** una plantilla existente se separó por objetivo clínico en dos definiciones (planificación preoperatoria vs. complicaciones de prótesis), añadiendo una plantilla activa nueva; además se corrigió la plantilla CT de trauma espinal. El catálogo pasa de 440 a **441 definiciones**, con **366 activas** y 75 inactivas.

### Correcciones y separación
- **TAC Articular para Planificación Preoperatoria (Anatomía Ósea)** (UUID conservado: `ae3bbcc1-ec01-4775-a696-892037160dd9`): se limitó a articulación nativa y planificación ósea. Se eliminaron los hallazgos protésicos mezclados. Las mediciones deben corresponder a la articulación y método de referencia, no aplicar un único conjunto de métricas a hombro, cadera, rodilla y tobillo.
- **Nueva: TAC de Prótesis Articular (Aflojamiento / Osteólisis / Fractura Periprotésica)** (`f1a0c003-0001-4000-8000-000000000002`): plantilla distinta para prótesis ya implantadas, con valoración de componentes, alineación, líneas radiolúcidas, osteólisis, migración, fractura periprotésica y artefactos. Se aclara que el contraste IV no es rutinario para aflojamiento y que la CT no excluye infección ni evalúa todos los tejidos blandos.
- **TAC de Columna por Trauma** (`c8d53135-230d-415d-99cd-4069e4f03986`): se especificó la limitación de CT para lesión ligamentosa, medular o radicular; no se debe declarar excluida por una CT ósea. Se separa la CTA ante sospecha vascular y se indica la RM como estudio complementario pertinente ante sospecha de lesión neural/ligamentosa.

### Fuentes externas contrastadas
1. ACR, *Acute Spinal Trauma* (revisión 2024): CT sin contraste es la imagen inicial en escenarios de trauma espinal de alto riesgo; ante sospecha de lesión ligamentosa, medular o radicular, la RM del área de interés es la siguiente modalidad apropiada. https://acsearch.acr.org/docs/69359/Narrative/
2. ACR, *Acute Shoulder Pain* (revisión 2024): CT sin contraste es apropiada para caracterizar fracturas complejas o fracturas ocultas seleccionadas, mientras que la evaluación inicial depende de radiografías y contexto clínico. https://acsearch.acr.org/docs/69433/Narrative/
3. ACR, *Imaging After Shoulder Arthroplasty* (actualización 2026): CT con reducción de artefacto metálico puede caracterizar componentes, stock óseo, líneas radiolúcidas, osteólisis, migración y fracturas periprotésicas; el contraste IV no suele mejorar la evaluación del aflojamiento. https://acsearch.acr.org/list/TopicNarrativePdf?topicId=224

**Límite:** la plantilla preoperatoria solicita mediciones específicas según articulación, pero no prescribe un único método universal de planificación ni calcula automáticamente el tamaño de implantes. La revisión no certifica parámetros de adquisición de un equipo concreto.


## Tanda 30 — Medicina Nuclear: separación de protocolos funcionales

**Resultado:** se retiraron cuatro plantillas paraguas del selector (conservadas inactivas para informes históricos) y se añadieron tres protocolos oficiales independientes. El cambio neto de esta tanda es **+3 definiciones y −1 plantilla activa**.

### Plantillas desactivadas del selector
- `ead8a89e-a3b8-456c-aaeb-f334540bfc61`: mezclaba perfusión cerebral, DAT-SPECT y PET de amiloide. Son técnicas moleculares distintas; DAT-SPECT y perfusión cerebral quedan ahora separadas. PET de amiloide corresponde a PET, no a esta plantilla NM mixta.
- `d962f330-da5f-4875-b045-64e925d59345` y `3a2f4e32-2b7f-4621-8a80-f2ce7b3b4162`: mezclaban gammagrafía tiroidea y paratiroidea; la gammagrafía tiroidea ya tiene plantilla propia y se añadió una plantilla paratiroidea específica.
- `ac8eeee0-27bb-4004-be74-bf54146bd467`: mezclaba renograma dinámico MAG3/DTPA con gammagrafía cortical DMSA. Ya existen plantillas independientes para renograma dinámico y DMSA cortical.

### Plantillas oficiales nuevas
- **SPECT de Perfusión Cerebral (Tc-99m HMPAO / ECD)** — `f1a0c004-0001-4000-8000-000000000001`.
- **SPECT de Transportador Dopaminérgico (DaT-SPECT, I-123 Ioflupano)** — `f1a0c004-0001-4000-8000-000000000002`. Se aclara que un resultado anormal apoya déficit dopaminérgico presináptico, pero no diferencia por sí solo Parkinson, PSP y atrofia multisistémica.
- **Gammagrafía Paratiroidea (Sestamibi, planar / SPECT-CT)** — `f1a0c004-0001-4000-8000-000000000003`. Se limita a localización preoperatoria en hiperparatiroidismo bioquímicamente establecido; no diagnostica hiperparatiroidismo por imagen aislada.

### Fuentes externas contrastadas
1. ACR–ACNM–SNMMI, *Practice Parameter for DaT SPECT Imaging for Movement Disorders*: indicaciones, radiofármaco y limitaciones diagnósticas de I-123 ioflupano. https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=134&ReleaseId=2
2. SNMMI, *Brain Perfusion SPECT Using 99mTc Radiopharmaceuticals 3.0*: guía separada para perfusión cerebral. https://snmmi.org/Web/Clinical-Practice/Procedure-Standards/Standards/Brain-Perfusion-Single-Photon-Emission-Computed-Tomography--SPECT--Using-99mTc-Radiopharmaceuticals-.aspx
3. ACR–ACNM–SNMMI–SPR, *Practice Parameter for Parathyroid Scintigraphy*: indicación en hiperparatiroidismo bioquímicamente establecido y uso de SPECT/SPECT-CT para localización. https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=52&ReleaseId=2
4. ACR–ACNM–SNMMI–SPR, *Practice Parameter for Gastrointestinal Tract, Hepatic, and Splenic Scintigraphy*: protocolos separados para sangrado digestivo y Meckel, así como técnicas digestivas específicas. https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=80&ReleaseId=2

**Límite:** esta tanda no valida todavía las plantillas de infección/inflamación, hígado/bazo, oncología ni terapias metabólicas. Se mantienen en revisión; no se consideran aprobadas por haber permanecido activas.


## Tanda 31 — CR: retirada de duplicados exactos

**Resultado:** 14 registros CR duplicados exactos se marcaron inactivos para nuevos estudios. No se eliminaron ni se fusionaron UUID: cada registro histórico permanece disponible para compatibilidad. El contenido de las secciones de cada par se comparó campo por campo; solo se desactivó el duplicado cuando las cuatro secciones y sus placeholders eran idénticos y el nombre correspondía al mismo examen.

### Duplicados retirados
- Columna cervical: `d692de32-60d5-476b-96b8-bd2a71a70943` → `a33d93bb-071f-4b6d-8eff-664c4a616cee`.
- Columna dorsal: `bc5a8eb9-9e5e-416d-b86b-e2bcf2cbff71` → `a181ce5d-6d27-41c5-8ed7-b95aba359fbf`.
- Columna lumbar: `add65634-de09-4417-afc1-bbdc476b488e` → `8abc3ff0-6958-4866-bcde-fccdd2f7c825`.
- Columna lumbosacra: `6cda0380-b15b-49e0-a57d-31c41b49c746` → `ee08946c-9d41-4c1e-a3ce-ffc64ddb46d8`.
- Costillas: `1d8a7550-69b3-418b-965b-e10b12315b52` → `b47e3489-0a69-4e42-8573-ea5677b91db5`.
- Mastoides: `ea00cfe1-f6e4-441e-86f6-7d7130b0a22e` → `2c6e5d2c-a0ed-45fe-99b7-fe5ae6a61ca9`.
- Pelvis AP: `5d5cfd5a-8163-432a-a328-ecf054508cac` → `26fda4b0-73b4-45be-a0f7-ab87847abe5c`.
- Hombro: `d9b5afb0-5fe8-4ad6-b418-40636802902e` → `fba69f10-3f15-4a06-820d-fe12433d3819`.
- Pie: `ed89197b-1104-4e10-b446-dd5c47a9dc06` → `fe22a51e-7ad6-4e52-a79f-55f0b8df9410`.
- Tobillo: `773171fd-c17f-4e61-8791-258721c01b70` → `5ca1e76b-86a2-40a0-b1b8-ab856a4dd474`.
- Angiografía aorto-ilio-fémoro-poplítea: `16870860-78d1-48b4-9fe6-1413d662d32b` → `61e51638-b257-455e-8424-a521504e0296`.
- Cavernosografía/cavernosometría: `192e4dc7-d4bf-4f9a-940c-e7e91cc08ebb` → `de928483-be4b-4be0-a667-39589f5b3306`.
- Faloarteriografía: `39e76511-238c-401e-8083-c9449f91a544` → `2e8635f3-37d3-4166-ab8d-a64e3cf4e83e`.
- Linfangiografía: `97156fe8-1d1a-4305-82ce-b4fa5719337d` → `02b045b8-e65e-4b27-911d-e9a3d72727df`.

### Criterio de control
No se desactivaron por coincidencia de texto las exploraciones que representan proyecciones o preguntas clínicas diferentes (por ejemplo, abdomen supino, abdomen erecto, serie abdominal, KUB y serie obstructiva pediátrica). El parámetro ACR–SAR–SPR confirma que el estudio abdominal puede ser una proyección supina, una proyección de haz horizontal o combinaciones según la indicación; no deben colapsarse en un único protocolo genérico.
Fuente: ACR–SAR–SPR, *Practice Parameter for the Performance of Abdominal Radiography*. https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=163&ReleaseId=2

**Pendiente:** los grupos con placeholders idénticos pero nombres que representan alcances diferentes (p. ej., mano vs. mano/muñeca, rodilla con diferentes proyecciones, tórax especial, densitometría y procedimientos intervencionistas) no se desactivaron automáticamente; requieren cotejo de indicación y protocolo.


## Tanda 32 — Medicina Nuclear: separación de infección e inflamación

**Resultado:** se retiraron tres plantillas paraguas del selector y se añadieron dos protocolos independientes. Cambio neto: **+2 definiciones y −1 plantilla activa**. Los UUID anteriores se conservan inactivos para informes históricos.

### Plantillas retiradas
- `cabdcb9a-97ee-47a2-997c-25305c27f252`: mezclaba leucocitos marcados, anti-granulocitos, ciprofloxacina, MIBG y FDG-PET.
- `fd6891e2-cb0a-4500-a33a-6a79c2fc8055`: mezclaba leucocitos/anti-granulocitos con FDG-PET y múltiples indicaciones.
- `2c37048f-c5fd-4da7-8b3c-1ec525c1e809`: mezclaba gammagrafía con leucocitos y FDG-PET.

### Plantillas nuevas
- **Gammagrafía con Leucocitos Autólogos Marcados (In-111 / Tc-99m HMPAO)** — `f1a0c005-0002-4000-8000-000000000001`. Se documentan trazador, marcaje, control de calidad, tiempos de adquisición y, cuando corresponda, comparación con médula ósea. La interpretación no diagnostica infección protésica por captación inespecífica aislada.
- **PET/TC con 18F-FDG para Infección e Inflamación** — `f1a0c005-0002-4000-8000-000000000002`. Se documentan glucemia, preparación, actividad, intervalo, cobertura, SUV cuando proceda y correlación anatómica. Se advierte sobre captación posquirúrgica y alrededor de material protésico.

### Fuentes externas contrastadas
1. ACR–ACNM–SNMMI–SPR, *Practice Parameter for the Performance of Nuclear Medicine Imaging of Infection and Inflammation*: utilidad de leucocitos marcados, indicaciones y limitaciones. https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=19&ReleaseId=2
2. EANM, *Clinical indications, image acquisition and data interpretation for white blood cells and anti-granulocyte monoclonal antibody scintigraphy*: tiempos, adquisición y análisis de leucocitos marcados. https://pmc.ncbi.nlm.nih.gov/articles/PMC6097781/
3. EANM/SNMMI, *Guideline/procedure standard for [18F]FDG hybrid PET use in infection and inflammation in adults v2.0*: adquisición, interpretación y limitaciones en infección musculoesquelética y prótesis. https://link.springer.com/article/10.1007/s00259-024-06915-3
5. EANM — *Evidence-based guideline on imaging infection in vascular grafts*: recomienda cautela con FDG-PET/CT durante los primeros 4 meses por falsos positivos inflamatorios y preferencia por leucocitos marcados en ese periodo. https://pmc.ncbi.nlm.nih.gov/articles/PMC9308572/
4. SNMMI, *Appropriate Use Criteria for the Use of Nuclear Medicine in Musculoskeletal Infection Imaging*: selección de modalidades en osteomielitis complicada e infección de material ortopédico. https://pmc.ncbi.nlm.nih.gov/articles/PMC8612196/

**Límite:** esta tanda no valida todavía los protocolos de gammagrafía hepatoesplénica, oncología ni terapia metabólica; permanecen pendientes de cotejo.


## Tanda 33 — Medicina Nuclear: gammagrafía hepatoesplénica y pool sanguíneo

**Resultado:** se separaron dos procedimientos que compartían una plantilla paraguas. Se añadió una plantilla de gammagrafía hepatoesplénica con coloide, se corrigió la plantilla de pool sanguíneo con eritrocitos autólogos para hemangioma y se retiró del selector el registro combinado. Cambio neto: **+1 definición y −0 plantillas activas**.

### Cambios
- `c19e56a8-fd60-4d30-a93d-41acd662e437`: inactiva para nuevos estudios; mezclaba Tc-99m sulfuro coloidal y eritrocitos marcados.
- `6e3a4ca7-5272-4579-8c7d-941e38a576af`: conservada activa y limitada a pool sanguíneo hepático con eritrocitos autólogos marcados para caracterización de hemangioma. Se retiraron afirmaciones no sustentadas sobre FNH y recomendaciones automáticas de seguimiento/biopsia.
- `f1a0c006-0001-4000-8000-000000000001`: nueva **Gammagrafía Hepatoesplénica con Coloide (Tc-99m Sulfuro Coloidal)**, con distribución reticuloendotelial, tamaño/morfología y posible desplazamiento coloidal.

### Fuentes externas contrastadas
1. ACR–ACNM–SNMMI–SPR, *Practice Parameter for the Performance of Gastrointestinal Tract, Hepatic, and Splenic Scintigraphy*: indicaciones, adquisición con coloide y estudios de eritrocitos marcados para hemangioma. https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=80&ReleaseId=2
2. ACR–SNM–SPR, *Practice Guideline for the Performance of Liver and Spleen Scintigraphy*: distribución del Tc-99m sulfuro coloidal, tiempos de adquisición, pool sanguíneo con RBC y límites de interpretación. https://snmmi.org/common/Uploaded%20files/Web/Clinical%20Practice/Procedure%20Standards/2010/Liver_Spleen_Scintigraphy_1382731942520_6.pdf
3. EANM, *Technologists’ Guide*, sección de imagen hepatoesplénica: indicaciones de coloide y eritrocitos dañados/marcados, con separación por objetivo. https://eanm.org/wp-content/uploads/2024/06/EANM_2023_TechGuide.pdf

**Límite:** esta tanda no valida todavía las plantillas oncológicas ni de terapia metabólica.


## Tanda 34 — Medicina Nuclear: oncología y terapias radionuclídicas

**Resultado:** se retiraron del selector tres plantillas paraguas y se añadieron ocho protocolos separados. Cambio neto: **+8 definiciones y +5 plantillas activas**.

### Plantillas paraguas retiradas
- `0649002a-4cf2-4c3b-a7f5-880d3e80bc26`: mezclaba MIBI mamario, I-131, MIBG e inmunogammagrafía; también contenía ganglio centinela, ya cubierto por la plantilla de linfocintigrafía.
- `fa0d057f-b4b1-43a8-a8a7-d6d1aef822c3`: mezclaba SSTR-PET, Octreoscan, FDG-PET, MIBG y ganglio centinela.
- `5bd33f78-45d6-4db9-b518-304903f3b4a1`: mezclaba I-131, Lu-177 DOTATATE, Ra-223 y radioembolización Y-90.

### Ocho plantillas nuevas
1. `a7b8c901-3d2e-4f60-8a10-000000000001` — PET/TC de receptores de somatostatina (68Ga / 64Cu-DOTATATE).
2. `a7b8c901-3d2e-4f60-8a10-000000000002` — Gammagrafía con 123I-MIBG para feocromocitoma, paraganglioma y neuroblastoma.
3. `f1a0c007-0001-4000-8000-000000000003` — PET/TC oncológico con 18F-FDG.
4. `f1a0c007-0001-4000-8000-000000000004` — Rastreo corporal con radioyodo en cáncer diferenciado de tiroides.
5. `f1a0c007-0001-4000-8000-000000000005` — Terapia con 131I.
6. `f1a0c007-0001-4000-8000-000000000006` — Terapia con 177Lu-DOTATATE (PRRT).
7. `f1a0c007-0001-4000-8000-000000000007` — Terapia con 223Ra-dicloruro.
8. `f1a0c007-0001-4000-8000-000000000008` — Radioembolización hepática con microesferas de 90Y.

### Decisiones clínicas y límites
- SSTR-PET se separa de FDG-PET: expresan procesos biológicos distintos. El parámetro ACR/ACNM/SNMMI señala que SSTR-PET ha desplazado en gran medida al Octreoscan SPECT cuando está disponible; no se mantiene un protocolo genérico que los trate como equivalentes.
- 123I-MIBG se limita a tumores con captación MIBG apropiada; un estudio negativo no excluye todos los tumores neuroendocrinos.
- El rastreo diagnóstico/posterapéutico de radioyodo se separa de la administración terapéutica de 131I.
- PRRT con 177Lu-DOTATATE exige documentación de expresión SSTR, evaluación multidisciplinaria, protección renal con aminoácidos y controles hematológicos/renales.
- 223Ra se limita al contexto clínico aprobado de cáncer de próstata con metástasis óseas; se documenta ciclo y hemograma, no se presenta como terapia genérica para metástasis óseas.
- Y-90 se identifica como radioembolización locorregional multidisciplinaria, no como terapia IV genérica. Se documentan mapeo con MAA, shunt pulmonar, dosimetría y verificación postratamiento; la distribución real puede diferir de la predicha por MAA.
- MIBI mamario e inmunogammagrafía con anticuerpos históricos no se presentan como estudios oncológicos de rutina actuales. La linfocintigrafía de ganglio centinela permanece en su plantilla propia.

### Fuentes externas contrastadas
1. ACR–ACNM–SNMMI, *Practice Parameter for Ga-68 and Cu-64 DOTATATE PET/CT Imaging for Neuroendocrine Tumors*: https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=18
2. EANM/SNMMI, *Practice Guideline for Radionuclide Imaging of Phaeochromocytoma and Paraganglioma*: https://pmc.ncbi.nlm.nih.gov/articles/PMC7446938/
3. SNMMI, *Procedure Standard for Scintigraphy for Differentiated Thyroid Cancer*: https://tech.snmjournals.org/content/jnmt/48/3/202.full
4. American Thyroid Association 2025, *Management Guidelines for Adult Patients with Differentiated Thyroid Cancer*: https://pmc.ncbi.nlm.nih.gov/articles/PMC13090833/
5. NANETS/SNMMI, *Procedure Standard for Somatostatin Receptor-Based PRRT with 177Lu-DOTATATE*: https://pmc.ncbi.nlm.nih.gov/articles/PMC12079155/
6. ACR, *Practice Parameter for Radium-223 Dichloride Therapy*: https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=47&ReleaseId=2
7. SNMMI/EANM, *Procedure Standard for Palliative Nuclear Medicine Therapies of Bone Metastases*: https://tech.snmjournals.org/content/jnmt/51/3/176.full
8. AAPM, *Medical Physics Practice Guideline 14.a: Yttrium-90 Microsphere Radioembolization*: https://pmc.ncbi.nlm.nih.gov/articles/PMC10860558/
9. EANM, *FDG PET/CT: Procedure Guidelines for Tumour Imaging, version 3.0*: https://www.sciencedirect.com/science/article/pii/S3051292125000065

**Límite:** no se ha validado aún la selección de pacientes, dosimetría individual ni cumplimiento regulatorio local; las plantillas son estructuras de informe y no sustituyen protocolos institucionales, ficha técnica ni autorización del especialista.


## Tanda 35 — Y-90: separación de mapeo, administración y verificación

**Resultado:** se retiró del selector la plantilla que combinaba las tres fases de radioembolización y se crearon tres informes específicos. Cambio neto: **+2 definiciones y +2 plantillas activas**.

- `f1a0c007-0001-4000-8000-000000000008`: plantilla combinada inactiva; se conserva para informes históricos.
- `f1a0c008-0001-4000-8000-000000000001`: **Mapeo hepático pretratamiento con 99mTc-MAA**. Documenta catéter, territorios, shunt pulmonar y distribución prevista.
- `f1a0c008-0001-4000-8000-000000000002`: **Administración intraarterial de microesferas de 90Y**. Registra producto, actividad prescrita/administrada/residual, catéter, territorios e incidencias.
- `f1a0c008-0001-4000-8000-000000000003`: **Imagen postratamiento y dosimetría de 90Y**. Separa distribución realmente observada, actividad extraobjetivo y dosimetría cuantitativa validada.

### Fuente externa
AAPM, *Medical Physics Practice Guideline 14.a: Yttrium-90 microsphere radioembolization*. La guía distingue evaluación pretratamiento con MAA, administración terapéutica y verificación postratamiento; advierte que la distribución de MAA no reproduce necesariamente la distribución final de microesferas y que la dosimetría cuantitativa requiere adquisición/reconstrucción adecuadas. https://pmc.ncbi.nlm.nih.gov/articles/PMC10860558/

**Límite:** la plantilla registra el procedimiento y los datos disponibles; no sustituye dosimetría institucional validada, selección de pacientes ni protocolos de radioprotección.


## Tanda 36 — Medicina Nuclear: protocolos cardíacos, linfáticos y óseos

**Resultado:** se retiraron del selector tres plantillas mixtas y se añadieron cinco protocolos independientes. Total NM: **57 definiciones, 37 activas y 20 inactivas**. Los registros retirados se conservan para referencias históricas.

### Registros retirados del selector
- `efcd6623-8bd2-4637-8df4-ee28222783cf`: combinaba mapeo de ganglio centinela y evaluación de linfedema; ahora son procedimientos independientes.
- `f74142f7-e8b7-44e6-94e1-9d5f87d597b0`: mezclaba perfusión de estrés/reposo con evaluación metabólica de viabilidad mediante FDG; se separa la pregunta de viabilidad.
- `68e5f9b4-606f-46ad-a198-749f6f3f71c8`: mezclaba gammagrafía ósea trifásica, survey corporal y SPECT/CT en una sola plantilla.

### Cinco plantillas nuevas
1. `f1a0c009-0001-4000-8000-000000000001` — **Gammagrafía cardíaca para amiloidosis ATTR (99mTc-PYP/DPD/HMDP)**. Exige SPECT para confirmar captación miocárdica y distinguirla de pool sanguíneo/superposición ósea; H/CL queda como dato complementario, nunca criterio aislado. La impresión no declara ATTR sin evaluación de componente monoclonal que descarte AL.
2. `f1a0c009-0001-4000-8000-000000000002` — **Evaluación de viabilidad miocárdica (perfusión/18F-FDG PET)**. Separa el estudio metabólico de la perfusión de estrés y exige correlación segmentaria, preparación metabólica, calidad y patrón match/mismatch.
3. `f1a0c009-0001-4000-8000-000000000003` — **Linfocintigrafía para localización de ganglio centinela**. Registra sitio/técnica de inyección, tiempo, número y localización de ganglios; aclara que la captación no determina estado histológico.
4. `f1a0c009-0001-4000-8000-000000000004` — **Linfocintigrafía de extremidades para linfedema**. Documenta transporte, simetría, estaciones ganglionares, reflujo dérmico, colaterales y cuantificación cuando exista.
5. `f1a0c009-0001-4000-8000-000000000005` — **Gammagrafía ósea trifásica**. Separa flujo, pool sanguíneo y fase ósea; evita atribuir etiología infecciosa o séptica a captación inespecífica aislada.

### Fuentes externas contrastadas
1. ASNC, *Cardiac Amyloidosis Practice Points*: adquisición planar/SPECT, interpretación visual, H/CL complementario y necesidad de excluir proceso monoclonal. https://member.asnc.org/Files/Practice%20Resources/Practice%20Points/ASNC%20Amyloid%20Practice%20Points%20FINALfeb26.pdf
2. ASNC/SNMMI, *Addendum to multimodality imaging recommendations in cardiac amyloidosis*: SPECT obligatorio para distinguir señal miocárdica de pool sanguíneo y superposición ósea; adquisición tardía cuando persiste actividad sanguínea. https://www.journalofnuclearcardiology.org/article/S1071-3581%2823%2901519-2/fulltext
3. ASNC, *PET Assessment of Myocardial Viability* y guía PET de cardiología nuclear: patrones perfusión-metabolismo, preparación glucémica, mismatch/match y límites de interpretación. https://www.asnc.org/wp-content/uploads/2024/05/Positron-Emission-Tomography-Assessment-of-Myocardial-ViabilityaE%E2%80%B9.pdf ; https://www.journalofnuclearcardiology.org/article/S1071-3581%2823%2906946-5/fulltext
4. Guía técnica de linfocintigrafía de extremidades inferiores: trayectos, cadenas ganglionares, reflujo dérmico, tránsito y elementos de informe. https://www.richtlijnendatabase.nl/gerelateerde_documenten/f/17260/Lymphoscintigraphy%20of%20the%20Lower%20Extremities.pdf
5. SNMMI, *Practice Guideline for Bone Scintigraphy 4.0*: distingue survey planar, estudios regionales y trifásicos; recomienda describir fases, distribución, comparación y hallazgos SPECT/CT. https://snmmi.org/common/Uploaded%20files/Web/Clinical%20Practice/Procedure%20Standards/2023/Bone%20Scintigraphy_UPDATED2024.pdf

**Límites:** las plantillas no establecen diagnóstico etiológico automático ni sustituyen protocolos institucionales. Para PYP/DPD/HMDP, la imagen no distingue ATTR de AL; la evaluación monoclonal es indispensable. La gammagrafía ósea tiene sensibilidad limitada para lesiones predominantemente líticas y la captación trifásica no es específica de infección. La cuantificación linfática depende del protocolo y de la validación local.


## Tanda 37 — Medicina Nuclear: V/Q, tiroides, renograma y vaciamiento gástrico

**Resultado:** seis plantillas activas refinadas; no se añadieron ni eliminaron registros. Se preservan las diferencias reales entre V/Q planar/SPECT, V/Q SPECT/TC y perfusión urgente sin ventilación.

### Cambios aplicados
- `e5a34f2d-ff6b-441f-a165-5b4c4fef095c`: V/Q planar y/o SPECT. Se sustituyeron categorías híbridas de probabilidad por descripción anatómica de defectos y clasificación apropiada a la modalidad.
- `a5fe6c5c-422e-4c69-a00d-bd5f7042fb3d`: V/Q SPECT/TC. Impresión tricotómica EANM: positivo, negativo o no diagnóstico; especifica mismatch segmentario o de dos subsegmentos con morfología vascular. Aclara que la TC de baja dosis no es una angio-TC.
- `276a9c64-f2cc-4843-b186-462a3dd806d4`: perfusión urgente Q-only. No permite etiquetar mismatch ni aplicar criterios V/Q si no se adquirió ventilación; exige correlación radiográfica y criterios de perfusión-only validados (p. ej. PISAPED) o declarar indeterminado.
- `dade0760-afc5-47c8-a024-6c5c6f807e04`: gammagrafía tiroidea. Se retiró I-131 como trazador diagnóstico genérico de imagen benigna; distingue pertecnetato (captación por NIS, no organificación) de I-123. Se eliminó el falso umbral universal de captación y la asociación automática «nódulo frío = maligno/PAAF»; PAAF depende de ecografía y contexto.
- `e21a6a10-9c3d-4a5b-8f21-001000000004`: renograma dinámico. MAG3 pasa a ser el trazador preferido para renografía diurética, en especial con función reducida; DTPA queda como opción contextual. La interpretación integra curvas, función diferencial, respuesta diurética, micción y efecto reservorio; T½ aislado no diagnostica obstrucción.
- `e21a6a10-9c3d-4a5b-8f21-001000000001`: vaciamiento gástrico. Exige documentar alimento exacto, ingesta, glucemia y medicación; distingue sólido de líquido y requiere medición directa a 4 h cuando se aplica el protocolo sólido adulto estandarizado.

### Fuentes externas contrastadas
1. SNMMI/EANM/ACNM/ANZSNM, *Procedure Standard/Procedure Guideline for Ventilation–Perfusion Pulmonary Scintigraphy* (2026): criterios tricotómicos para V/Q SPECT, descripción de mismatch/match/reverse mismatch y patrones anatómicos vasculares. https://pmc.ncbi.nlm.nih.gov/articles/PMC13834498/
2. EANM, *Guideline for ventilation/perfusion SPECT for diagnosis of pulmonary embolism and beyond*: mismatch de al menos un segmento o dos subsegmentos para criterio positivo; normalidad, match/reverse mismatch y defectos no vasculares como negativos; patrones extensos no específicos no diagnósticos. https://pmc.ncbi.nlm.nih.gov/articles/PMC6813289/
3. EANM/SNMMI, *Practice Guideline for Radioiodine Uptake and Thyroid Scintigraphy*: diferencia fisiología y tiempos de adquisición de I-123 y Tc-99m pertecnetato; pertecnetato no es organificado. https://snmmi.org/common/Uploaded%20files/Web/Clinical%20Practice/Procedure%20Standards/2019/EANM%20SNMMI%20Radio%20Iodine%20Uptake%20%28RAIU%29%20and%20Scintigraphy.pdf
4. ACR, *Practice Parameter for Thyroid Scintigraphy and Uptake Measurements* (documento revisado 2026): I-123 o pertecnetato como trazadores de imagen funcional; I-131 no es el trazador de elección para enfermedad benigna por mayor dosis tiroidea. https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=60
5. SNMMI/EANM, *Diuretic Renal Scintigraphy in Adults With Suspected Upper Urinary Tract Obstruction*: preferencia por trazadores tubulares como MAG3 en renografía diurética; múltiples parámetros necesarios y riesgo de falsos positivos/indeterminación en función reducida o pelvis dilatada. https://pmc.ncbi.nlm.nih.gov/articles/PMC6020824/
6. ACR, *Practice Parameter for Gastrointestinal Tract, Hepatic, and Splenic Scintigraphy*: comida sólida estandarizada, medición seriada hasta 4 h, glucemia y referencias específicas de cada comida; la fase líquida tiene protocolo propio. https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=80&ReleaseId=2
7. AGA, *Clinical Practice Guideline on Management of Gastroparesis* (2025): medición directa a 4 h, sin extrapolar matemáticamente desde tiempos anteriores. https://els-jbs-prod-cdn.jbs.elsevierhealth.com/article/S0016-5085%2825%2905857-3/fulltext

**Límites:** los criterios de perfusión-only dependen de técnica y correlación radiográfica; no intercambiar con criterios V/Q. Las referencias de captación tiroidea dependen del trazador, tiempo y método. La interpretación renal no se reduce a un valor de T½; el vaciamiento gástrico requiere referencias validadas para el alimento realmente administrado.


## Tanda 38 — Medicina Nuclear cardíaca: perfusión SPECT y ventriculografía ERNA/MUGA

**Resultado:** cuatro plantillas cardíacas activas refinadas; sin altas ni bajas. Se conservan separadas las modalidades y preguntas clínicas: perfusión miocárdica de 2 días, perfusión de 1 día, ERNA/MUGA reposo/estrés y ERNA/MUGA de seguimiento cardio-oncológico.

### Registros revisados
- `5095d0fa-109b-4c5d-a8c9-0a20fc2fcf0f`: delimitada a perfusión miocárdica SPECT/TC de **dos días**. Se retiró la mezcla de viabilidad metabólica FDG y se exige documentar secuencia, estrés, actividades reales, calidad, gating, corrección de atenuación, scores y función.
- `6faa8471-71a6-4a78-912c-ca2cb23c1fdc`: delimitada a perfusión SPECT/TC de **un día**, con opción stress-first/estrés-only y reposo cuando esté indicado. Se eliminaron dosis fijas universales, el umbral automático SDS>7 y recomendaciones automáticas de coronariografía/revascularización.
- `b9d8ded0-c916-45ed-896c-7772a8bde803`: corregida como ventriculografía ERNA/MUGA en reposo y, selectivamente, estrés por ejercicio. Se retiraron textos de perfusión/isquemia que no corresponden a esta técnica y se añadieron control de ritmo, gating, proyección, calidad de marcaje y limitaciones.
- `96105748-052c-4a31-96a0-04267577b17a`: delimitada a seguimiento cardio-oncológico. Se eliminó el mandato de suspender/continuar quimioterapia basado en umbrales rígidos, el calendario universal y la comparación acrítica entre modalidades. Se exige comparar método/modalidad, informar cambio absoluto de FEVI y contextualizar con cardio-oncología.

### Fuentes externas contrastadas
1. ASNC, *2026 Guideline for Stress Testing in SPECT and PET Myocardial Perfusion Imaging* (publicada el 8 de septiembre de 2026): preparación, selección de estrés, seguridad, protocolos específicos por modalidad, interpretación y reporte. https://www.asnc.org/news/asnc-releases-new-guideline-for-stress-testing-in-spect-and-pet-myocardial-perfusion-imaging/
2. ASNC/SNMMI, *SPECT Myocardial Perfusion Imaging Guidelines: Instrumentation, Acquisition, Processing, and Interpretation*: adquisición adaptada a cámara/paciente/pregunta clínica, gating, corrección de atenuación, cuantificación e integración con datos del estrés. https://www.journalofnuclearcardiology.org/article/S1071-3581%2823%2902418-2/fulltext
3. ASNC, *Practice Point: Reporting of Myocardial Perfusion Imaging Studies*: indicación, tipo de estrés, calidad, localización/extensión/severidad y reversibilidad de defectos, scores y función ventricular. https://www.asnc.org/wp-content/uploads/2024/05/Reporting-of-Myocardial-Perfusion-Imaging-Tests.pdf
4. SNMMI/EANM, *Procedure Standard for Gated Equilibrium Radionuclide Angiography*: técnica ERNA, indicaciones, adquisición ECG-gateada, reproducibilidad y seguimiento seriado de FEVI durante quimioterapia. https://tech.snmjournals.org/content/jnmt/48/2/126.full.pdf
5. ACR, *Practice Parameter for Gated/Multigated Acquisition (MUGA) Cardiac Blood-Pool Imaging*: requisitos técnicos de adquisición y seguridad para estudios de reposo/estrés. https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=35&ReleaseId=2
6. ASE/EACVI, *Expert Consensus for Multimodality Imaging Evaluation of Adult Patients during and after Cancer Therapy*: MUGA no es primera línea universal; ecocardiografía y CMR tienen papel preferente según disponibilidad/calidad y el seguimiento debe interpretarse en contexto multimodal. https://pmc.ncbi.nlm.nih.gov/articles/PMC4402366/

**Límites:** las actividades, secuencias y criterios de estrés deben seguir el protocolo local validado y las características del equipo. ERNA/MUGA no es una prueba de perfusión coronaria. El seguimiento cardio-oncológico no debe decidir suspensión o continuidad de tratamiento por una plantilla o un único valor; requiere integración clínica y del equipo tratante.


## Tanda 39 — Gammagrafía ósea: cuerpo entero, regional y trifásica

**Resultado:** tres plantillas activas refinadas, sin altas ni bajas. Se formaliza la diferencia entre survey corporal, estudio regional limitado y adquisición multifásica.

### Registros revisados
- `2fe70a1d-4f45-421e-9832-1cf7ee297811`: renombrada **Gammagrafía Ósea de Cuerpo Entero (Planar ± SPECT/TC Dirigido)**. Se elimina la falsa normalidad tiroidea, la dosis rígida, la atribución automática de focos a metástasis y las recomendaciones genéricas de marcadores/biopsia. Se documentan cobertura, calidad, distribución axial/apendicular, hallazgos y limitación para metástasis predominantemente líticas.
- `1bd4ab07-d5ff-490c-b2d6-1320d90556c8`: renombrada **Gammagrafía Ósea Regional (Vistas Focales ± SPECT/TC)**. Se explicita que solo se concluye sobre el campo adquirido; se retira la afirmación injustificada sobre el resto del esqueleto y se diferencia estudio regional inicial de vistas focales adicionales tras survey.
- `f1a0c009-0001-4000-8000-000000000005`: refinada **Gammagrafía Ósea Trifásica**. Se describen por separado flujo durante inyección, pool precoz (dentro de 10 min) y fase ósea tardía (habitualmente 2–4 h). Se insiste en que el patrón es inespecífico y no confirma por sí solo osteomielitis ni infección protésica.

### Fuentes externas contrastadas
1. SNMMI, *Procedure Standard/Practice Guideline for Bone Scintigraphy 4.0*: define por separado survey planar de cuerpo entero, vistas focales/regionales, estudio multifásico y SPECT/SPECT-CT complementario; describe fases y limitaciones, incluida menor sensibilidad en metástasis osteolíticas. https://snmmi.org/common/Uploaded%20files/Web/Clinical%20Practice/Procedure%20Standards/2023/Bone%20Scintigraphy_UPDATED2024.pdf
2. SNMMI, *Bone Scintigraphy 4.0*, definiciones y fases: la fase de flujo se adquiere durante la inyección, pool inmediatamente después y fase ósea habitualmente a las 2–4 h; SPECT/CT es tomografía tardía focal adicional. https://snmmi.org/common/Uploaded%20files/Web/Clinical%20Practice/Procedure%20Standards/2023/Bone%20Scintigraphy_UPDATED2024.pdf

**Límites:** la gammagrafía ósea representa flujo y actividad osteoblástica/remodelación, no etiología específica. La interpretación de metástasis depende del tumor y de su fenotipo óseo; las lesiones predominantemente líticas pueden no ser bien detectadas. La plantilla regional no debe utilizarse para declarar negativo el esqueleto no explorado.


## Tanda 40 — Medicina Nuclear gastrointestinal y renal cortical

**Resultado:** tres plantillas activas refinadas, sin altas ni bajas. Se mantienen como protocolos independientes: detección de mucosa gástrica ectópica (Meckel), detección/localización de sangrado digestivo activo con eritrocitos marcados y evaluación cortical renal con DMSA. Los tres UUID ya figuraban en el inventario de auditoría; por tanto, esta tanda no aumenta el contador de UUID únicos documentados.

### Registros revisados
- `e21a6a10-9c3d-4a5b-8f21-001000000002`: **Gammagrafía para Divertículo de Meckel**. Se precisan preparación (ayuno si es posible, vaciamiento vesical, antecedentes de bario y estudios previos con eritrocitos marcados), adquisición dinámica inmediata y criterios temporales/anatómicos de mucosa gástrica ectópica. Se incorporan fuentes de falsos positivos/negativos y la posibilidad de SPECT/CT o vistas adicionales. Se explicita que no es el estudio para localizar un sangrado activo y que un resultado negativo no excluye un divertículo sin mucosa gástrica funcionante.
- `e21a6a10-9c3d-4a5b-8f21-001000000003`: **Gammagrafía de Sangrado Digestivo con eritrocitos autólogos marcados**. Se actualiza conforme a SNMMI 3.0: marcaje in vitro preferente cuando está disponible, adquisición inicial mínima de 60 minutos si no se demuestra sangrado, prolongación según sospecha de intermitencia (hasta 24 h cuando esté indicado), cobertura completa de abdomen/pelvis y los tres criterios conjuntos para confirmar sangrado activo (actividad extravascular nueva, incremento de intensidad y movimiento compatible con intestino). Se añaden trampas por pertecnetato libre, pool vascular, actividad urinaria y actividad genital. No se localiza el origen a partir de una imagen tardía aislada.
- `e21a6a10-9c3d-4a5b-8f21-001000000005`: **Gammagrafía Renal Cortical con DMSA**. Se separa explícitamente de drenaje/obstrucción del renograma dinámico. Se amplía la descripción de defectos corticales, función diferencial, morfología y variantes anatómicas. Se distingue defecto agudo potencialmente reversible de cicatriz madura; para evaluar cicatriz permanente tras infección urinaria se considera el intervalo mínimo de seis meses, evitando etiquetar automáticamente como cicatriz un defecto durante pielonefritis aguda.

### Fuentes externas contrastadas
1. SNMMI/ACNM, *The SNMMI Procedure Standard/ACNM Practice Guideline for Gastrointestinal Bleeding Scintigraphy 3.0* (2025): indicaciones, preparación, métodos de marcaje, adquisición dinámica inicial mínima, seguimiento prolongado, criterios diagnósticos y fuentes de error. https://snmmi.org/common/Uploaded%20files/Web/Clinical%20Practice/Procedure%20Standards/2025/GI%20Bleeding%203.0%20JNMT.pdf
2. EANM, *Gastrointestinal Molecular Imaging — A Technologists’ Guide* (2023), capítulo 5: diferencia entre detección de sangrado activo y localización de mucosa gástrica ectópica; preparación, adquisición de Meckel, interpretación temporal y artefactos. https://eanm.org/wp-content/uploads/2024/06/EANM_2023_TechGuide.pdf
3. SNMMI/EANM, *Procedure Standard/EANM Practice Guideline on Pediatric [99mTc]Tc-DMSA Renal Cortical Scintigraphy: An Update* (2022): indicaciones, defectos corticales agudos frente a cicatriz, morfología y seguimiento al menos seis meses después de la infección para evaluar cicatriz permanente. https://link.springer.com/article/10.1007/s40336-022-00484-x

**Límites:** la gammagrafía de Meckel detecta mucosa gástrica ectópica funcionante, no todo divertículo; el estudio de sangrado requiere criterios dinámicos completos y no debe confundirse con Meckel; DMSA evalúa corteza y función relativa, no drenaje ni reflujo. Las actividades, preparación farmacológica y adquisiciones deben ajustarse a edad, equipo y protocolo institucional validado.


## Tanda 41 — Imagen molecular de infección e inflamación

**Resultado:** dos plantillas activas refinadas, sin altas ni bajas. Se separan explícitamente las ventanas de adquisición y limitaciones de leucocitos marcados con 111In-oxina frente a 99mTc-HMPAO, y se amplía la preparación/contexto clínico de PET/TC con FDG para infección e inflamación.

### Registros revisados
- `f1a0c005-0002-4000-8000-000000000001`: **Gammagrafía con leucocitos autólogos marcados**. Se especifica que In-111 suele adquirirse en ventana tardía (18–30 h), con imágenes tempranas selectivas; Tc-99m-HMPAO requiere imágenes tempranas y tardías (habitualmente 2–4 h y, según indicación, 20–24 h), con consideración de elución y excreción hepatobiliar/intestinal. Se añade recuento leucocitario y calidad/identidad del marcaje, corrección por decaimiento para comparar evolución, y uso selectivo de gammagrafía medular comparativa. Se advierte que HMPAO puede ser menos adecuado para procesos abdominales por actividad intestinal fisiológica.
- `f1a0c005-0002-4000-8000-000000000002`: **PET/TC con 18F-FDG para infección e inflamación**. Se amplía la documentación de fiebre y marcadores inflamatorios, glucemia, antibióticos/glucocorticoides, inmunosupresión, vacunación, cirugía/trauma reciente y tipo de TC. Se añade supresión miocárdica específica cuando se evalúa infección/inflamación cardíaca, revisión de PET no corregido por atenuación en presencia de metal y cautela con captación protésica o posquirúrgica. Se elimina cualquier interpretación basada en un SUV aislado o umbral universal.

### Fuentes externas contrastadas
1. ACR–ACNM–SNMMI–SPR, *Practice Parameter for the Performance of Nuclear Medicine Imaging of Infection and Inflammation*: selección de trazador, indicaciones, recuento leucocitario, ventanas de imagen In-111 (18–30 h) y Tc-99m-HMPAO (0.5–3 h hasta 24 h), utilidad de imágenes medulares comparativas y SPECT/CT. https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=19&ReleaseId=2
2. EANM, *Clinical indications, image acquisition and data interpretation for white blood cells and anti-granulocyte monoclonal antibody scintigraphy: procedural guideline*: adquisición temprana, tardía y tardía extendida; biodistribución y actividad intestinal fisiológica del HMPAO; corrección por decaimiento y comparación seriada. https://pmc.ncbi.nlm.nih.gov/articles/PMC6097781/
3. EANM/SNMMI, *Guideline for FDG PET/CT in infection and inflammation*: preparación, tiempo de captación, tratamiento antibiótico/glucocorticoide, fiebre y marcadores inflamatorios, cirugía/trauma reciente, vacunación y supresión miocárdica cuando corresponda. https://link.springer.com/article/10.1007/s00259-024-06732-8
4. EANM, *Evidence-based guideline on imaging infection in vascular grafts*: la elección de leucocitos marcados frente a FDG-PET/CT depende del tiempo desde cirugía y del contexto; los leucocitos pueden preferirse en los primeros cuatro meses y FDG se interpreta con cautela en fase posoperatoria temprana. https://link.springer.com/article/10.1007/s00259-022-05769-x

**Límites:** los tiempos dependen del trazador, indicación y protocolo validado; no se deben intercambiar ventanas de In-111 y HMPAO. La FDG no es específica de infección, especialmente en tejidos recientemente operados o alrededor de implantes. Los criterios de infección protésica y vascular son específicos de cada localización y no se sustituyen por un umbral SUV.


## Tanda 42 — Amiloidosis cardíaca ATTR y viabilidad miocárdica

**Resultado:** dos plantillas activas refinadas, sin altas ni bajas. Se actualizan la adquisición e interpretación de gammagrafía con 99mTc-PYP/DPD/HMDP y el protocolo de perfusión-metabolismo para viabilidad con 18F-FDG.

### Registros revisados
- `f1a0c009-0001-4000-8000-000000000001`: **Gammagrafía cardíaca para amiloidosis ATTR**. Se establece SPECT cardíaco obligatorio para confirmar captación miocárdica y diferenciarla de pool sanguíneo o superposición ósea. Se precisa el protocolo estandarizado de 2–3 h como preferido, con 1 h según experiencia/protocolo validado y adquisición tardía a 3 h si persiste pool. Se detallan grado visual 0–3, patrón difuso frente a focal, limitaciones por infarto reciente y uso complementario —nunca aislado— de H/CL. Se exige documentar cadenas ligeras libres séricas e inmunofijación sérica y urinaria; un componente monoclonal impide concluir ATTR no invasivamente por gammagrafía, incluso con captación grado 2–3.
- `f1a0c009-0001-4000-8000-000000000002`: **Evaluación de viabilidad miocárdica con perfusión y 18F-FDG**. Se explicita que la perfusión en reposo es necesaria para interpretar FDG; se documentan ayuno, carga de glucosa, insulina/glucemia, clamp cuando proceda y tiempo de captación. Se amplían los patrones match/mismatch/inverso, el modelo segmentario, la motilidad y los artefactos al combinar SPECT no corregido con PET corregido. Se evita inferir recuperación funcional o beneficio de revascularización a partir de viabilidad aislada.

### Fuentes externas contrastadas
1. ASNC/SNMMI, *2026 Guideline for PET Radiotracers and Protocols in Nuclear Cardiology Procedures* (2026): perfusión en reposo obligatoria para PET de viabilidad, preparación metabólica, carga de glucosa/insulina o clamp, tiempos de captación e interpretación de match/mismatch. https://www.journalofnuclearcardiology.org/article/S1071-3581%2826%2900380-6/fulltext
2. ASNC/AHA/ASE/EANM/HFSA/ISA/SCMR/SNMMI, *Addendum to Expert Consensus Recommendations for Multimodality Imaging in Cardiac Amyloidosis* (2023): SPECT obligatorio, adquisición 2–3 h preferida, repetición tardía si persiste pool, grado visual y uso no aislado de H/CL. https://snmmi.org/common/Uploaded%20files/Web/Clinical%20Practice/Procedure%20Standards/2025/Addendum%20to%20ASNC%20consensus%20for%20multimodality%20imaging%20in%20cardiac%20amyloidosis%20part%201%20of%202.pdf
3. ACC, *2023 Expert Consensus Decision Pathway on Comprehensive Multidisciplinary Care for the Patient With Cardiac Amyloidosis*: cribado monoclonal con cadenas ligeras libres e inmunofijación sérica y urinaria; la gammagrafía aislada no diferencia AL de ATTR. https://www.acc.org/Latest-in-Cardiology/ten-points-to-remember/2023/01/19/14/49/2023-acc-consensus-on-cardiac-amyloidosis
4. JACC: Heart Failure, *Management of Ischemic Heart Disease in Patients With Heart Failure: Position Statement* (2025): la viabilidad no debe emplearse aisladamente para decidir revascularización; su uso es selectivo e integrado con riesgo, anatomía y contexto clínico. https://www.jacc.org/doi/10.1016/j.jchf.2025.102731

**Límites:** el umbral H/CL solo es interpretable con adquisición y ROI apropiadas y captación miocárdica confirmada; no sustituye el cribado monoclonal. En viabilidad, los patrones metabólicos requieren perfusión correlativa y preparación FDG adecuada; no constituyen una predicción individual garantizada de recuperación ni de beneficio clínico tras revascularización.


## Tanda 43 — Mapeo de ganglio centinela y linfocintigrafía de extremidades

**Resultado:** dos plantillas activas refinadas, sin altas ni bajas. Se precisan la documentación de drenaje centinela preoperatorio y la evaluación funcional del transporte linfático en extremidades, evitando umbrales universales no comparables entre protocolos.

### Registros revisados
- `f1a0c009-0001-4000-8000-000000000003`: **Linfocintigrafía para localización de ganglio centinela**. Se amplía el registro de tumor, sitio, número, profundidad y vía de inyección, volumen/actividad, posición y tiempos. Se exige describir trayectos, ganglios de primer escalón por cuenca, lateralidad, profundidad/distancia a referencias cutáneas, ganglios ectópicos/en tránsito y estaciones de segundo/tercer escalón por separado. Se refuerza la comunicación preoperatoria al cirujano y se aclara que la captación no determina metástasis ni estado histológico.
- `f1a0c009-0001-4000-8000-000000000004`: **Linfocintigrafía de extremidades para linfedema**. Se incorporan comparación bilateral, trazador y tamaño de partícula, profundidad de inyección, secuencias tempranas/tardías, ejercicio, vías superficiales frente a profundas, cuencas ganglionares, colaterales, ganglios en tránsito, reflujo dérmico y posibles errores por inyección intravascular. La cuantificación debe identificar método, corrección y referencia local; los tiempos/umbrales no se extrapolan entre trazadores o protocolos. Se aclara que la imagen no distingue por sí sola linfedema primario de secundario.

### Fuentes externas contrastadas
1. Panel experto italiano, *Lymphoscintigraphy for the evaluation of limb lymphatic flow disorders: technical procedural standards* (2019): administración subcutánea, sitios interdigitales, ejercicio, imágenes tempranas/tardías, SPECT/CT en territorios centrales, análisis cualitativo y semicuantitativo y fuentes de error. https://pubmed.ncbi.nlm.nih.gov/31196709/
2. EANM/EORTC, *General recommendations for sentinel node diagnostics in melanoma*: adquisición dinámica y tardía según región, cuencas de drenaje, identificación/etiquetado de ganglios, profundidad y comunicación al equipo quirúrgico. https://www.melanoma.sundata.dk/assets/files/Artikel%20gl_onco_eanm_eortc.pdf
3. British Nuclear Medicine Society, *Lymphoscintigraphy guideline*: adquisición bilateral de extremidades, tiempos seriados, evaluación del sitio de inyección, vías, ganglios y reflujo dérmico. https://www.bnms.org.uk/resource/resmgr/guidelines/new_lymphoscintigraphy_2016_.pdf
4. *Procedural Recommendations for Lymphoscintigraphy in the Diagnosis of Peripheral Lymphedema: the Genoa Protocol*: interpretación cinética, canales, estaciones ganglionares, colaterales, ganglios en tránsito y análisis cuantitativo. https://pmc.ncbi.nlm.nih.gov/articles/PMC6377575/
5. Revisión pictórica de 2026 sobre linfocintigrafía de extremidades: influencia del trazador, tamaño de partícula, técnica de inyección, ejercicio y tiempos; interpretación integrada y límites para diferenciar etiología. https://link.springer.com/article/10.1007/s13139-026-01097-2

**Límites:** la técnica de ganglio centinela depende del tumor, localización y protocolo quirúrgico; no se universalizan trazador, dosis ni vía de inyección. En linfedema, tránsito y captación dependen del trazador, tamaño de partícula, profundidad, ejercicio y tiempos; no se asigna etiología primaria/secundaria ni se indica cirugía solo por gammagrafía.


## Tanda 44 — PET/CT con 18F-FDG: separación oncológica e infeccioso-inflamatoria

**Resultado:** dos plantillas activas refinadas y delimitadas por indicación, sin altas ni bajas. Se elimina el contenido residual de plantilla paraguas: no se mezclan trazadores PET distintos, estadificación oncológica, infección e inflamación en el mismo flujo de informe.

### Registros revisados
- `1550dbac-e2ce-4851-9f5b-56ad66e03c7f`: **PET/CT con 18F-FDG para Oncología**. Se limita a diagnóstico, estadificación, reestadificación, respuesta y planificación oncológica. Se detallan histología/pregunta, tratamiento y fechas, glucemia/ayuno, actividad neta y tiempo de captación, cobertura, CT de baja dosis frente a diagnóstica, calidad/co-registro y comparación reproducible. Se retiran los campos genéricos que mezclaban TNM, Lugano, FIGO, Deauville, PERCIST y RECIST sin selección por enfermedad; se requiere aplicar solo el criterio validado para el tumor y objetivo. SUV/SUL quedan sujetos a calidad y comparabilidad; no se infiere histología ni se excluye tumor por ausencia de captación.
- `2993652e-77c9-46cf-8a94-76dc3ded711c`: **PET/CT con 18F-FDG para Infección e Inflamación**. Se restringe a FDG y a preguntas infeccioso-inflamatorias. Se incorporan fiebre, CRP/VSG, cultivos, antibióticos/glucocorticoides, diabetes/glucemia, cirugía/trauma reciente, prótesis, inmunosupresión y vacunación. Se documenta preparación especial para sospecha cardíaca (ayuno prolongado y dieta alta en grasa/baja en carbohidratos), cobertura ajustada al foco e inclusión de pies en sospecha de extremidad inferior. Se refuerza la revisión PET no corregida ante metal/prótesis y que ningún SUV aislado confirma infección.

### Fuentes externas contrastadas
1. Boellaard et al., *[18F]FDG PET/CT: EANM procedure guidelines for tumour imaging: version 3.0* (diciembre de 2025). Delimita expresamente la guía oncológica respecto a infección/inflamación y otros trazadores; estandarización y armonización cuantitativa, cobertura, CT de baja dosis frente a diagnóstica y criterios de comparación. https://www.sciencedirect.com/science/article/pii/S3051292125000065
2. Abikhzer et al., *EANM/SNMMI guideline/procedure standard for [18F]FDG hybrid PET use in infection and inflammation in adults v2.0* (2024). Preparación, glucemia, antibióticos/glucocorticoides, cirugía/trauma, dispositivos, cobertura anatómica, adquisición y revisión de PET no corregido. https://link.springer.com/article/10.1007/s00259-024-06915-3
3. Hess et al., *EANM consensus document on the use of [18F]FDG PET/CT in fever and inflammation of unknown origin* (2024). Ayuno, preparación especial en sospecha cardíaca, limitaciones por glucocorticoides, cobertura mínima, papel de CT y lectura visual contextual. https://link.springer.com/article/10.1007/s00259-024-06732-8

**Límites:** la plantilla oncológica no asigna automáticamente sistemas de estadio/respuesta y exige comparar estudios técnicamente equivalentes. La plantilla infeccioso-inflamatoria no usa puntos de corte universales de SUV ni convierte captación en diagnóstico etiológico; un estudio focal no excluye enfermedad fuera de su cobertura.


## Tanda 45 — Separación de venografía-RM por territorio anatómico

**Resultado:** se desactiva una plantilla paraguas y se incorporan dos plantillas oficiales activas. La venografía de senos venosos cerebrales ya dispone de plantilla propia (`82e2ac30-ed18-4414-8c90-f41848348dfa`) y permanece independiente.

### Registros
- `57c44457-6bfd-49aa-95de-03d21fed8f09`: **Venografía-RM (Senos Venosos Cerebrales / Vena Cava / Porta)**. Desactivada para nuevas solicitudes; se conserva el registro histórico. Agrupaba tres territorios con técnicas, cobertura y criterios de lectura distintos.
- `f1a0c002-0001-4000-8000-000000000007`: **Venografía-RM del Sistema Venoso Central e Iliocavo**. Plantilla dedicada a venas braquiocefálicas/SVC y/o IVC/ejes ilíacos, con obligación de declarar territorio realmente cubierto, técnica contrastada/no contrastada, acceso y lado de inyección, dispositivos, extensión segmentaria, colaterales y artefactos de mezcla/flujo. No extrapola permeabilidad fuera del campo.
- `f1a0c002-0001-4000-8000-000000000008`: **RM del Sistema Venoso Portal y Hepático**. Plantilla separada para porta y ramas, esplénica, mesentérica y venas hepáticas; caracteriza grado/extensión de trombosis, cavernomatosis, trombo tumoral, hipertensión portal y Budd-Chiari. Reconoce Doppler como evaluación inicial frecuente y RM como caracterización/estudio complementario; evita confundir flujo lento con trombo y no prescribe anticoagulación/TIPS desde el informe.

### Fuentes externas contrastadas
1. ACR Appropriateness Criteria, *Thoracic Venous Occlusions—Suspected Superior Vena Cava Syndrome* (nuevo 2025): MRV/MRA torácica con y sin contraste como opciones apropiadas para obstrucción de SVC/braquiocefálicas; CT/CTV suele ser alternativa importante. https://acsearch.acr.org/docs/3196043/Narrative
2. ACR Appropriateness Criteria, *Cerebrovascular Disease*: MRV cerebral contrastada preferida en sospecha de trombosis de senos venosos; TOF puede presentar artefactos por flujo lento/turbulento y requiere correlación con MRI parenquimatosa. https://acsearch.acr.org/docs/69478/Narrative
3. EASL, *Clinical Practice Guidelines on vascular diseases of the liver* (2025): Doppler US y técnicas contrastadas para diagnóstico/caracterización de trombosis portal; TC/RM contrastadas para extensión vascular y complicaciones. https://www.sciencedirect.com/science/article/abs/pii/S0168827825024067
4. *The Role of Imaging in Portal Vein Thrombosis: From the Diagnosis to the Interventional Radiological Management* (2022): extensión a vena esplénica/mesentérica, cavernomatosis, colaterales, trombo tumoral y signos secundarios de hipertensión portal. https://pmc.ncbi.nlm.nih.gov/articles/PMC9689990/
5. *Considerations for Imaging the Inferior Vena Cava (IVC) with/without IVC Filters* (2016): técnicas MRV contrastadas/no contrastadas, extensión de trombo, variantes anatómicas y causas extrínsecas. https://pmc.ncbi.nlm.nih.gov/articles/PMC4862858/

**Límites:** la plantilla central/iliocava requiere especificar la cobertura y no asume que todo el eje venoso fue explorado. La plantilla portal/hepática no reemplaza Doppler como estudio inicial en todos los escenarios y no diagnostica isquemia intestinal si el protocolo no la evalúa. La plantilla cerebral continúa separada y no se reutiliza como venografía corporal.


## Tanda 46 — Separación de RM pélvica ginecológica por indicación

**Resultado:** se desactiva una plantilla que mezclaba endometriosis, miomas/adenomiosis y estadificación de tres neoplasias distintas. Se crean cinco protocolos independientes. No se eliminan los datos históricos ni se cambia la plantilla urológica pélvica.

### Registro sustituido
- `093b22e9-cbda-4b5d-b15c-6534ef84b328`: **RMN Pélvica - Ginecológica (Endometriosis / Miomas / Estadificación Cervix/Endometrio/Ovario)**. Desactivada para nuevas solicitudes; se conserva para informes históricos.

### Nuevas plantillas oficiales activas
- `f1a0c002-0001-4000-8000-000000000009`: **RM Pélvica para Endometriosis (Mapeo de Enfermedad Profunda)**. Mapa por compartimentos anterior, medio y posterior; incluye intestino, vejiga, uréteres, endometriomas, adherencias y extensión extrapelviana solo si está cubierta. No afirma que una RM negativa excluya enfermedad superficial.
- `f1a0c002-0001-4000-8000-000000000010`: **RM Pélvica para Leiomiomas y Adenomiosis**. Cartografía individual de miomas, dimensiones, relación con endometrio/serosa y FIGO cuando asignable; evalúa zona de unión y signos de adenomiosis. Evita diagnosticar sarcoma por un signo aislado.
- `f1a0c002-0001-4000-8000-000000000011`: **RM Pélvica para Estadificación de Cáncer Cervical**. Orientación perpendicular al canal cervical; estroma, parametrios, vagina, pared pélvica, vejiga/recto y ganglios. FIGO/TNM solo cuando los datos lo permiten.
- `f1a0c002-0001-4000-8000-000000000012`: **RM Pélvica para Estadificación de Cáncer Endometrial**. Invasión miometrial, estroma cervical, serosa, anexos, órganos vecinos y ganglios; separa extensión radiológica de estadificación clinicopatológica definitiva.
- `f1a0c002-0001-4000-8000-000000000013`: **RM Pélvica para Caracterización de Masa Anexial (O-RADS MRI)**. Incluye T2, T1/Dixon, DWI/ADC y realce dinámico; O-RADS MRI solo si el protocolo mínimo y los datos de realce son suficientes. Estudio incompleto no recibe una categoría forzada.

### Fuentes externas contrastadas
1. ACR Appropriateness Criteria, *Endometriosis* (2024): RM pélvica apropiada para sospecha clínica, caracterización tras ecografía no concluyente y planificación de endometriosis rectosigmoidea; recomienda estructurar el mapa anatómico. https://acsearch.acr.org/docs/3195150/Narrative/
2. ESUR Female Pelvic Imaging Working Group, *MR Imaging of Leiomyomas* (2018): preparación, planos T2/T1, cartografía, FIGO, degeneración y diferenciales; DWI/DCE según pregunta. https://pmc.ncbi.nlm.nih.gov/articles/PMC6028852/
3. ACR Appropriateness Criteria, *Pretreatment Evaluation and Follow-up of Invasive Cancer of the Cervix*: RM pélvica con y sin contraste apropiada para extensión local inicial. https://acsearch.acr.org/docs/69461/Narrative/
4. ACR Appropriateness Criteria, *Pretreatment Evaluation and Follow-Up of Endometrial Cancer*: RM pélvica con y sin contraste apropiada para extensión local inicial. https://acsearch.acr.org/docs/69459/narrative/
5. ACR O-RADS MRI Risk Stratification System, governing concepts revisados en mayo de 2024: requiere protocolo mínimo, preferencia por DCE con resolución temporal de 15 s o menos y categoría 0 cuando la evaluación es incompleta. https://cs.acr.org/-/media/ACR/Files/RADS/O-RADS/O-RADS-MR-Governing-Concepts-only-2024.pdf
6. ACR O-RADS MRI Risk Stratification and Management System: criterios de las categorías 0–5 y definición de tejido sólido con realce. https://cs.acr.org/-/media/ACR/Files/RADS/O-RADS/O-RADS-MRI-Risk-Score-Assessment_2020_May-2024.pdf

**Límites:** las categorías FIGO/TNM no se asignan si faltan datos anatómicos; la RM no sustituye histología ni estadificación quirúrgica cuando estas sean necesarias. O-RADS MRI no debe calcularse con adquisiciones incompletas o sin evaluación adecuada del realce. Las recomendaciones de conducta no se automatizan en la plantilla.


## Tanda 47 — Espectroscopia cerebral por indicación y refinamiento de cuello/glándulas salivales

### A. Espectroscopia cerebral (¹H-MRS): separación de indicaciones

Se desactiva el registro combinado `4f7fcbc0-53de-4d8d-9109-8076cd77cf5a`, que mezclaba tumor, epilepsia y enfermedad metabólica. Se crean tres plantillas:

- `f1a0c002-0001-4000-8000-000000000014`: **Espectroscopía Cerebral ¹H-MRS — Lesión Tumoral / Tratamiento**. Documenta voxel(es), secuencia, TE/TR, calidad y metabolitos medibles; integra con anatomía, difusión y perfusión. No infiere histología, grado o recurrencia por MRS aislada.
- `f1a0c002-0001-4000-8000-000000000015`: **Espectroscopía Cerebral ¹H-MRS — Epilepsia**. Compara regiones temporales/hipocampales según hipótesis, documenta asimetría y limitaciones, y no equipara asimetría con zona epileptógena confirmada.
- `f1a0c002-0001-4000-8000-000000000016`: **Espectroscopía Cerebral ¹H-MRS — Enfermedad Metabólica / Leucodistrofia**. Dirige voxel y metabolitos a la hipótesis clínica; evita diagnosticar una enfermedad metabólica por un pico aislado.

**Fuentes:** ACR Appropriateness Criteria, *Brain Tumors* (MRS como complemento en evaluación pretratamiento de tumor intraaxial): https://acsearch.acr.org/docs/3195155/Narrative/ ; ACR–ASNR–SPR Practice Parameter for MRS del SNC (indicaciones incluyen neoplasia, epilepsia, encefalopatías y trastornos metabólicos; selección de TE/voxel según pregunta y control de artefactos): https://www.asnr.org/wp-content/uploads/2021/08/MR-Spectroscopy.pdf ; consenso metodológico de MRS cerebral: https://pmc.ncbi.nlm.nih.gov/articles/PMC7179569/

### B. RM de cuello y glándulas salivales: refinamiento de alcance

- `b1b1a340-da92-4ce4-a792-d71325c38e60`: se redefine como RM de masa cervical no tiroidea/no salival, adenopatías, vía aerodigestiva superior e infección profunda seleccionada. Se retiran como indicaciones mezcladas la caracterización tiroidea, la evaluación salival dedicada y el plexo braquial. Se estructura la descripción por compartimentos/niveles, espacios profundos, vasos, vía aerodigestiva, ganglios y extensión infecciosa.
- `f307d2dc-c636-4620-9d54-646beefe0ff5`: se refina como protocolo dedicado de glándulas salivales; distingue caracterización de masa, extensión perineural y evaluación ductal/inflamatoria. La sialografía-RM queda como secuencia adicional según pregunta, no requisito universal. Se elimina la recomendación automática de parotidectomía.

**Fuentes:** ACR Appropriateness Criteria, *Neck Mass/Adenopathy* (RM con y sin contraste suele ser apropiada en masa no parotídea/no tiroidea; el contraste ayuda a evaluar necrosis ganglionar, abscesos y espacios profundos): https://acsearch.acr.org/docs/69504/Narrative/ ; ASCO, *Management of Salivary Gland Malignancy* (RM con contraste y difusión cuando preocupa invasión perineural/base de cráneo; cobertura de glándulas y cuello para adenopatías): https://ascopubs.org/doi/10.1200/JCO.21.00449

**Límites:** la MRS es complementaria y dependiente de la calidad, voxel, campo y secuencia; los cocientes no tienen umbrales universales aplicables a todos los equipos. La RM de cuello no sustituye ecografía/protocolo tiroideo ni protocolos dedicados de plexo o glándulas salivales. La imagen salival no establece histología definitiva.


## Tanda 48 — RM de partes blandas pélvicas, hipófisis y cavidad nasosinusal

Se revisan tres plantillas activas que contenían recomendaciones o protocolos demasiado genéricos y campos mezclados.

### 1. RM de Partes Blandas de Pelvis y Cintura Pelviana
- UUID `6830aa74-b57d-4c58-a4a5-61936531dfb2`.
- Se elimina del contenido la mezcla con endometriosis, miomas, estadificación de recto/próstata y recomendaciones ginecológicas/uro-oncológicas.
- Se limita a masas profundas de partes blandas: compartimento y músculo de origen, profundidad fascial, dimensiones, matriz, necrosis, realce, difusión, relación con hueso, articulaciones y paquetes neurovasculares.
- Se corrige la secuencia de actuación: caracterización por imagen antes de biopsia; si sospecha sarcoma, derivación y planificación del trayecto con el equipo de tumores antes de biopsia o resección. No se indica biopsia indiscriminada ni cirugía directa.

**Fuente:** ACR Appropriateness Criteria, *Soft Tissue Masses* (revisión 2022): imagen inicial según superficial/profundo; RM con y sin contraste suele ser apropiada tras radiografía/ecografía no diagnósticas; la biopsia no es el estudio inicial. https://acsearch.acr.org/docs/69434/Narrative/ ; AAFP, *Soft Tissue Masses: Evaluation and Treatment* (2022), planificación de biopsia por el equipo que tratará la lesión: https://www.aafp.org/afp/2022/0600/p602

### 2. RM de Hipófisis y Silla Turca
- UUID `0782d1bd-cde7-412f-8db1-62e2b879c630`.
- Se eliminan tiempos y número de fases dinámicas rígidos, dosis universal de gadolinio, perfil hormonal indiscriminado y regla automática de control para todo incidentaloma menor de 1 cm.
- Se documentan dimensiones, realce dinámico cuando la pregunta lo requiere, tallo, neurohipófisis, quiasma, seno cavernoso y extensión paraselar/supraselar. Knosp solo si aplica y es evaluable.
- Seguimiento y recomendaciones quedan individualizados según clínica, función, tamaño, tratamiento y contacto con estructuras críticas.

**Fuente:** Pituitary Society International Consensus Statement, *Diagnosis and management of prolactin-secreting pituitary adenomas* (2023): RM en contexto de hiperprolactinemia confirmada, importancia del realce dinámico para diagnóstico inicial y uso juicioso de contraste en seguimiento. https://www.nature.com/articles/s41574-023-00886-5

### 3. RM de Cavidad Nasosinusal para Masa y Complicaciones
- UUID `5864373d-9b66-4fa4-8bf1-ac021cb7d168`.
- Se retira la afirmación genérica de senos normales y el tratamiento médico/quirúrgico automático.
- Se limita la indicación a masa, sospecha tumoral, extensión perineural/orbitaria/intracraneal o infección complicada.
- Se explicita que TC es preferible para detalle óseo, variantes anatómicas y planificación endoscópica; RM aporta caracterización de tejidos blandos, diferencia masa de secreciones y evalúa extensión orbitaria, intracraneal y perineural.
- Se describen por separado tumor, secreción retenida y complicaciones infecciosas.

**Fuentes:** ACR Appropriateness Criteria, *Sinonasal Disease* (2021 update): https://acsearch.acr.org/docs/69502/Narrative/ ; ACR Appropriateness Criteria, *Sinonasal Disease*, variante de masa nasosinusal: https://acsearch.acr.org/docs/69502/Narrative/

**Límites:** estas plantillas no sustituyen protocolos específicos de recto, próstata, ginecología, articulaciones ni TC ósea. Las decisiones de biopsia, cirugía, tratamiento endocrino y seguimiento se mantienen bajo evaluación clínica especializada.


## Tanda 49 — Revisión externa de RM cardíaca

Se cotejan y refinan cuatro protocolos de RM cardíaca que estaban activos. Se conserva la separación entre perfusión de estrés, inflamación, fenotipo de miocardiopatía y cardiopatía congénita.

- `f1a0c002-0001-4000-8000-000000000002` — **Perfusión miocárdica de estrés:** preparación y respuesta al estrés, ECG/hemodinámica, perfusión de primer paso por segmentos AHA, artefactos, reposo solo si adquirido y cuantificación solo si el método está disponible. Se evita inferir anatomía coronaria o revascularización a partir de perfusión aislada.
- `f1a0c002-0001-4000-8000-000000000003` — **Miocarditis/inflamación:** se explicitan los dos dominios de los criterios Lake Louise revisados: al menos un marcador T1-based y uno T2-based interpretables. ECV opcional, referencias locales para mapping y cautela según momento clínico.
- `f1a0c002-0001-4000-8000-000000000004` — **Miocardiopatías:** cuantificación VI/VD indexada, LGE, mapping y fenotipo; se evita diagnosticar etiología genética o miocardiopatía arritmogénica por imagen aislada.
- `f1a0c002-0001-4000-8000-000000000005` — **Cardiopatía congénita/flujos:** planos de contraste de fase perpendiculares al vaso, corrección de fondo/aliasing, Qp/Qs solo si técnicamente válido, volúmenes y FE indexados y documentación de cirugía previa.

### Fuentes externas
1. SCMR, *Guidelines for reporting cardiovascular magnetic resonance examinations* (2022): elementos estructurales, funcionales, perfusión, caracterización tisular y datos clínicos por escenario. https://pmc.ncbi.nlm.nih.gov/articles/PMC9052489/
2. SCMR, *Standardized cardiovascular magnetic resonance imaging protocols: 2020 update*: protocolos por enfermedad, secuencias cine, LGE, perfusión y consideraciones de campo. https://www.journalofcmr.com/article/S1097-6647%2823%2900269-7/fulltext
3. SCMR expert consensus, *Guidelines and protocols for cardiovascular magnetic resonance in children and adults with congenital heart disease*: anatomía, función, flujos y seguimiento de cardiopatías congénitas. https://www.journalofcmr.com/article/S1097-6647%2823%2900767-6/fulltext
4. SCMR expert consensus statement on quantitative myocardial perfusion CMR (2025): adquisición, cobertura espacial y parámetros para cuantificación de perfusión. https://www.journalofcmr.com/article/S1097-6647%2825%2900102-4/fulltext

**Límites:** los valores de mapping, flujo y perfusión cuantitativa dependen de campo, fabricante, secuencia, corrección y referencias locales. Los criterios diagnósticos no deben extrapolarse si faltan secuencias o calidad. Las decisiones terapéuticas requieren integración cardiológica.


## Tanda 50 — Separación de angio-RM por territorio arterial

Se revisan cuatro registros activos y se corrige una agrupación anatómica que mezclaba aorta, circulación cervical, circulación intracraneal y runoff periférico. Se conserva el UUID histórico de cada registro; los protocolos sustituidos o paraguas permanecen inactivos cuando corresponde.

### 1. Aorta frente a runoff de miembros inferiores
- `21d2bc17-7cd7-446f-890e-211b2ed24179`: se retira del selector la plantilla paraguas **Angio-RM Aorta Torácica / Abdominal / Ilíacas / Runoff**. Conserva el UUID como registro histórico inactivo.
- `f1a0c002-0003-4000-8000-000000000001`: nueva **Angio-RM de Aorta Torácica y/o Abdominal**. Define cobertura según indicación; exige medidas por segmentos y en plano perpendicular al eje central, ECG-gating cuando es relevante para raíz/ascendente y descripción de pared, flap, luces, ramas y limitaciones. No incluye runoff.
- `eab5c02a-fe2a-4762-854e-48c97791cd8b`: se conserva activa y se redefine como **Angio-RM Arterial de Miembros Inferiores (Runoff)**. La cobertura aortoilíaca se declara solo si fue adquirida; el informe se estructura por segmentos y lados, con calidad por estación y runoff distal. Se eliminan recomendaciones automáticas de intervención y clasificación si faltan datos.

### 2. Troncos supraaórticos frente a circulación intracraneal
- `389df291-578c-4c56-b4d2-2af63faabe43`: se redefine como **Angio-RM de Troncos Supraaórticos (Carótidas y Vertebrales)**, limitada a arterias cervicales extracraneales desde el arco/orígenes incluidos hasta la base del cráneo. Se retira el polígono de Willis y se exige revisión de imágenes fuente; la estimación de estenosis se consigna con método y limitaciones.
- `b02c50d0-b0a1-4183-ac18-f1aa33d05b66`: se redefine como **Angio-RM Intracraneal (Polígono de Willis y Circulación Cerebral)**. Se limita a carótidas intracraneales, ACA, ACM, vertebrales intracraneales, basilar, ACP y comunicantes. Se eliminan las bifurcaciones carotídeas cervicales, la falsa extrapolación a troncos supraaórticos y los intervalos/tamaños automáticos para seguimiento o derivación.
- La venografía cerebral `82e2ac30-ed18-4414-8c90-f41848348dfa` permanece independiente: no se mezcla circulación arterial con senos venosos.

### Fuentes externas contrastadas
1. ACR Appropriateness Criteria, *Cerebrovascular Diseases—Stroke and Stroke-Related Conditions*: diferencia la evaluación de cabeza y cuello; en AIT, MRA head y MRA neck aparecen como procedimientos separados y con categorías de adecuación propias. https://acsearch.acr.org/docs/3149012/Narrative/
2. ACR Appropriateness Criteria, *Cerebrovascular Diseases—Aneurysm, Vascular Malformation, and Subarachnoid Hemorrhage*: evalúa específicamente MRA intracraneal en escenarios de aneurisma/hemorragia, distinta de la MRA cervical. https://acsearch.acr.org/docs/3149013/Narrative/
3. ACR Appropriateness Criteria, *Lower Extremity Arterial Claudication—Imaging Assessment for Revascularization*: considera MRA abdomen/pelvis con runoff bilateral una opción apropiada para cartografía arterial de miembros inferiores cuando se evalúa revascularización; el protocolo debe describir las estaciones y el territorio adquirido. https://acsearch.acr.org/docs/69411/Narrative/
4. ACC/AHA et al., *2024 Guideline for the Management of Lower Extremity Peripheral Artery Disease*: CTA, MRA, Doppler o angiografía por catéter pueden definir anatomía y gravedad cuando se considera revascularización; la imagen no decide por sí sola el tratamiento. https://www.jacc.org/doi/10.1016/j.jacc.2024.02.013
5. ACR Appropriateness Criteria, *Nontraumatic Aortic Disease*: MRA de tórax y abdomen es apropiada en varios escenarios de enfermedad aórtica; ECG-gating es importante para raíz y aorta ascendente por artefactos de movimiento. https://acsearch.acr.org/docs/3082597/Narrative/
6. ACR Appropriateness Criteria, *Thoracic Aortic Aneurysm or Dissection—Treatment Planning and Follow-Up*: contempla MRA de tórax o de tórax-abdomen-pelvis según extensión conocida; no obliga a incluir runoff periférico. https://acsearch.acr.org/docs/3099659/Narrative/

**Límites:** MRA TOF puede sobreestimar estenosis o simular oclusión por flujo lento/turbulento; deben revisarse las imágenes fuente y usar CTA/angiografía cuando la duda sea clínicamente decisiva. Las mediciones y clasificaciones dependen de cobertura y calidad. No se fijan umbrales universales de intervención, seguimiento de aneurisma ni revascularización en el texto de plantilla. Los protocolos renal (`f1a0c002-0002-4000-8000-000000000001`) y mesentérico (`f1a0c002-0002-4000-8000-000000000002`) continúan separados.


## Tanda 51 — RM urológica y órbitas

### 1. Separación de vejiga, uretra y próstata
- `b02c677a-1a08-4248-b73d-53f6461e355c`: se elimina la mezcla vejiga/uretra/próstata y se redefine como **RM Multiparamétrica de Vejiga (VI-RADS)**. Los tres protocolos prostáticos ya existentes permanecen separados. Se limita VI-RADS a los casos en que se realiza RM con protocolo y calidad adecuados; se documenta TURBT/biopsia previa y se evita presentar VI-RADS como estadio histopatológico o reemplazo de cistoscopia/TURBT.
- `f1a0c002-0003-4000-8000-000000000002`: nueva **RM Uretrográfica (Uretra y Lesiones Periuretrales)** para trauma pélvico/PFUI, estenosis posterior compleja seleccionada, divertículo, fístula, tumor o absceso. Se especifica que la RM es complementaria y no estudio inicial rutinario de toda estenosis.
- La plantilla prostática `c98e4348-63e0-4360-b932-505b838aa283` y las plantillas de biopsia dirigida/vigilancia activa se mantienen independientes.

### 2. RM de órbitas y vías ópticas
- `df349bd7-629d-492a-b625-094ed43e031e`: se elimina el hallazgo normal prellenado y la recomendación automática de seguimiento/biopsia. Se estructura la evaluación por compartimentos: globo/contenido intraocular, nervio óptico por segmentos, vaina, quiasma, músculos (vientre y tendón), grasa, ápice, glándula lagrimal y extensión intracraneal incluida. El contraste y la ampliación cerebral se condicionan a la indicación.

### Fuentes externas contrastadas
1. ACR, *VI-RADS*: sistema estandarizado de adquisición e interpretación de RM vesical para estimar probabilidad de invasión muscular; su propia página recoge que la implementación y utilidad clínica continúan evolucionando. https://www.acr.org/Clinical-Resources/Clinical-Tools-and-Reference/Reporting-and-Data-Systems/vi-rads
2. EAU, *Muscle-invasive and Metastatic Bladder Cancer — Diagnostic Evaluation*: describe VI-RADS y su rendimiento, pero advierte que la práctica óptima y su incorporación rutinaria aún requieren evidencia; si se realiza RM para estadificación primaria, el consenso citado favorece antes de TURBT. https://uroweb.org/guidelines/muscle-invasive-and-metastatic-bladder-cancer/chapter/diagnostic-evaluation
3. EAU, *Urethral Strictures — Diagnostic Evaluation*: RUG sigue siendo estudio ampliamente utilizado para localizar y medir estenosis; la RM puede aportar anatomía adicional y se considera complemento en estenosis posterior/lesiones asociadas. https://uroweb.org/guidelines/urethral-strictures/chapter/diagnostic-evaluation
4. AUA, *Urethral Stricture Disease Guideline Amendment 2023*: recomienda confirmar y caracterizar estenosis mediante cistoscopia, RUG, VCUG o ecografía uretral; no establece RM como primera prueba universal. https://www.auajournals.org/doi/full/10.1097/JU.0000000000003482
5. ACR, *Orbits, Vision, and Visual Loss*: RM de órbitas sin y con contraste es preferida para muchas patologías de tejidos blandos, nervio óptico y masas; la TC complementa cuando la pregunta es traumática/ósea o calcificación. https://acsearch.acr.org/docs/69486/Narrative
6. ACR/ESUR/AdMeTech, *PI-RADS v2.1*: sistema prostático independiente para adquisición, interpretación y reporte; se conserva fuera de la plantilla vesical. https://www.acr.org/Clinical-Resources/Clinical-Tools-and-Reference/Reporting-and-Data-Systems/PI-RADS

**Límites:** VI-RADS estima probabilidad de invasión de muscular propia y no sustituye histología ni debe aplicarse si el protocolo/calidad no lo permite. La RM uretral no reemplaza RUG/VCUG o endoscopia en la evaluación habitual. La RM orbitaria debe responder a una pregunta clínica definida; no se fijan controles universales ni indicaciones automáticas de biopsia.



## Tanda 52 — Ecocardiografía adulta, estrés y fetal

Se revisaron siete plantillas activas de ecocardiografía. El objetivo fue eliminar ejemplos numéricos que podían interpretarse como valores normales por defecto, precisar qué mediciones dependen de adquisición/calidad y separar protocolos con preguntas clínicas distintas.

### 1. Ecocardiograma transtorácico completo del adulto
- `7cbc398a-4274-494a-add9-01db9e6a9ade`: se estructura el informe en función VI (FEVI y método), función diastólica integrada, VD, aurículas, válvulas, presión pulmonar solo si estimable, aorta, VCI y pericardio.
- GLS, Doppler tisular y 3D quedan condicionados a adquisición y calidad; se elimina la apariencia de que todas las técnicas avanzadas son obligatorias. Se exige consignar método de FEVI, indexación cuando corresponde, calidad y comparación.

### 2. TEE diagnóstico frente a TEE 3D estructural
- `f3c85d00-52ef-4217-8b2b-3677c05e6e67`: TEE diagnóstico 2D/Doppler para válvulas, prótesis, endocarditis, orejuela, septo y aorta; añade indicación, seguridad/contraindicaciones esofágicas, sedación y monitorización. No presupone 3D.
- `a3145cbf-86a7-43a4-b4b6-2238c1017e59`: se delimita a anatomía 3D/4D y planificación estructural. Se corrige un error conceptual: microburbujas en TEE se describen para shunt/pregunta específica, no como estudio de perfusión miocárdica. Las dimensiones 3D solo se informan si son técnicamente adecuadas.

### 3. Ecocardiografía de estrés: ejercicio frente a dobutamina
- `29d6a746-0be2-425e-8c2b-ef2bc93c2179`: queda como estrés con ejercicio (cinta/bicicleta), con carga, METs, síntomas, ECG/PA e imágenes de pico/recuperación; la evaluación diastólica se añade solo si es la pregunta.
- `c92a3070-ee81-486d-a58d-49cdc9bec784`: queda como estrés farmacológico con dobutamina, distinguiendo protocolo de isquemia de etapas de dosis bajas para reserva contráctil/viabilidad. Se retiran los vasodilatadores del protocolo genérico y la meta rígida de 85% de FC como criterio universal. La conclusión debe indicar si el estudio fue adecuado y sus limitaciones.

### 4. Ecocardiografía fetal: anatomía frente a ritmo/hemodinamia
- `cd424f41-fecb-4f75-84da-4d256d85ba8a`: se define como evaluación anatómica segmentaria de cardiopatía congénita, con retorno venoso, conexiones AV/VA, cuatro cámaras, tractos de salida, grandes vasos y arcos; se aplica ALARA y se documentan vistas no obtenidas.
- `30cb31e0-b47d-4581-ae3e-57d6c0e6cd4e`: se redefine como estudio dirigido a arritmia, conducción y repercusión hemodinámica, con M-mode/Doppler y relación A:V; no sustituye la evaluación anatómica cuando esta está indicada.

### Fuentes externas contrastadas
1. ASE, *Guidelines for the Standardization of Adult Echocardiography Reporting* (2025): componentes esenciales y terminología estandarizada para informes TTE, TEE y estrés; comparación longitudinal y comunicación de hallazgos críticos. https://www.asecho.org/guideline/guidelines-for-the-standardization-of-adult-echocardiography-reporting/
2. ASE, *Guidelines for Performing a Comprehensive Transthoracic Echocardiographic Examination in Adults*: contenido del TTE completo, técnica, integración de modalidades y mediciones. https://www.asecho.org/guideline/comprehensive-tte-in-adults/
3. ASE, *Guidelines for Performance, Interpretation, and Application of Stress Echocardiography in Ischemic Heart Disease* (2020): selección de ejercicio frente a dobutamina, protocolos, adquisición en reposo/pico/recuperación, contraste cuando la visualización es insuficiente y evaluación de viabilidad con dosis bajas. https://www.asecho.org/guideline/stress-echocardiography-in-ischemic-heart-disease/
4. ASE, *Guidelines and Recommendations for Performance of the Fetal Echocardiogram: An Update* (2023): indicaciones, examen segmentario, seguridad ALARA, vistas estándar y evaluación específica de arritmias y función fetal. https://www.asecho.org/guideline/fetal-echo-2/

**Límites:** los valores de referencia y la cuantificación dependen de edad, tamaño corporal, ritmo, método, equipo y calidad. No deben rellenarse mediciones no adquiridas ni extrapolar severidad desde un parámetro aislado. El TEE 3D no es obligatorio en todo TEE; el estudio fetal dirigido a ritmo no reemplaza el estudio estructural completo. La selección de tratamiento, intervención y seguimiento corresponde al equipo clínico.


## Tanda 53 — Eco-Doppler vascular: territorios y preguntas clínicas

Se revisan ocho protocolos activos de ultrasonido vascular y se añade un noveno dedicado al acceso de hemodiálisis. La corrección principal es separar permeabilidad/trombosis, reflujo crónico, enfermedad arterial nativa y acceso arteriovenoso; no deben compartir criterios ni conclusiones automáticas.

### 1. Troncos supraaórticos y Doppler transcraneal
- `616e8add-6a03-4aa1-a8fe-6f2dece5cbaa`: redefinido como Doppler extracraneal de carótidas, vertebrales y subclavias cuando indicadas. Se retiran velocidades “normales” universales y el uso del grosor íntima-media como criterio de estenosis. Se exigen PSV/EDV, relación ICA/CCA solo si el laboratorio la valida, morfología de placa y clasificación basada en criterios documentados del laboratorio.
- `ec84a895-f0d1-4ceb-bb37-3718b4faa763`: Doppler transcraneal ahora exige indicar el protocolo (vasoespasmo, estenosis, embolias, shunt, anemia falciforme, etc.), documentar ventanas, profundidad, vasos y parámetros; una velocidad aislada o una ventana ausente no diagnostica estenosis/oclusión. El cribado de anemia falciforme requiere su protocolo pediátrico específico.

### 2. Enfermedad arterial periférica
- `f8bbe9ba-d552-450f-9a75-6af4fc2bdc99`: Doppler arterial de miembros inferiores, separado conceptualmente de ABI/ITB. Se exigen descripción segmentaria, parámetros de estenosis validados, injertos/stents y limitaciones. ABI se informa con presiones y técnica; si hay arterias no compresibles, no se fuerza una categoría y se considera presión digital/TBI según protocolo. Se retiran categorías clínicas Fontaine/Rutherford/WIfI automáticas sin los datos requeridos.
- `3019a003-6583-41cf-bf65-4e3e8bf189de`: Doppler arterial de miembros superiores limitado a arterias nativas e isquemia/robo; se retiran de este protocolo la maduración de fístula y la evaluación de acceso de diálisis.

### 3. Sistema venoso de miembros
- `6e78f5f7-81b9-4db9-9ab4-2dfe5ccf7540`: limitado a TVP/permeabilidad. Incluye compresión seriada, femoral común y comparación bilateral espectral cuando proceda, extensión y segmentos no valorables. Se retiran reflujo crónico y CEAP.
- `2f998190-8e21-402e-a71d-d4120b7d3403`: limitado a reflujo y mapeo, con posición dependiente, maniobras provocadoras, tiempo de reflujo, diámetro, fuente y trayecto. Se evita combinarlo con TVP aguda; si existe TVP, se difiere el estudio de reflujo.
- `00375965-157a-4ffb-a546-b9316f947640`: limitado a TVP/permeabilidad de miembros superiores. Se retiran mapeo de acceso y criterios de maduración de FAV.

### 4. Sistema portal y acceso de hemodiálisis
- `31c80c09-b910-4217-8cf0-022388912062`: redefinido como Doppler portal/hepático y evaluación de TIPS. La cava queda como contexto/estructura de salida y mantiene su protocolo separado. Se exige descripción por segmentos del TIPS y comparación; no se infiere gradiente portosistémico invasivo ni disfunción a partir de un umbral Doppler aislado.
- `f1a0c001-0001-4000-0000-000000000004`: nueva plantilla dedicada a fístula/injerto de hemodiálisis, con inflow, anastomosis, outflow, flujo volumétrico, diámetro/profundidad, estenosis, trombosis y complicaciones. La conclusión de maduración o aptitud para canulación queda subordinada a criterios del centro y contexto clínico.

### Fuentes externas contrastadas
1. IAC, *Standards & Guidelines for Vascular Testing Accreditation*, versión vigente publicada el 3 de agosto de 2026. Se cotejaron los apartados de diagnóstico extracraneal e intracraneal, arterial periférico, venoso periférico, visceral y acceso de hemodiálisis; exige criterios diagnósticos escritos y validados por laboratorio y documentación anatómica/hemodinámica suficiente. https://intersocietal.org/document/vascular-testing-accreditation-standards/ (página oficial de versión vigente; documento y checklist 2026).
2. IAC, *Updated Recommendations for Carotid Stenosis Interpretation Criteria* (2023): recomienda criterios estandarizados y validados para graduación de estenosis ICA, evitando la variabilidad de umbrales. https://intersocietal.org/vascular-testing/updated-recommendations-for-carotid-stenosis-interpretation-criteria-nov-2023/
3. AIUM, *Practice Parameter for Extracranial Cerebrovascular Ultrasound* (2026): parámetro de práctica para evaluación extracraneal. https://www.aium.org/resources/practice-parameters/extracranial-cerebrovascular
4. AIUM, *Transcranial Doppler* (2023): criterios mínimos de realización y registro del estudio transcraneal. https://www.aium.org/resources/practice-parameters/transcranial-doppler
5. AIUM, *Practice Parameter for the Performance of a Peripheral Venous Ultrasound Examination*, revisión 2024: el reflujo requiere Doppler espectral y maniobras provocadoras; la posición de pie/dependiente es importante para su evaluación. https://onlinelibrary.wiley.com/doi/10.1002/jum.70049
6. SVS/AVF/AVLS, guías de manejo de varices de miembros inferiores (2023): definen el contenido de un dúplex completo de reflujo, mediciones y rastreo de la fuente del reflujo. https://pmc.ncbi.nlm.nih.gov/articles/PMC11523430/
7. IAC, *Standards & Guidelines for Vascular Testing Accreditation* (2026), secciones de venoso periférico y documentación: distingue explícitamente patencia/TVP, reflujo, mapeo venoso y acceso AVF/injerto como componentes con requisitos propios. https://intersocietal.org/programs/vascular-testing/standards/

**Límites:** los criterios numéricos de velocidad, relación de velocidades, reflujo, maduración de acceso y disfunción de TIPS deben corresponder al protocolo y validación del laboratorio y al escenario clínico. Las plantillas no sustituyen esa validación ni deben sugerir tratamiento/intervención o seguimiento automático. El Doppler transcraneal es hemodinámico y no reemplaza la imagen anatómica vascular.

## Tanda 54 — Ecografía obstétrica: datación, anatomía, crecimiento y gestación múltiple

Se revisan seis plantillas obstétricas activas. El objetivo es evitar que un informe de rutina convierta marcadores aislados en diagnósticos, aplique Doppler o perfil biofísico de forma universal, o confunda una evaluación incompleta con una anatomía normal.

### 1. Cervicometría
- `998ec3da-c8e2-42b2-92ac-7b9a03f03cff`: estandarizada como medición transvaginal con vejiga vacía, visualización de ambos orificios y canal completo, sin presión excesiva, al menos tres mediciones técnicamente correctas y reporte de la menor válida. Se documentan edad gestacional, gestación única/múltiple y antecedentes. El umbral de ≤25 mm queda contextualizado para gestación única asintomática sin antecedente de parto pretérmino antes de 24 semanas; no se transforma en recomendación terapéutica automática.

### 2. Primer trimestre
- `5e70af6b-c85b-40b2-9b62-be876608eb45`: CRL/LCC para datación con posición fetal neutra y medición estandarizada; la ventana para TN se vincula al CRL válido de 45–84 mm. Hueso nasal, ductus venoso y regurgitación tricuspídea quedan como elementos de protocolos de cribado específicos, no como obligación universal. Se elimina el cálculo de riesgo de aneuploidía o aborto a partir de TN aislada.

### 3. Segundo trimestre
- `a6ab571f-e8c7-4447-8831-4cd7226161cb`: se centra en anatomía fetal sistemática, biometría, placenta y líquido. Doppler uterino/umbilical y cervicometría se incorporan solo por indicación o protocolo definido. La impresión distingue vistas completas de estructuras no visualizadas y evita afirmar ausencia global de malformaciones cuando el examen es incompleto.

### 4. Tercer trimestre
- `de6f2224-be06-4047-b0a8-bd59d8a9d1d1`: se retira la obligación implícita de Doppler multivaso y perfil biofísico en todos los casos. Se documentan fórmula de PFE, curva/percentil, edad gestacional basada en datación previa, método de medición de líquido y Doppler/perfil biofísico solo cuando se realizaron. No se diagnostica restricción del crecimiento por una cifra aislada ni se automatiza conducta obstétrica.

### 5. Gestación múltiple
- `299f7fb7-e82f-4815-9f4a-b481f881c2cd`: exige etiquetado fetal reproducible, corionicidad/amnionicidad con evidencia ecográfica archivada (idealmente antes de 13+6 semanas), líquido por saco, biometría/PFE y Doppler por feto. Añade la fórmula explícita de discordancia ponderal y vigilancia de ACM-PSV para TAPS en monocoriales desde 20 semanas cuando corresponde. Quintero se reserva a TTTS en gestación monocorial con criterios documentados; se diferencia la vigilancia de dicoriales y monocoriales.

### 6. 3D/4D
- `e94df098-40a3-4898-8982-45daf1b7d6d8`: se define como complemento de superficie fetal. La reconstrucción 3D/4D no sustituye el examen anatómico 2D ni permite excluir o confirmar por sí sola malformaciones; las sospechas deben verificarse con planos diagnósticos.

### Fuentes externas contrastadas
1. ISUOG, *Practice Guidelines (updated): performance of 11–14-week ultrasound scan* (2023): datación mediante CRL, ventana técnica de 45–84 mm, evaluación temprana y límites del cribado. https://www.isuog.org/static/f465db45-655c-42eb-96a196bcd2d34547/ISUOG-Practice-Guidelines-Updated-performance-of-11-14-week-ultrasound-scan.pdf
2. ISUOG, *Practice Guidelines (updated): performance of the routine mid-trimester fetal ultrasound scan* (2022): anatomía sistemática y falta de evidencia para Doppler pulsado uterino/umbilical universal en gestaciones de bajo riesgo. https://obgyn.onlinelibrary.wiley.com/doi/10.1002/uog.24888
3. ISUOG, *Practice Guidelines: performance of third-trimester obstetric ultrasound scan* (2024): indicaciones, biometría, líquido, placenta y Doppler dirigido. https://www.isuog.org/static/47b32c42-6727-4888-b4fe349005111180/Ultrasound-in-Obstet-Gyne-2024-Khalil-ISUOG-Practice-Guidelines-performance-of-thirdtrimester-obstetric.pdf
4. ISUOG, *Practice Guidelines (updated): role of ultrasound in twin pregnancy* (2025): determinación de corionicidad antes de 13+6 semanas, archivo de imagen, identificación fetal y vigilancia de TTTS/TAPS. https://pmc.ncbi.nlm.nih.gov/articles/PMC11788470/
5. SMFM Consult Series #70 (2024), *Management of short cervix in individuals without a history of spontaneous preterm birth*: medición transvaginal estandarizada, umbral de ≤25 mm en gestación única asintomática sin antecedente y límites de extrapolación a gestaciones múltiples. https://www.smfm.org/professionals/publications-clinical-guidelines/2024/society-for-maternal-fetal-medicine-consult-series-70-management-short-cervix-individuals-without
6. ISUOG, *Practice Guidelines: role of ultrasound in the prediction of spontaneous preterm birth*: uso de la menor medición técnicamente correcta de al menos tres mediciones transvaginales. https://obgyn.onlinelibrary.wiley.com/doi/full/10.1002/uog.26020

**Límites:** las plantillas estandarizan la documentación y no sustituyen la capacitación del operador, la validación de curvas/algoritmos de cribado, la valoración de medicina materno-fetal ni las guías obstétricas locales. No se deben inferir aneuploidía, inviabilidad, restricción de crecimiento, TTTS o TAPS sin criterios completos.

## Tanda 55 — Ecografía neonatal y pediátrica

Revisión de neurosonografía neonatal, displasia del desarrollo de la cadera y ecocardiografía pediátrica. Se cotejaron parámetros AIUM y guías ASE; se preservan UUID históricos y se evita confundir estudios diagnósticos completos con evaluaciones focales.

### 1. Neurosonografía neonatal e infantil
- `06fcea36-5c5e-44f7-84b4-76bf63980d95`: plantilla transfontanelar general retirada del selector por solapamiento clínico con el protocolo más completo; se conserva inactiva para informes históricos.
- `ed0d12de-922e-410f-ac8f-3b741cea0bcd`: renombrada y ampliada como neurosonografía neonatal e infantil. Incluye barridos coronales y sagitales, ventanas mastoideas/posteriores cuando proceden, matriz germinal, ventrículos, sustancia blanca, ganglios basales y fosa posterior. Se incorporan índices ventriculares y comparación seriada ajustados a edad gestacional/cronológica. Se diferencia hemorragia intraventricular de infarto hemorrágico periventricular (PVHI), evitando clasificar PVHI simplemente como grado IV de Papile. No se diagnostica leucomalacia por hiperecogenicidad aislada temprana; Doppler solo con indicación concreta.

### 2. Displasia del desarrollo de la cadera
- `dbbf2b80-3554-4ece-b2b6-2418af1fa90a`: se separa la morfología estática Graf de la evaluación dinámica de estabilidad. Se exige plano coronal estandarizado reproducible, identificación de referencias anatómicas y documentación bilateral; se registran alfa/beta y clasificación según edad. Se evita presentar Barlow/Ortolani como mediciones ecográficas, y cobertura femoral solo se informa si se mide con método explícito. Se contextualiza el momento de cribado (habitualmente desde 6 semanas, salvo examen clínico anormal) y la pérdida de fiabilidad con osificación avanzada.

### 3. Ecocardiograma pediátrico
- `99b4d620-11ba-45f8-94b9-4bd64935b63c`: convertido en ecocardiograma transtorácico pediátrico completo con análisis segmentario secuencial. Se eliminan ejemplos prellenados potencialmente falsos (FEVI 65%, PSAP fija, shunts preseleccionados) y se incorporan datos antropométricos, Z-scores pediátricos, retorno venoso, conexiones AV/VA, septos, válvulas, tractos de salida, arco, función ventricular y evaluación de presión pulmonar con método y limitaciones. Se distingue explícitamente del TNE neonatal y del cPOCUS limitado; estos últimos no sustituyen el estudio diagnóstico completo ni deben usarse como cribado de cardiopatía congénita.

### Fuentes externas contrastadas
1. AIUM, *Practice Parameter for the Performance of Neurosonography in Neonates and Infants*, revisión 2024. https://onlinelibrary.wiley.com/doi/10.1002/jum.16551
2. AAP, *Routine Neuroimaging of the Preterm Brain* (2020): indicaciones y seguimiento según edad gestacional/riesgo. https://publications.aap.org/pediatrics/article/146/5/e2020029082/75330/Routine-Neuroimaging-of-the-Preterm-Brain
3. AIUM, *Practice Parameter for the Performance of the Ultrasound Examination for Detection and Assessment of Developmental Dysplasia of the Hip* (2023). https://onlinelibrary.wiley.com/doi/10.1002/jum.16431
4. AIUM–ACR–SPR–SRU, parámetro de displasia de cadera infantil: limitación de la ecografía con osificación femoral y preferencia por radiografía cuando la relación cabeza-trirradiado ya no se visualiza adecuadamente. https://onlinelibrary.wiley.com/doi/10.1002/jum.14829
5. ASE, *Guidelines for Performing a Comprehensive Pediatric Transthoracic Echocardiogram* (2024): análisis segmentario, mediciones y Z-scores, conexiones venosas, evaluación anatómica/hemodinámica completa. https://www.asecho.org/guideline/comprehensive-pediatric-tte/
6. ASE, *Guidelines and Recommendations for Targeted Neonatal Echocardiography and Cardiac POCUS in the NICU* (2024): distinción entre TNE, cPOCUS y ecocardiograma diagnóstico completo. https://www.asecho.org/guideline/targeted-neonatal-echocardiography-tne/

**Límites:** la neurosonografía depende de edad y ventanas acústicas; la clasificación Graf exige adquisición reproducible y formación específica; el ecocardiograma pediátrico completo requiere competencia especializada y nomogramas pediátricos validados. Las plantillas no sustituyen protocolos locales ni valoración por especialistas.



## Tanda 56 — Columna neonatal y ecografía abdominal pediátrica dirigida

Se revisó la cobertura pediátrica de ecografía y se añadieron protocolos independientes solo donde la pregunta clínica y la técnica justifican una plantilla propia. No se convirtió la ecografía abdominal genérica en un protocolo pediátrico ni se mezclaron urgencias intestinales distintas.

### 1. Columna neonatal e infantil
- `f1a0c006-0001-4000-8000-000000000002`: nueva plantilla para evaluación del canal espinal, nivel y movilidad del cono, cauda equina, filum terminale, saco tecal, elementos posteriores y estigmas cutáneos/tractos. Se documenta cómo se identifica el nivel vertebral y se reconoce la limitación progresiva por osificación. No se indica ecografía automáticamente para hoyuelos coccígeos simples de bajo riesgo; se reserva la evaluación a estigmas de riesgo, sospecha clínica y anomalías asociadas.

### 2. Sospecha pediátrica de apendicitis
- `f1a0c006-0001-4000-8000-000000000003`: nueva plantilla dirigida a fosa ilíaca derecha con compresión graduada, identificación completa del apéndice cuando sea posible, diámetro, compresibilidad, hiperemia, cambios periappendiculares y complicaciones. Se prohíbe interpretar apéndice no visualizado como estudio negativo y se documenta el carácter indeterminado cuando corresponda.

### 3. Sospecha de invaginación intestinal
- `f1a0c006-0001-4000-8000-000000000004`: nueva plantilla independiente para localización/tipo, dimensiones, extensión, grasa y vasos mesentéricos incluidos, perfusión mural, líquido, obstrucción y puntos guía. Se distingue el estudio diagnóstico de la reducción terapéutica guiada; signos de compromiso vascular o perforación requieren comunicación urgente.

### Fuentes externas contrastadas
1. AIUM, *Practice Parameter for the Performance of an Ultrasound Examination of the Neonatal and Infant Spine*, revisión 2026, DOI: 10.1002/jum.70507. https://onlinelibrary.wiley.com/doi/pdfdirect/10.1002/jum.70507
2. AIUM, parámetro de columna neonatal/infantil (revisión 2026): indicaciones de estigmas cutáneos de riesgo, identificación del nivel del cono, filum, saco tecal, movilidad de raíces y limitaciones por osificación. https://www.aium.org/resources/practice-parameters/neonatal-spine
3. ACR, *Appropriateness Criteria: Suspected Appendicitis—Child*: estratificación clínica y ecografía inicial en escenarios apropiados; si la ecografía es equívoca/no diagnóstica y persiste sospecha, considerar RM o TC según contexto. https://acsearch.acr.org/docs/3105874/Narrative/
4. IDSA, *Guideline Update on Complicated Intra-abdominal Infections* (2024): ecografía como modalidad inicial sugerida en niños con sospecha de apendicitis; RM o TC tras estudio inicial no concluyente si persiste sospecha. https://www.idsociety.org/practice-guideline/intra-abdominal-infections/
5. ACR, *Appropriateness Criteria: Abdominal Pain—Child* (2026): ecografía abdominal como estudio inicial apropiado ante sospecha de invaginación; radiografía puede complementar cuando se evalúan complicaciones como obstrucción o perforación. https://acsearch.acr.org/list/TopicNarrativePdf?topicId=351

**Límites y decisiones de catálogo:** la ecografía abdominal pediátrica general continúa cubierta por el protocolo abdominal adaptable a los órganos realmente explorados; no se duplicó solo por edad. La invaginación y la apendicitis sí reciben plantillas separadas por sus preguntas clínicas y técnicas distintas. No se creó un Doppler pediátrico genérico: el catálogo no justifica agrupar territorios vasculares pediátricos distintos bajo una sola plantilla. La plantilla no reemplaza evaluación clínica, experiencia pediátrica ni protocolos de comunicación urgente.


## Tanda 57 — Píloro y tracto urinario pediátrico

Se añadieron dos protocolos dirigidos tras revisar el catálogo activo. La ecografía renal/vesical genérica existente no contenía los elementos pediátricos necesarios para documentar anomalías congénitas, dilatación prenatal, parénquima por edad, uréteres, vejiga y momento posnatal; se conserva sin alteración para sus usos generales.

### 1. Estenosis hipertrófica del píloro
- `a7b8c901-3d2e-4f60-8a10-000000000001`: protocolo dinámico para lactantes con evaluación de grosor muscular (excluyendo mucosa), longitud del canal, morfología, apertura y paso del contenido durante observación. Se evita el diagnóstico por una sola medida y se advierte sobre pilorospasmo, prematuridad, edad/peso y limitaciones técnicas. Los umbrales publicados varían entre protocolos; la interpretación debe combinar mediciones y dinámica.

### 2. Tracto urinario pediátrico
- `a7b8c901-3d2e-4f60-8a10-000000000002`: protocolo para anomalías prenatales, dilatación pielocalicial, ITU febril/atípica y sospecha de obstrucción. Incluye longitud renal, parénquima, pelvis/cálices, uréteres, vejiga y residuo cuando sea factible; documenta hidratación, edad y momento posnatal. Se aclara que la ecografía no confirma/excluye por sí sola reflujo vesicoureteral ni mide función diferencial.

### Fuentes externas contrastadas
1. SoR/BMUS, *Guidelines for Professional Ultrasound Practice*, revisión 8, diciembre de 2025, sección de tracto gastrointestinal pediátrico: técnica dinámica y mediciones del píloro, evaluación de invaginación y apéndice. https://www.bmus.org/media/resources/2025-SoR-and-BMUS-guidelines-9th-Ed-FINAL.pdf
2. Canadian Association of Radiologists, *Pediatric Imaging Referral Guideline* (2024): ecografía inicial para sospecha de estenosis pilórica; indicaciones de imagen urinaria en ITU febril, anomalías y sospecha de obstrucción. https://journals.sagepub.com/doi/full/10.1177/08465371241296820
3. ESR Essentials / European Society of Paediatric Radiology, *renal imaging in children—practice recommendations* (2025/2026): valoración de tamaño, parénquima, sistema colector, uréteres y vejiga en dilatación pielocalicial; limitaciones del estudio neonatal muy precoz y necesidad de individualizar pruebas adicionales. https://pmc.ncbi.nlm.nih.gov/articles/PMC13086778/
4. AIUM, *Practice Parameter for the Performance of an Ultrasound Examination of the Abdomen and/or Retroperitoneum*: evaluación renal y vesical, medición renal longitudinal, corteza, sistema colector y evaluación intestinal pediátrica con sonda lineal/compresión graduada. https://onlinelibrary.wiley.com/doi/10.1002/jum.15874
5. Starship Children's Hospital, protocolo de ecografía para sospecha de estenosis pilórica (2023; revisión periódica vencida en 2025): referencia técnica institucional para preparación, posición, ventana, evaluación dinámica y mediciones. Se usa como apoyo técnico, no como guía normativa vigente. https://media.starship.org.nz/ultrasound-pyloric-stenosis/US_1165_US_Assessment_for_Suspected_Pyloric_Stenosis.pdf

**Límites:** no se creó un Doppler renal pediátrico dentro de esta tanda: el estudio vascular renal es una pregunta hemodinámica específica y permanece separado. No se asignan automáticamente grados de hidronefrosis, reflujo, profilaxis ni calendarios de seguimiento sin sistema de clasificación, contexto clínico y protocolo local.


## Tanda 58 — Escroto agudo frente a Doppler escrotal no urgente

La plantilla escrotal activa anterior agrupaba varicocele, patología epididimaria, lesiones y torsión, mezclando un estudio no urgente con una emergencia tiempo-dependiente. Se separa el protocolo urgente y se limita la plantilla previa a indicaciones no urgentes. No se interpreta un Doppler con flujo conservado como exclusión de torsión.

### 1. Escroto agudo / sospecha de torsión
- `b8c9d012-4e3f-4a61-9b20-000000000001`: nueva plantilla urgente bilateral comparativa. Incluye posición y eje testicular, perfusión con ajustes de bajo flujo, evaluación espectral cuando sea posible, epidídimos y cordones hasta región inguinal, búsqueda del signo del remolino y signos secundarios. Exige comunicar hallazgos sospechosos y explicita que el estudio no debe retrasar valoración/intervención quirúrgica; flujo arterial conservado no excluye torsión parcial, intermitente o precoz.

### 2. Doppler escrotal no urgente
- `82d7daa2-f751-4fce-a535-7d7c9e6ca697`: se redefine el alcance como estudio no urgente de varicocele, epidídimo, hidrocele y lesiones. Se retiran la torsión y las frases que podían inducir a descartar una urgencia con un estudio rutinario. Se conserva el UUID para referencias históricas.

### Fuentes externas contrastadas
1. ACR, *Appropriateness Criteria: Acute Onset of Scrotal Pain—Without Trauma, Without Antecedent Mass*, revisión 2024: ecografía escrotal y Doppler dúplex son estudios iniciales usualmente apropiados en adulto o niño cuando la imagen está indicada. https://acsearch.acr.org/docs/69363/Narrative
2. AIUM, *Practice Parameter for the Performance of Scrotal Ultrasound Examinations*, revisión 2025, DOI 10.1002/jum.70127: evaluación bilateral, epidídimo y cordón según indicación; Doppler color/power y espectral requerido ante dolor escrotal agudo, con ajustes comparables y documentación del flujo arterial y venoso. https://onlinelibrary.wiley.com/doi/10.1002/jum.70127
3. European Association of Urology, *Guidelines on Paediatric Urology — Acute Scrotum*: el Doppler es dependiente del operador y puede mostrar flujo arterial engañosamente conservado en torsión parcial/intermitente; la sospecha clínica alta requiere tratamiento urgente y la ecografía no debe retrasarlo. https://uroweb.org/guidelines/paediatric-urology/chapter/acute-scrotum
4. Royal Children's Hospital Melbourne, *Clinical Practice Guideline: Acute scrotal pain or swelling*: valoración quirúrgica no debe retrasarse por investigaciones; una ecografía negativa no elimina por completo la posibilidad de torsión. https://www.rch.org.au/clinicalguide/guideline_index/Acute_scrotal_pain_or_swelling/

**Límites:** ACR contempla adultos y niños en el escenario de dolor escrotal agudo; la separación aquí es por urgencia y objetivo clínico, no porque exista un protocolo pediátrico universal distinto. En pacientes con sospecha clínica alta, la conducta quirúrgica prima sobre la obtención de imágenes. El estudio ecográfico no debe utilizarse como autorización para demorar exploración cuando esté indicada.


## Tanda 59 — Torsión anexial/ovárica: ecografía pélvica urgente

La plantilla pélvica transabdominal existente es general y la transvaginal ginecológica describe masas anexiales, pero ninguna estructura el protocolo urgente para sospecha de torsión anexial. Se incorpora una plantilla específica, aplicable según edad y contexto; en niñas/prepuberales se prioriza el abordaje transabdominal y la vía transvaginal no se presupone.

### 1. Sospecha de torsión anexial/ovárica
- `b8c9d013-4e3f-4a61-9b20-000000000001`: nuevo protocolo urgente. Documenta tamaño y volumen de ambos ovarios, posición, edema estromal, distribución periférica de folículos, lesiones asociadas, pedículo/signo del remolino, perfusión arterial y venosa comparativa y líquido libre. Advierte que el flujo Doppler conservado no excluye torsión parcial o intermitente y exige comunicación/valoración urgente ante sospecha clínica alta.

### Fuentes externas contrastadas
1. ACR, *Appropriateness Criteria: Acute Pelvic Pain in the Reproductive Age Group*: ecografía pélvica y Doppler son estudios iniciales apropiados cuando se sospecha etiología ginecológica; la modalidad/abordaje depende de embarazo y contexto clínico. https://acsearch.acr.org/docs/69503/Narrative/
2. American Academy of Pediatrics, *Factors Associated With Delay in Care for Children and Adolescents With Adnexal Torsion*, Pediatrics 2025: la ecografía transabdominal es la modalidad inicial en población pediátrica/adolescente; el flujo Doppler aislado no debe dirigir la decisión porque puede conservarse en torsión confirmada. https://publications.aap.org/pediatrics/article/155/3/e2024069823/201011/Factors-Associated-With-Delay-in-Care-for-Children
3. Nationwide Children's Hospital, *Ovarian Torsion Clinical Pathway* (2023): evaluación urgente, ecografía pélvica con Doppler y consulta ginecológica cuando la sospecha clínica o los hallazgos son preocupantes. https://www.nationwidechildrens.org/-/media/nch/for-medical-professionals/clinical-pathways/ovarian-torsion-mass_clinical-pathway.ashx

**Límites:** la plantilla estructura el informe, no establece por sí sola el diagnóstico ni excluye torsión. Los hallazgos Doppler deben integrarse con morfología, pedículo, clínica y valoración especializada. No se prescribe vía transvaginal en menores ni se recomienda retrasar consulta/intervención para completar imágenes.


## Tanda 60 — Doppler específico del injerto renal

La revisión del Doppler renal identificó que el catálogo ya distinguía las arterias renales nativas del estudio mesentérico y del acceso de hemodiálisis, pero no tenía un protocolo específico para el injerto renal. No se amplió la plantilla de arterias renales nativas: la anatomía quirúrgica, las anastomosis, los vasos receptores y el espectro de complicaciones del trasplante requieren una adquisición y documentación propias.

### 1. Injerto renal y anastomosis vasculares
- `c6d4e2a1-9f73-4b85-a2c1-6e8f0d3b7a91`: nueva plantilla activa para evaluación del injerto. Incluye confirmación de anatomía quirúrgica y comparación temporal; modo B y perfusión global; arterias principales y anastomosis, vena renal, vasos ilíacos receptores, arterias intrarrenales de polos superior/medio/inferior, sistema colector, vejiga y colecciones periinjerto. Registra PSV por segmentos, relación con vaso receptor solo cuando se calcula, RI/tiempo de aceleración cuando proceda y hallazgos de trombosis, estenosis, pseudoaneurisma, fístula arteriovenosa o alteración de perfusión.
- Se evita imponer un umbral Doppler único de estenosis del injerto: los criterios publicados varían entre centros y dependen de la anatomía, el tiempo posoperatorio, la comparación con segmentos/estudios previos y la validación del laboratorio. Un RI aislado no diagnostica rechazo ni identifica por sí solo la causa de disfunción.
- La plantilla exige comunicación urgente de compromiso vascular potencialmente amenazante para el injerto y deja explícitas las limitaciones del estudio; la imagen no debe sustituir la valoración del equipo de trasplante.

### Fuentes externas contrastadas
1. AIUM, *Practice Parameter for the Performance of an Ultrasound Examination of Solid Organ Transplants*, revisión 2024, DOI 10.1002/jum.16563: anatomía del injerto, evaluación en escala de grises, arteria(s) y vena renal, anastomosis, vasos ilíacos, arterias intrarrenales y documentación de parámetros Doppler. https://onlinelibrary.wiley.com/doi/10.1002/jum.16563
2. IAC, *Standards and Guidelines for Vascular Testing Accreditation* (publicado en abril de 2025), sección 5.9.4B: documentación mínima específica del injerto, arteria donante, anastomosis, arteria transplantada proximal/distal, vasos parenquimatosos y vena renal/anastomosis. https://intersocietal.org/wp-content/uploads/2025/04/IACVascularTestingStandards2025.pdf
3. European Association of Urology, *Guidelines on Renal Transplantation*: Doppler color como estudio para sospecha de estenosis arterial del injerto; ante resultado indeterminado, considerar angio-RM o angio-TC según el contexto. Los umbrales descritos en la guía no se convierten aquí en criterio automático universal. https://uroweb.org/guidelines/renal-transplantation/chapter/the-guideline
4. *Vascular and lymphatic complications after renal transplant* (2025/2026): describe la variabilidad de criterios Doppler entre centros y la necesidad de integrar PSV, gradiente, turbulencia y morfología distal, evitando diagnosticar estenosis por una sola cifra. https://pmc.ncbi.nlm.nih.gov/articles/PMC12602614/

**Límites y decisiones de catálogo:** el Doppler de arterias renales nativas conserva su plantilla independiente; el nuevo estudio no se mezcla con ecografía renal pediátrica general ni con Doppler de fístula de hemodiálisis. La plantilla no diagnostica rechazo, no sustituye biopsia ni función renal y no establece umbrales/intervenciones universales. Los criterios cuantitativos deben validarse en el laboratorio y en el equipo de trasplante.


## Tanda 61 — Sistema mesentérico y separación de vigilancia TIPS

Se revisaron las plantillas activas de Doppler mesentérico y hepatoportal frente a los estándares de documentación vascular y la guía EASL 2025. La decisión fue mantener el Doppler mesentérico como un protocolo arterial visceral único con ramas específicas para enfermedad fija y compresión dinámica celíaca, pero separar la vigilancia de TIPS del estudio hepatoportal nativo.

### 1. Doppler arterial mesentérico
- `f1a0c001-0001-4000-8000-000000000004`: se amplía la cobertura documentada para incluir aorta adyacente, tronco celíaco, AMS, AMI, arteria hepática como referencia cuando proceda y stents por segmentos (vaso nativo proximal, stent proximal/medio/distal y vaso nativo distal).
- Se explicitan ángulo Doppler ≤60°, PSV/EDV, espectros distales y documentación de segmentos no valorables.
- La compresión dinámica del tronco celíaco se evalúa con maniobras respiratorias y, si está incluido en el protocolo local, cambios de posición. Se distingue de la enfermedad aterosclerótica fija; no se diagnostica síndrome del ligamento arcuato por una velocidad aislada ni se extrapolan criterios de estenosis fija a un patrón dinámico.
- No se introducen puntos de corte universales: las mediciones deben interpretarse con criterios validados por el laboratorio, preparación y técnica documentadas.

### 2. Sistema hepatoportal nativo
- `31c80c09-b910-4217-8cf0-022388912062`: se limita al estudio hepatoportal nativo. Se amplía la adquisición a porta extrahepática e intrahepática, venas esplénica y mesentérica superior, venas hepáticas derecha/media/izquierda, cava, parénquima hepático, ascitis y colaterales/shunts espontáneos.
- Se elimina la vigilancia intrastent de TIPS de esta plantilla. No se estima el gradiente portosistémico invasivo con Doppler ni se infiere presión portal/gravedad a partir de una sola velocidad.

### 3. Vigilancia de TIPS
- `c6d4e2a2-9f73-4b85-a2c1-6e8f0d3b7a91`: nueva plantilla activa para control basal y vigilancia de derivación portosistémica intrahepática transyugular. Registra vena porta de entrada, ramas derecha/izquierda, extremo portal, segmento medio y extremo hepático del stent, vena hepática de salida, cava y comparación con estudios previos.
- La impresión integra velocidades por segmento, dirección del flujo portal, turbulencia, cambios temporales y limitaciones; no diagnostica disfunción por una cifra aislada ni calcula el gradiente invasivo.
- Ante sospecha clínica o Doppler anormal, se indica comunicación con hepatología/radiología intervencionista y consideración de venografía con medición del gradiente según valoración especializada. Se incorpora como referencia de vigilancia EASL 2025 (Doppler 4–6 semanas tras creación y luego cada 6 meses o ante sospecha), sin convertir el calendario en recomendación automática individual.

### Fuentes externas contrastadas
1. IAC, *Standards and Guidelines for Vascular Testing Accreditation*, publicado abril de 2025, sección 5B: distingue los sistemas viscerales mesentérico, hepatoportal, renal y trasplante renal; exige documentación de aorta adyacente, tronco celíaco, AMS, AMI y stents, con espectros/velocidades en los sitios definidos por protocolo. https://intersocietal.org/wp-content/uploads/2025/04/IACVascularTestingStandards2025.pdf
2. IAC, *Standards and Guidelines for Vascular Testing Accreditation* (2024), sección 5.9.2B: detalla la documentación del sistema hepatoportal (porta extra e intrahepática, venas hepáticas, cava, parénquima, colaterales y espectros portal, esplénico, mesentérico, hepáticos y cava) y los segmentos de medición específicos del TIPS. Se utiliza como referencia técnica complementaria junto al estándar IAC 2025. https://intersocietal.org/wp-content/uploads/2024/09/IACVascularTestingStandards2024.pdf
3. EASL, *Clinical Practice Guidelines on TIPS*, Journal of Hepatology, 2025; 83:177–210: Doppler como primera evaluación de posible disfunción, angiografía y medición del gradiente cuando exista sospecha clínica o ecográfica; vigilancia Doppler recomendada a las 4–6 semanas y después cada 6 meses o ante sospecha. https://www.journal-of-hepatology.eu/article/S0168-8278%2825%2900066-2/fulltext
4. Boike et al., *North American Practice-Based Recommendations for Transjugular Intrahepatic Portosystemic Shunts in Portal Hypertension*, Clinical Gastroenterology and Hepatology, 2022: cambios de dirección portal, velocidades anormales en TIPS y recurrencia de complicaciones de hipertensión portal como motivos para considerar venografía/manometría, individualizando la decisión. https://www.cghjournal.org/article/S1542-3565%2821%2900749-7/fulltext

**Límites y decisiones de catálogo:** el Doppler mesentérico conserva una plantilla porque el territorio arterial se evalúa como examen visceral, pero sus indicaciones fijas, dinámicas y post-stent tienen ramas de adquisición explícitas. El sistema hepatoportal nativo y la vigilancia intrastent de TIPS sí quedan en plantillas distintas por requerir mapas vasculares y preguntas clínicas diferentes. No se prescriben umbrales universales ni intervención automática; el Doppler es una prueba de evaluación/seguimiento y no reemplaza la confirmación hemodinámica invasiva cuando está indicada.

## Tanda 62 — Separación de aorta abdominal e IVC

La revisión del catálogo activo encontró una plantilla que mezclaba la medición de aneurisma de aorta abdominal con la evaluación de trombosis de vena cava inferior, y otra plantilla de cava que mezclaba permeabilidad/obstrucción con inferencias de congestión sistémica basadas en diámetro y colapso respiratorio. Se separan las preguntas clínicas y se limita cada protocolo a la información que puede documentar.

### 1. Aorta abdominal: cribado y vigilancia de aneurisma
- `27197223-6aeb-49b9-8484-5723e14129a7`: se conserva el UUID histórico, pero se redefine como **Ecografía de Aorta Abdominal (Cribado y Vigilancia de Aneurisma)**. Se retira la valoración de cava y trombosis venosa.
- La adquisición documenta aorta suprarrenal/yuxtarrenal cuando sea visible e infrarrenal proximal, media y distal; registra diámetros máximo anteroposterior y transversal externos, medidos perpendicularmente al eje, el nivel anatómico, la extensión longitudinal, la morfología y las ilíacas comunes visibles.
- Se corrige la clasificación: diámetro ≥3,0 cm cumple criterio ecográfico de AAA; se elimina la categoría errónea «ectasia 3–4 cm». Se mantiene el dato de dilatación subaneurismática de 2,5–2,9 cm separado de aneurisma.
- Se incorporan intervalos de vigilancia como referencia de ACC/AHA 2022, diferenciados por diámetro y sexo, pero no como seguimiento automático. Si la ecografía es insuficiente o hay síntomas/sospecha de complicación, se indica valoración clínica y TC/angio-TC según contexto; la ecografía no excluye rotura.

### 2. Vena cava inferior: permeabilidad y obstrucción
- `46b4e3b1-18b4-47d9-b812-f9489d667b24`: se conserva el UUID histórico y se redefine como **Eco-Doppler de Vena Cava Inferior (Permeabilidad y Obstrucción)**.
- Se documentan segmentos visualizados, material intraluminal, calibre, permeabilidad, flujo color/espectral, dirección, tributarias relevantes, extensión hacia venas renales/hepáticas/ilíacas, colaterales y limitaciones.
- Se elimina la inferencia automática de congestión venosa sistémica a partir de diámetro >2,1 cm, colapso <50% o relación cava/aorta. Las maniobras respiratorias quedan como dato descriptivo, no como estimación aislada de presión auricular derecha.
- Se explicita que la cava y las venas ilíacas profundas no suelen poder evaluarse mediante compresión directa fiable; la valoración depende de modo B y Doppler color/espectral, y la visualización puede estar limitada por gas intestinal/profundidad. Ante estudio no concluyente o necesidad de definir extensión, considerar TC/RM venosa según contexto.

### Fuentes externas contrastadas
1. AIUM, *Practice Parameter for the Performance of Diagnostic and Screening Ultrasound of the Abdominal Aorta in Adults*, revisión 2025: criterios de indicación, medición externa-externa, AAA ≥3 cm y vigilancia ecográfica por diámetro. https://onlinelibrary.wiley.com/doi/10.1002/jum.70167
2. ACC/AHA, *2022 Guideline for the Diagnosis and Management of Aortic Disease*: medición reproducible perpendicular al eje del flujo; vigilancia ecográfica cada 3 años para AAA 3,0–3,9 cm, anual para varones 4,0–4,9 cm y mujeres 4,0–4,4 cm, y cada 6 meses para varones ≥5,0 cm y mujeres ≥4,5 cm; TC si la ecografía no define adecuadamente el aneurisma. https://pmc.ncbi.nlm.nih.gov/articles/PMC9876736/
3. Society for Vascular Surgery, *Patients with Abdominal Aortic Aneurysm*: vigilancia según diámetro, derivación a cirugía vascular al diagnóstico y TC ante AAA sintomático. https://vascular.org/node/87
4. Sloves & Almeida, *Venous duplex ultrasound protocol for iliocaval disease*, J Vasc Surg Venous Lymphat Disord, 2018;6(6):748–757: protocolo dúplex de venas ilíacas/VCI con escala de grises, Doppler color y Doppler pulsado. https://pubmed.ncbi.nlm.nih.gov/30336903/
5. *Imaging of inferior vena cava normal variants, anomalies and pathologies, Part 2: Acquired*, 2023: utilidad del Doppler para flujo, estenosis y oclusión de VCI, y limitaciones por gas/profundidad; TC contrastada como modalidad de referencia frecuente para caracterización anatómica. https://pmc.ncbi.nlm.nih.gov/articles/PMC10730449/
6. *Considerations for Imaging the Inferior Vena Cava (IVC) with/without IVC Filters*, 2016: limitaciones de visualización ecográfica de la cava y necesidad de correlación con otras modalidades en casos seleccionados. https://pmc.ncbi.nlm.nih.gov/articles/PMC4862858/

**Límites y decisiones de catálogo:** no se creó una plantilla adicional para una pregunta ya cubierta; se especializaron dos plantillas activas que tenían alcance mezclado, conservando sus UUID para compatibilidad histórica. Esta tanda no incorpora vigilancia post-EVAR, que requiere un protocolo separado con evaluación del saco, endofugas y segmentos del injerto si se incorpora al catálogo. Tampoco convierte la ecografía de cava en estudio de presión auricular derecha/congestión cardíaca; esa pregunta pertenece a protocolos hemodinámicos cardíacos específicos.

## Tanda 63 — Vigilancia ecográfica post-EVAR

- Se buscó en las 101 plantillas US previas y no existía un protocolo específico de vigilancia de endoprótesis aórtica abdominal. La ecografía de aorta nativa no era adecuada para representar el seguimiento de un injerto.
- Se añade `e7b6a914-3c82-4d5f-9a61-2f8c7b0d5e43`: **Eco-Doppler de Vigilancia Post-EVAR (Endoprótesis Aórtica Abdominal)**, activo y limitado a EVAR infrarrenal estándar.
- La técnica contempla saco excluido, cuello y sellos visibles, cuerpo del injerto, ramas ilíacas, Doppler color/espectral con ajustes para flujo lento y CEUS cuando esté disponible. Exige comparación con el estudio basal, preferiblemente usando la misma modalidad y método de medición.
- Los hallazgos registran diámetro del saco y cambio en milímetros, sospecha/presencia de endofuga, patrón/localización, ramas y limitaciones. La tipificación I/II/III se deja como probable solo cuando el origen pueda sustentarse; no se fuerza una clasificación ecográfica incierta.
- Se advierte que dúplex no valora de forma fiable solapamiento, longitud de sellado ni toda la geometría del dispositivo; no reemplaza la angio-TC temprana. La ausencia de endofuga en dúplex no la excluye.
- Se condiciona la escalada a angio-TC multifásica o CEUS si sospecha, crecimiento del saco, alteración de rama o estudio limitado; endofuga tipo I/III sospechada, deterioro del sellado o crecimiento significativo requieren comunicación prioritaria con cirugía vascular. No se prescribe reintervención ni calendario automático.
- Se excluyen EVAR fenestrado/ramificado, chimeneas y tecnologías complejas: requieren seguimiento individualizado y evaluación de ramas renales/viscerales.

### Fuentes externas contrastadas
1. Wanhainen A, et al. *ESVS 2024 Clinical Practice Guidelines on the Management of Abdominal Aorto-Iliac Artery Aneurysms*. Eur J Vasc Endovasc Surg. 2024;67:192–331. DOI: 10.1016/j.ejvs.2023.11.002. Recomienda angio-TC temprana dentro de 30 días para evaluar endofuga, solapamiento y longitud de sellado; el dúplex puede evaluar endofuga y permeabilidad de ramas, pero no mide bien solapamiento, longitud de sellado ni acodamiento. Estratifica el seguimiento por riesgo y evolución del saco; endofuga directa tipo I/III, deterioro del sellado o crecimiento >10 mm se consideran fallo de EVAR y requieren evaluación para intervención secundaria. https://doi.org/10.1016/j.ejvs.2023.11.002
2. NICE NG156, *Abdominal aortic aneurysm: diagnosis and management*, sección 1.7: recomienda programa de vigilancia individualizado por riesgo; considerar angio-TC o dúplex para diámetro del saco y acodamiento de ramas; usar angio-TC si se sospecha endofuga (CEUS si está contraindicada) y no excluir endofuga basándose solo en dúplex color negativo. https://www.nice.org.uk/guidance/ng156/chapter/Recommendations
3. Society for Vascular Surgery, *Abdominal Aortic Aneurysm Clinical Practice Guidelines*, recomendaciones de vigilancia postoperatoria: imagen basal durante el primer mes con TC contrastada y dúplex color; controles posteriores según endofuga y evolución del saco. https://vascular.org/sites/files/2022-02/SVS_Guideline_AAA_Slides_0.pdf

**Límite de validación:** la plantilla es un informe dúplex para EVAR estándar; no pretende reemplazar CTA, CEUS, angiografía ni la decisión del equipo vascular. No se extrapolan criterios de EVAR complejo a dispositivos infrarrenales estándar.


## Tanda 64 — Separación de accesos de hemodiálisis y bypass infrainguinal

La plantilla histórica de acceso de hemodiálisis combinaba fístula nativa e injerto protésico. Aunque ambos son accesos arteriovenosos para diálisis, difieren en anatomía, configuración y distribución habitual de lesiones. Además, la vigilancia de un bypass arterial de extremidad no debe confundirse con la evaluación de un acceso de hemodiálisis. Se desactiva la plantilla combinada, conservando su UUID para informes históricos, y se crean cuatro protocolos activos independientes.

### 1. Fístula arteriovenosa nativa (AVF)
- `a64f17c2-8b39-4d51-a2e7-8c6f5b4d3e21`: protocolo dedicado a maduración y disfunción de FAV nativa.
- Registra arteria de inflow, anastomosis, vena arterializada de salida, trayecto y drenaje central cuando corresponde; incluye diámetro, profundidad y longitud utilizable para canulación, flujo volumétrico con método/sitio documentados, estenosis, ramas accesorias, aneurisma/pseudoaneurisma, trombosis y perfusión distal/robo.
- La maduración no se declara a partir de un solo umbral ni sustituye la valoración clínica y de canulación.

### 2. Injerto protésico de hemodiálisis (AVG)
- `b75a28d3-9c40-4e62-b3f8-9d7e6c5b4a32`: protocolo propio para injerto protésico.
- Diferencia inflow arterial, anastomosis arterial, cuerpo protésico, anastomosis venosa y outflow; contempla estenosis intraprotésica o yuxtaanastomótica, trombosis, pseudoaneurisma, colección/infección y flujo volumétrico.
- No traslada la anatomía, distribución de lesiones ni criterios de una FAV nativa al AVG.

### 3. Bypass infrainguinal autógeno (vena)
- `c86b39e4-ad51-4f73-c4a9-0e8f7d6c5b43`: vigilancia específica del conducto venoso autólogo, desde inflow y anastomosis proximal a conducto completo, anastomosis distal y outflow.
- Integra ABI, comparación basal/temporal, velocidades y espectros por segmentos, lesión focal y flujo bajo, sin umbrales universales ni intervención basada en una cifra aislada.
- ACC/AHA 2024 considera razonable ABI+DUS a 1–3 meses, 6 y 12 meses y luego anual para bypass infrainguinal autógeno asintomático; la pauta se presenta como referencia de guía, no como calendario individual automático.

### 4. Bypass infrainguinal protésico
- `d97c40f5-be62-4085-d8b1-1f9a0e8d7c65`: plantilla separada para conducto protésico.
- Conserva el mapa anatómico de inflow, anastomosis proximal, cuerpo protésico, anastomosis distal y outflow, pero no asume el mismo rendimiento de vigilancia que en el bypass venoso.
- ACC/AHA 2024 señala que la efectividad de ABI+DUS rutinarios en bypass infrainguinal protésico sin síntomas nuevos es incierta; se evita recomendar un calendario universal.

### Decisiones clínicas transversales
- KDOQI 2019 prioriza monitorización clínica periódica tanto de AVF como de AVG. No recomienda angioplastia preemptiva de estenosis sin indicadores clínicos; para AVF la evidencia no permite recomendar vigilancia rutinaria adicional para mejorar permeabilidad y para AVG se sugiere no realizarla rutinariamente. Los hallazgos de imagen son complementarios y no deben activar intervención por sí solos.
- IAC 2025 exige identificar explícitamente tipo de fístula/injerto, inflow, anastomosis, outflow y velocidades/espectros; para bypass periférico exige documentar injerto y anastomosis y obtener mediciones en zonas anormales y distalmente.
- Se conserva la plantilla general de enfermedad arterial periférica para el estudio nativo segmentario; las cuatro nuevas plantillas resuelven preguntas específicas de maduración/disfunción de acceso o vigilancia post bypass.

### Fuentes externas contrastadas
1. Lok CE, et al. *KDOQI Clinical Practice Guideline for Vascular Access: 2019 Update*. Am J Kidney Dis. 2020;75(4 Suppl 2):S1–S164. Guideline 13 (monitorización y vigilancia AVF/AVG; recomendaciones 13.1–13.9). https://www.kidney.org/sites/default/files/2026-07/2019-kdoqi-guideline-vascular-access.pdf
2. Intersocietal Accreditation Commission (IAC). *Standards and Guidelines for Vascular Testing Accreditation*, publicado abril de 2025. Sección 3B: documentación arterial periférica y bypass con anastomosis; sección 3.10B: tipo de AVF/AVG, inflow, anastomosis, outflow y velocidades/espectros. https://intersocietal.org/wp-content/uploads/2025/04/IACVascularTestingStandards2025.pdf
3. Gornik HL, et al. *2024 ACC/AHA Guideline for the Management of Lower Extremity Peripheral Artery Disease*. J Am Coll Cardiol. 2024. Recomendaciones de seguimiento postrevascularización: ABI+DUS razonable para bypass infrainguinal autógeno; efectividad incierta para bypass protésico asintomático. DOI: 10.1016/j.jacc.2024.02.013. https://www.jacc.org/doi/full/10.1016/j.jacc.2024.02.013

**Límites:** los criterios de velocidad y flujo dependen del laboratorio, anatomía, configuración y contexto clínico; no se fijan puntos de corte universales. La plantilla no diagnostica maduración o fallo a partir de un parámetro aislado ni prescribe intervención. La vigilancia del bypass venoso no se extrapola al protésico, y ninguna de las dos se extrapola a un acceso de hemodiálisis.


## Tanda 65 — Separación de TVP, reflujo venoso y mapeo de conducto para bypass

La revisión encontró tres preguntas clínicas que requieren protocolos diferenciados: trombosis/permeabilidad, reflujo crónico para enfermedad varicosa y cartografía preoperatoria de conducto venoso para bypass arterial. Se refinan las dos plantillas existentes y se incorpora una tercera específica de mapeo de safena.

### 1. TVP y permeabilidad
- `6e78f5f7-81b9-4db9-9ab4-2dfe5ccf7540`: se conserva como estudio de trombosis/permeabilidad profunda y superficial, sin mezclarlo con reflujo crónico.
- Se amplía la adquisición a venas musculares y superficiales sintomáticas según indicación; se detallan trombosis superficial, vena afectada, extensión y distancia del extremo del trombo a uniones profundas (safenofemoral/safenopoplítea).
- Se refuerza el Doppler espectral femoral común bilateral en estudios unilaterales y la extensión a territorio ilíaco ante trombo proximal o asimetría espectral. La compresión se documenta solo donde es anatómicamente posible y no está contraindicada.

### 2. Reflujo e insuficiencia venosa crónica
- `2f998190-8e21-402e-a71d-d4120b7d3403`: se mantiene activa, pero se renombra como **Eco-Doppler Venoso de Miembros Inferiores para Reflujo (Insuficiencia Venosa y Cartografía para Varices)**.
- Se aclara que su cartografía es para enfermedad varicosa/tratamiento venoso, no para seleccionar conducto de bypass arterial.
- Se refuerza posición dependiente (de pie si es posible), Valsalva en femoral común/unión safenofemoral y aumento distal en segmentos distales; se exige medir duración de reflujo con calipers y trazar la fuente.
- Se explicitan umbrales diferenciados de SVS/AVF/AVLS: >1 s en femoral común/femoral/poplítea y >0,5 s en safenas, tibiales, femoral profunda y perforantes. En perforantes en contexto CEAP C2, se considera además flujo hacia afuera >0,5 s y diámetro >3,5 mm; el diámetro aislado no diagnostica reflujo.

### 3. Mapeo preoperatorio de conducto venoso para bypass
- Se añade `e18d51a6-3b74-4c90-9d62-7f1a5b3c8e20`: **Eco-Doppler de Mapeo Venoso Preoperatorio para Bypass Autólogo de Miembro Inferior**.
- Cartografía bilateral de safena mayor y menor y conductos alternativos solicitados: permeabilidad/compresibilidad, diámetro interno por niveles, profundidad, longitud continua disponible, trayecto, ramas, duplicación, tortuosidad, trombosis previa/cambios posflebíticos y segmentos no utilizables.
- La impresión informa disponibilidad anatómica y mediciones, pero no declara idoneidad quirúrgica definitiva por un diámetro aislado. El umbral de 3 mm utilizado en BEST-CLI no se convierte en regla universal.

### Fuentes externas contrastadas
1. IAC, *Standards and Guidelines for Vascular Testing Accreditation*, publicado abril de 2025, sección 4B: distingue dúplex de TVP/permeabilidad, reflujo y mapeo venoso; requiere compresión cuando sea posible, Doppler espectral, tiempo de reflujo, trazado de la fuente y documentación de diámetro/segmentos según protocolo. https://intersocietal.org/wp-content/uploads/2025/04/IACVascularTestingStandards2025.pdf
2. Gloviczki P, et al. *2023 SVS/AVF/AVLS Clinical Practice Guidelines for the Management of Varicose Veins of the Lower Extremities, Part II*. J Vasc Surg Venous Lymphat Disord. 2024;12:101670. DUS como prueba de elección; umbrales de reflujo diferenciados por territorio y posición dependiente y maniobras provocadoras. https://pmc.ncbi.nlm.nih.gov/articles/PMC11523430/
3. Gornik HL, et al. *2024 ACC/AHA Guideline for the Management of Lower Extremity Peripheral Artery Disease*. Circulation. 2024;149:e1313–e1410. Recomienda mapeo ecográfico de safena mayor en CLTI candidata a revascularización; el mapeo documenta permeabilidad, diámetro, longitud y ramas/trombosis, y puede incluir safena menor y venas de miembro superior como conductos alternativos. DOI: 10.1161/CIR.0000000000001251. https://www.ahajournals.org/doi/full/10.1161/CIR.0000000000001251

**Límites:** TVP aguda, reflujo crónico y mapeo de conducto son exámenes con indicaciones, posición, maniobras y resultados distintos. No se usa una plantilla de reflujo para excluir TVP, ni el mapeo preoperatorio determina por sí solo la selección final del conducto. No se imponen diámetros mínimos universales ni se recomienda una intervención desde el informe.


## Tanda 66 — TVP de miembro superior y mapeo preoperatorio para acceso de hemodiálisis

La revisión distingue el dúplex de trombosis/permeabilidad de miembro superior, la cartografía preoperatoria para crear un acceso arteriovenoso y el estudio de una FAV/AVG ya creada. Son preguntas clínicas y protocolos diferentes; no se reutiliza la plantilla de TVP para seleccionar venas ni la de maduración para el mapeo preoperatorio.

### 1. TVP y permeabilidad de miembro superior
- Se conserva el UUID `00375965-157a-4ffb-a546-b9316f947640` y se amplía la técnica a yugular interna, subclavia, axilar, braquiales, cefálica y basílica; venas del antebrazo según indicación.
- Se explicita que la compresión se realiza solo donde sea anatómicamente posible; en subclavia/segmentos centrales se valoran color y espectro. En estudios unilaterales se comparan espectros subclavios derecho e izquierdo.
- Se incorporan contexto de catéter/PICC y electrodos, trombosis asociada, colaterales y signos indirectos de obstrucción central. Se advierte que la ecografía no visualiza adecuadamente todo el territorio braquiocefálico/cava superior y no excluye obstrucción central cuando este no es evaluable.

### 2. Mapeo preoperatorio para acceso de hemodiálisis
- Se añade `2d8b7a61-4c93-4e20-9f15-6a7b8c9d0e31`: **Eco-Doppler de Mapeo Venoso Preoperatorio para Acceso de Hemodiálisis (FAV/AVG)**.
- Cartografía por separado de cefálica, basílica, mediana cubital/perforante, braquiales y axilar, con medidas segmentarias de diámetro interno, profundidad, distensibilidad con torniquete, longitud continua utilizable, trayecto, ramas, variantes, trombosis y cambios de pared.
- Incluye antecedentes que modifican la planificación (PICC/CVC, marcapasos/electrodos, venopunciones, cirugía y accesos previos) y evaluación arterial dirigida de inflow cuando esté solicitada/protocolizada, sin presentarla como estudio arterial completo.
- No fija un diámetro mínimo universal ni declara aptitud quirúrgica por una medida aislada. La sospecha de enfermedad central se señala como limitación ecográfica y puede requerir venografía/otra modalidad.

### Fuentes externas contrastadas
1. ACR–AIUM–SRU. *Practice Parameter for the Performance of Ultrasound Vessel Mapping Prior to Dialysis Access Creation*. Parámetros de mapeo venoso: trayecto cefálico/basílico, compresibilidad, permeabilidad, diámetro interno, profundidad, longitud y distensión con torniquete. https://onlinelibrary.wiley.com/doi/10.1002/jum.15876
2. IAC. *Standards and Guidelines for Vascular Testing Accreditation*, abril de 2025, sección 4.7.4B–4.7.6B: cobertura del dúplex venoso de miembro superior, espectros subclavios bilaterales en estudio unilateral y requisitos de mapeo venoso (permeabilidad y diámetro). https://intersocietal.org/wp-content/uploads/2025/04/IACVascularTestingStandards2025.pdf
3. Lok CE, et al. *KDOQI Clinical Practice Guideline for Vascular Access: 2019 Update*. Recomendaciones 7.3–7.6: mapeo ecográfico selectivo según riesgo, venografía si se sospecha estenosis central y ausencia de diámetro mínimo universal; vasos <2 mm requieren evaluación cuidadosa de calidad/factibilidad. https://www.kidney.org/sites/default/files/2026-07/2019-kdoqi-guideline-vascular-access.pdf
4. *Hemodialysis Access: US for Preprocedural Mapping and Evaluation of Maturity and Access Dysfunction*. Radiographics. 2023. Técnica de mapeo arterial/venoso, posición, torniquete, mediciones y limitaciones de visualización central. https://pmc.ncbi.nlm.nih.gov/articles/PMC10772307/

**Límites:** el mapeo preoperatorio no diagnostica maduración ni disfunción de una fístula ya creada; el dúplex de TVP no sustituye la cartografía quirúrgica; la evaluación de venas centrales por ecografía es limitada. Los diámetros se informan como mediciones, no como decisión quirúrgica automática.


## Tanda 67 — Doppler arterial de miembro superior y diferenciación del robo vascular

Se revisa la plantilla de arterias nativas de miembros superiores y se crea un protocolo dedicado a isquemia distal asociada a acceso de hemodiálisis. La auditoría separa tres escenarios: enfermedad arterial nativa/robo subclavio, isquemia de mano relacionada con FAV/AVG y evaluación de maduración/disfunción del acceso.

### 1. Enfermedad arterial nativa y robo subclavio
- Se conserva `3019a003-6583-41cf-bf65-4e3e8bf189de`; se precisa el estudio de arterias subclavia, axilar y braquial, con radial/cubital y tronco braquiocefálico según indicación.
- Para sospecha de robo subclavio se documenta lesión subclavia proximal, presión interbraquial si disponible, dirección y patrón de flujo vertebral en reposo y respuesta a hiperemia reactiva si se realiza. Se distinguen patrón pre-robo, bidireccional y retrógrado completo, sin diagnosticar síndrome clínico por inversión vertebral aislada.
- Se excluye expresamente la isquemia distal asociada a FAV/AVG y el síndrome de salida torácica posicional, que requieren evaluación específica.

### 2. Isquemia distal asociada a acceso de hemodiálisis (DASS/DHIS)
- Se añade `c4e2b791-6f35-4a82-9d10-3b5c7e8f1a62`: **Eco-Doppler Arterial de Mano por Sospecha de Isquemia Distal Asociada a Acceso de Hemodiálisis (DASS/DHIS)**.
- Integra inflow, anastomosis/acceso cuando procede, arterias radial y cubital, arteria distal a anastomosis, arco palmar/digitales si accesibles, perfusión digital y respuesta hemodinámica con y sin compresión manual breve del acceso cuando sea segura y esté indicada.
- Se incluyen presiones digitales, índice dedo-brazo y pletismografía/PVR si disponibles; se diferencia enfermedad arterial fija de un componente hemodinámico relacionado con el acceso.
- Se actualizan las plantillas activas de FAV nativa y AVG para remitir al protocolo dedicado cuando exista sospecha de isquemia de mano.
- Se subraya que flujo retrógrado/bidireccional distal puede ser habitual y no confirma síndrome clínico ni justifica intervención por sí solo.

### Fuentes externas contrastadas
1. AIUM. *Practice Parameter for the Performance of Vascular Ultrasound for Postoperative Assessment of Hemodialysis Access, 2024 Revision*. J Ultrasound Med. 2024;43:E39–E49. Indicación ante síntomas de isquemia de mano/dedos; causas posibles (estenosis de inflow, enfermedad distal, colaterales, alto flujo); PVR con y sin compresión y compresión manual de la FAV para evaluar redistribución del flujo. https://onlinelibrary.wiley.com/doi/10.1002/jum.16549
2. Higgins MCS, et al. *ACR Appropriateness Criteria® Dialysis Fistula Malfunction*. J Am Coll Radiol. 2023;20:S382–S412. DASS/DHIS: dúplex y fistulografía/arteriografía para definir circuito y causas; inversión distal aislada no predice isquemia clínica; presión/índice digital y pletismografía pueden complementar. https://www.jacr.org/article/S1546144023006166/pdf
3. ACR–AIUM–SRU. *Practice Parameter for the Performance of Peripheral Arterial Ultrasound Using Color and Spectral Doppler*. Cobertura arterial de miembro superior (subclavia, axilar, braquial; radial/cubital según contexto), mediciones espectrales y evaluación provocadora dedicada si se sospecha salida torácica. https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=107&ReleaseId=2
4. IAC. *Standards and Guidelines for Vascular Testing Accreditation*, abril de 2025. Documentación de accesos de hemodiálisis: tipo de acceso, inflow, anastomosis, outflow, espectros/velocidades, volumen de flujo y documentación con/sin maniobras provocadoras si se evalúa robo. https://intersocietal.org/wp-content/uploads/2025/04/IACVascularTestingStandards2025.pdf

**Límites:** el flujo retrógrado distal a una FAV no equivale a DASS/DHIS; la prueba de compresión debe realizarse solo cuando sea segura y según protocolo; las mediciones fisiológicas digitales complementan, no reemplazan, la clínica. El robo subclavio se define por enfermedad proximal y alteración del flujo vertebral, no por el mismo protocolo usado para isquemia de mano por acceso. No se recomiendan procedimientos terapéuticos automáticos desde la plantilla.


## Tanda 68 — Síndrome de salida torácica: protocolos arterial y venoso independientes

Se revisó la cobertura existente de miembro superior y no había un protocolo dúplex dedicado de salida torácica. Se añadieron dos plantillas activas e independientes en US:
- **TOS arterial** — UUID `4f1d7a92-3c68-4b05-9e21-6a8f2d0c7b43`: estudio basal en neutro y maniobras posicionales protocolizadas; registra ángulo/posición, síntomas reproducidos, morfología espectral, reducción/abolición de señal, recuperación al volver a neutro y complicaciones arteriales estructurales (aneurisma, trombo, embolización).
- **TOS venoso** — UUID `5a2e8c13-7d49-4f60-a3b2-9c1e6d8f4a75`: evalúa trombosis axilosubclavia, permeabilidad/compresibilidad donde es posible, espectro/fasicidad, colaterales y cambios posicionales correlacionados con síntomas. Se explicita que la vena subclavia no debe comprimirse directamente y que los segmentos centrales pueden no ser evaluables.

Se conserva separado el Doppler arterial convencional de miembro superior (UUID `3019a003-6583-41cf-bf65-4e3e8bf189de`), que excluye maniobras TOS salvo solicitud/protocolo específico; el robo subclavio continúa siendo una pregunta distinta, centrada en lesión proximal y dirección del flujo vertebral. DASS/DHIS permanece como protocolo específico de acceso de hemodiálisis.

### Fuentes externas contrastadas
1. ACR. *ACR Appropriateness Criteria® Thoracic Outlet Syndrome*. La tabla separa variantes neurogénica, venosa y arterial; el dúplex de arteria y vena subclavias es usualmente apropiado para TOS vascular. La descripción técnica recoge evaluación en posición neutra y maniobras provocadoras, y la valoración arterial dinámica durante abducción. https://acsearch.acr.org/docs/3083061/Narrative/ (PDF narrativo: https://acsearch.acr.org/list/TopicNarrativePdf?topicId=200)
2. Society for Vascular Surgery. *Thoracic Outlet Syndrome*. Distingue manifestaciones arteriales (isquemia/embolización/aneurisma) y venosas (edema, congestión y trombosis por esfuerzo); describe el uso de dúplex arterial y venoso con maniobras provocadoras y advierte que la pérdida de pulso en Adson no basta para diagnosticar TOS. https://vascular.org/pmg/vascular-conditions/thoracic-outlet-syndrome
3. Bishop L, Bartlett M. * Doppler waveform analysis during provocative manoeuvres in the assessment for arterial thoracic outlet syndrome results in high false-positive rates*. (2021). Estudio observacional: alteraciones hemodinámicas significativas aparecieron también en participantes sanos; el Doppler provocador aislado puede producir falsos positivos. https://pmc.ncbi.nlm.nih.gov/articles/PMC8020236/
4. AIUM. *Practice Parameter for the Performance of Peripheral Arterial Ultrasound Using Color and Spectral Doppler*, revisión 2025. Incluye subclavia, axilar y braquial, y recomienda pruebas provocadoras ante sospecha de TOS. https://pmc.ncbi.nlm.nih.gov/articles/PMC13489646/

**Límites:** la compresión posicional o pérdida de señal no confirma por sí sola TOS clínico; correlacionar con síntomas, lateralidad, reproducibilidad y lesión anatómica. El dúplex puede no valorar completamente venas braquiocefálicas/cava superior. Trombosis axilosubclavia aguda, isquemia, aneurisma o embolización requieren comunicación y valoración clínica/vascular oportuna. No se generan decisiones terapéuticas automáticas.


## Tanda 69 — Plexo braquial y nervios periféricos: separación de protocolos neuromusculares

Se detectó que la plantilla cervical MSK agrupaba músculos cervicales, ganglios y raíces/plexo braquial, y que las plantillas MSK de codo y muñeca presentaban la evaluación neural como parte de un examen musculoesquelético general. Se corrigió el alcance conservando los UUID históricos:
- `80f19aea-cc0e-4a47-a61d-1aac15272a55`: renombrada a **Ecografía Musculoesquelética de Cuello (Músculos Cervicales)**. Ahora limita el examen a músculos/partes blandas; excluye plexo, ganglios y vasos.
- `6020281f-2216-46ed-bded-c7fe7d13e288`: renombrada a **Ecografía MSK de Codo (Tendones, Ligamentos y Bursa)**. La observación incidental del nervio cubital no equivale a un estudio de neuropatía.
- `a8ecebd3-e1d0-41c1-b4d9-d6fb16dd96a9`: renombrada a **Ecografía MSK de Muñeca y Mano (Tendones, Articulaciones y Partes Blandas)**. La observación neural incidental no reemplaza el estudio focal.

Se añadieron tres protocolos activos independientes:
1. **Ecografía Neuromuscular del Plexo Braquial**, UUID `6a8f2d0c-7b43-4f1d-9a21-3c5e7b8d0f42`: evaluación bilateral sistemática de componentes extraforaminales C5–T1, troncos, divisiones, cordones y ramas accesibles; ventanas supraclavicular, infraclavicular y axilar; medidas solo cuando reproducibles; hallazgos intrínsecos/extrínsecos y limitaciones explícitas. Se excluyen raíces intraforaminales/intraspinales y se reconoce el segmento retroclavicular no accesible.
2. **Ecografía Neuromuscular del Nervio Mediano en Túnel Carpiano**, UUID `7b9e3c14-8d52-4a60-b1f7-2e9c6d0a5f83`: área transversal en entrada del túnel (nivel pisiforme/tubérculo del escafoides), método de trazado, referencia proximal/relación si el laboratorio la valida, recorrido del nervio y variantes/causas estructurales (nervio bífido, arteria mediana persistente, masas, tenosinovitis).
3. **Ecografía Neuromuscular del Nervio Cubital en el Codo**, UUID `8c2f4d15-9e63-4b71-a2f8-3d0e7c1b6a94`: área transversal/diámetro en niveles reproducibles, localización de engrosamiento y evaluación dinámica durante flexoextensión para subluxación/dislocación; búsqueda de causas anatómicas asociadas.

### Fuentes externas contrastadas
1. Griffith JF. *Don't be perplexed by the plexus! A practical approach to brachial plexus ultrasound*. BJR Open. 2025;7(1):tzaf003. Describe anatomía, ventanas y protocolo sistemático, y limita la ecografía en raíces intraforaminales/intraspinales y espacio costoclavicular retroclavicular. https://pmc.ncbi.nlm.nih.gov/articles/PMC11951253/
2. Tawfik EA, et al. *Neuromuscular ultrasound of the brachial plexus: know-how, know-when*. Clinical Neurophysiology Practice. 2026;11:453–471. Presenta la ecografía como complemento de electrodiagnóstico y RM, con evaluación estructural del trayecto postganglionar accesible. https://pmc.ncbi.nlm.nih.gov/articles/PMC13320397/
3. ACR. *Appropriateness Criteria® Plexopathy*, actualización 2025. Para plexopatía braquial traumática o no traumática, RM dedicada del plexo suele ser apropiada como imagen inicial; ecografía de cuello no se considera estudio inicial apropiado en los escenarios generales de plexopatía. Esto justifica limitar la plantilla ecográfica a evaluación neuromuscular focal/adjunta y no presentarla como sustituto de RM. https://acsearch.acr.org/docs/69487/Narrative/
4. AIUM. *Practice Parameter for the Performance of the Musculoskeletal Ultrasound Examination*. J Ultrasound Med. 2023. Especifica evaluación neural preferentemente en eje corto, seguimiento del trayecto, maniobras dinámicas en túneles fibroóseos y evaluación de subluxación del nervio cubital. https://onlinelibrary.wiley.com/doi/10.1002/jum.16228
5. Shook SJ, et al. *Evidence-based guideline: Neuromuscular ultrasound for the diagnosis of ulnar neuropathy at the elbow*. Muscle Nerve. 2021. Recomienda medir área transversal o diámetro del nervio cubital para confirmar/localizar neuropatía (Level B). https://www.aanem.org/docs/default-source/documents/practice/evidence-based-guideline-nm-us-diagnosis-ulnar-neuropathy-elbow.pdf
6. Cartwright MS, et al. *Evidence-based guideline: Neuromuscular ultrasound for the diagnosis of carpal tunnel syndrome*. Muscle Nerve. 2012;46:287–293. La medición del área transversal del nervio mediano en muñeca puede ofrecerse como prueba diagnóstica (Level A); la ecografía también identifica anomalías estructurales y complementa electrodiagnóstico. https://www.aanem.org/docs/default-source/documents/nmus-for-dx-of-cts_reaffirmed.pdf

**Límites y criterios de interpretación:** no se fijan puntos de corte universales de área transversal ni grados de severidad electrofisiológica en las plantillas. Deben usarse técnica y valores de referencia validados localmente. La ecografía de plexo no evalúa raíces intraforaminales/intraspinales y no reemplaza RM cuando se sospecha avulsión, lesión traumática compleja o tumor; tampoco reemplaza automáticamente electrodiagnóstico. Las plantillas MSK de codo y muñeca quedan delimitadas a su pregunta musculoesquelética, sin eliminar la posibilidad de describir hallazgos neurales incidentales.

## Tanda 70 — Nervios periféricos de miembro inferior y separación de estudios MSK

La revisión de la cobertura ecográfica de cadera, rodilla, tobillo/pie y partes blandas encontró que la plantilla MSK de tobillo/pie incluía en el mismo protocolo nervio tibial/túnel tarsiano y neuroma de Morton, pese a que son preguntas diagnósticas neurales diferentes de la evaluación tendinosa, ligamentaria y articular. La plantilla MSK de cadera describía la región glútea/isquiotibial sin delimitar que no era un estudio del nervio ciático. Se mantuvieron los UUID históricos y se delimitaron los alcances.

Se añadieron cuatro plantillas activas independientes en US:
1. **Ecografía Neuromuscular del Nervio Ciático**, UUID `9d3f7a21-6b84-4c50-8e12-5a7b9c2d4f61`: segmento extrapelviano accesible desde región glútea/subglútea por muslo posterior hasta bifurcación visible; documenta profundidad, segmentos no evaluables y causas extrínsecas. No afirma evaluar el trayecto intrapélvico, raíces o plexo lumbosacro.
2. **Ecografía Neuromuscular del Nervio Fibular (Peroneo) Común**, UUID `a4e8c219-7d53-4b60-9f12-6c3a8e5d1b74`: trayecto poplíteo, cabeza/cuello fibular y división en ramas superficial/profunda cuando visible; mediciones con nivel y método explícitos, búsqueda de lesión, ganglión de articulación tibiofibular proximal y causas compresivas.
3. **Ecografía Neuromuscular del Nervio Tibial y Túnel Tarsiano**, UUID `b5f9d320-8e64-4c71-a023-7d4b9f6e2c85`: seguimiento proximal y distal del túnel, mediciones reproducibles, retináculo, vasos, variantes, masas y ramas plantares; sin umbral universal ni diagnóstico por medida aislada.
4. **Ecografía Neuromuscular de Nervios Interdigitales Plantares (Neuroma de Morton)**, UUID `c6a0e431-9f75-4d82-b134-8e5c0a7f3d96`: espacios intermetatarsianos, continuidad neural, maniobra de Mulder si tolerada y diferenciación explícita de bursitis intermetatarsiana.

Se delimitó además la plantilla **Ecografía MSK Tobillo/Pie** (UUID histórico `6f47d85b-f825-4fe5-b6be-f4a497e4c19a`) a tendones, fascia plantar, ligamentos y articulaciones; ya no clasifica neuropatía tibial ni neuroma interdigital. La plantilla **Ecografía Musculoesquelética de Cadera (Adulto)** (UUID `3ba683fb-3c1d-4f14-b453-2d8e95d2fb03`) aclara que no es un protocolo del nervio ciático. La ecografía MSK de rodilla se conserva como examen articular/periarticular; la evaluación focal del nervio fibular común se realiza mediante el protocolo dedicado.

### Fuentes externas contrastadas
1. **AIUM.** *Practice Parameter for the Performance of the Musculoskeletal Ultrasound Examination*. J Ultrasound Med. 2023. Recomienda seguimiento del nervio preferentemente en eje corto, exploración dinámica cuando sea pertinente y evaluación de atrapamientos en cuello fibular y túnel tarsiano; también advierte que la ecografía MSK regional puede ser completa o focal según la pregunta clínica. https://onlinelibrary.wiley.com/doi/10.1002/jum.16228
2. **The role of high-resolution ultrasound and MRI in the evaluation of peripheral nerves in the lower extremity.** 2023. Describe el protocolo anatómico y los hallazgos del ciático y fibular común, la dificultad de visualizar algunos segmentos profundos y la limitación de la ecografía para nervios intrapélvicos; RM/neurografía por RM es superior para segmentos profundos y algunas lesiones. https://pmc.ncbi.nlm.nih.gov/articles/PMC10668932/
3. **Peripheral nerve ultrasound: a survival guide for the practicing radiologist with updates.** 2024. Resume puntos de referencia, rastreo proximal/distal del trayecto, morfología, continuidad, neuroma, cicatriz y evaluación dinámica de nervios periféricos. https://link.springer.com/article/10.1186/s13089-024-00387-0
4. **Bordalo M.** *Imaging on the painful and compressed nerve: lower extremity*. 2025. Revisión de neuropatías compresivas del plexo lumbosacro y nervios femoral, obturador, ciático, fibular común y tibial; integra ecografía de alta resolución y neurografía por RM. https://link.springer.com/article/10.1007/s00264-025-06419-1
5. **Neuromuscular ultrasound in clinical practice: A review.** Describe el trayecto del nervio tibial, el túnel tarsiano y sus estructuras acompañantes, así como las limitaciones de visualización de algunos segmentos de la pierna. https://pmc.ncbi.nlm.nih.gov/articles/PMC6921231/
6. **Ultrasound assessment of selected peripheral nerves pathologies. Part II: Entrapment neuropathies of the lower limb.** Describe la vulnerabilidad del nervio fibular común en cuello fibular, la utilidad de medir y comparar el área transversal y los cambios estructurales asociados. https://pmc.ncbi.nlm.nih.gov/articles/PMC4603240/


7. **ACOEM / MTUS.** *Ankle and Foot Disorders* (actualización 2026), apartado de ecografía para síndrome del túnel tarsiano: no recomienda su uso diagnóstico rutinario inicial por evidencia insuficiente y baja confianza; reconoce posible utilidad selectiva como complemento en casos refractarios o para guiar intervenciones. Esta limitación se incorporó explícitamente en el protocolo tibial/túnel tarsiano para evitar presentarlo como prueba confirmatoria de primera línea. https://www.dir.ca.gov/dwc/DWCPropRegs/2026/MTUS-May/Ankle-Foot-Disorders.pdf

**Límites y criterios de interpretación:** no se introducen puntos de corte universales de área transversal ni grados electrodiagnósticos en estas plantillas. La medida debe consignar sitio anatómico, técnica y referencias locales. Una ecografía normal no excluye neuropatía. La ecografía no evalúa de forma fiable el trayecto intrapélvico profundo del ciático ni sustituye RM/neurografía cuando se sospecha lesión profunda, plexopatía, masa o lesión compleja. En el antepié, una imagen compatible con neuroma puede ser incidental y debe diferenciarse de bursitis intermetatarsiana y correlacionarse con síntomas. No se generan recomendaciones terapéuticas automáticas.



## Tanda 71 — Nervios periféricos adicionales de miembro superior e inferior

La revisión del catálogo US confirmó que ya existían protocolos separados para plexo braquial, nervio mediano, cubital, ciático, fibular común, tibial y nervios interdigitales plantares. No se creó un protocolo genérico de «nervios periféricos». Se añadieron cuatro exploraciones focales distintas, con indicaciones y trayectos anatómicos propios:

1. **Ecografía Neuromuscular del Nervio Radial y sus Ramas (Interóseo Posterior y Rama Superficial)**, UUID `1d4e7a90-2b61-4f83-9c15-7a2e6d0b4f91`: seguimiento desde brazo/surco espiral hasta bifurcación; ramas profunda/interósea posterior y superficial, con arcada de Frohse y salida fascial distal cuando sean accesibles. Diferenciada de la ecografía MSK de codo/muñeca.
2. **Ecografía Neuromuscular del Nervio Cutáneo Femoral Lateral (Meralgia Parestésica)**, UUID `2e5f8b01-3c72-4a94-ad26-8b3f7e1c5a02`: identificación alrededor de EIAS y ligamento inguinal, variantes de paso, segmento subcutáneo y divisiones visibles; no afirma evaluar el trayecto intrapélvico ni diagnostica por morfología aislada.
3. **Ecografía Neuromuscular del Nervio Sural (Pantorrilla Posterolateral y Tobillo)**, UUID `3f6a9c12-4d83-4ba5-be37-9c4a8f2d6b13`: rastreo distal-proximal por su pequeño calibre, relación con vena safena menor/Aquiles, variaciones de origen, neuroma y lesión posquirúrgica; separada del protocolo MSK tobillo/pie.
4. **Ecografía Neuromuscular del Nervio Safeno y Rama Infrapatelar**, UUID `4a7b0d23-5e94-4cb6-8f48-0d5b9e3a7c24`: canal aductor, salida distal y rama infrapatelar, con atención a cicatrices y lesiones posquirúrgicas; diferencia el nervio safeno del nervio para vasto medial y de la evaluación vascular/MSK.

### Fuentes externas contrastadas
1. **AIUM.** *Practice Parameter for the Performance of the Musculoskeletal Ultrasound Examination*. J Ultrasound Med. 2023. Fundamenta el rastreo preferente en eje corto, confirmación dinámica/longitudinal según la pregunta y documentación de nervios y estructuras vecinas. https://onlinelibrary.wiley.com/doi/10.1002/jum.16228
2. **Advanced Imaging of the Peripheral Nerves, From the AJR “How We Do It” Special Series.** 2025. Revisión de selección de ecografía/RM, limitaciones de ramas pequeñas y nervios profundos, y correlación con neurografía por RM. https://pmc.ncbi.nlm.nih.gov/articles/PMC11855510/
3. **Neuromuscular ultrasound in clinical practice: A review.** Describe el rastreo del radial desde brazo y surco espiral hasta bifurcación y ramas; aporta técnica y anatomía para neuropatías radiales. https://pmc.ncbi.nlm.nih.gov/articles/PMC6921231/
4. **Ultrasound in the Evaluation of Radial Neuropathies at the Elbow.** Detalla evaluación de tronco radial, rama profunda/interósea posterior y rama superficial, medición focal y evaluación en planos ortogonales. https://www.frontiersin.org/journals/neurology/articles/10.3389/fneur.2019.00216/full
5. **The role of high-resolution ultrasound and MRI in the evaluation of peripheral nerves in the lower extremity.** 2023. Describe la anatomía ecográfica del cutáneo femoral lateral y safeno, meralgia parestésica, canal aductor y limitaciones de los segmentos profundos. https://pmc.ncbi.nlm.nih.gov/articles/PMC10668932/
6. **Ultrasound assessment of selected peripheral nerves pathologies. Part II: Entrapment neuropathies of the lower limb.** Revisa la compresión del cutáneo femoral lateral y hallazgos ecográficos de neuropatías focales. https://pmc.ncbi.nlm.nih.gov/articles/PMC4603240/
7. **Sonographic imaging and assessment of the sural nerve.** 2023. Revisa anatomía, variaciones, relación con vena safena menor y evaluación ecográfica del nervio sural. https://onlinelibrary.wiley.com/doi/10.1002/sono.12372
8. **Sural nerve: imaging anatomy and pathology.** British Journal of Radiology. Describe anatomía, puntos de referencia y complementariedad entre ecografía de alta resolución y RM. https://academic.oup.com/bjr/article/96/1141/20220336/7468173
9. **Sonographic Tracking of the Lower Limb Peripheral Nerves: A Pictorial Essay and Video Demonstration.** Am J Phys Med Rehabil. 2016. Incluye trazado de nervios femoral, obturador, pudendo, cutáneo femoral lateral, ciático, safeno y sural; señala las dificultades de visualización de nervios profundos. https://pubmed.ncbi.nlm.nih.gov/26945217/

**Límites:** los nervios cutáneos pequeños y sus ramas pueden no visualizarse de forma fiable en todos los pacientes. No se establecen puntos de corte universales de área transversal ni se infiere severidad funcional por ecografía. Los hallazgos se describen por nivel anatómico, lado, método de medición y correlación clínica; electrodiagnóstico y RM/neurografía se reservan según la pregunta y la sospecha de lesión profunda, proximal o compleja.


## Tanda 72 — Arteriografía cerebral, carotídea y mielografía: corrección de protocolos mezclados

La auditoría de CR detectó contaminación clínica grave en dos plantillas activas de angiografía: ambas contenían hallazgos y conclusiones de flebografía orbitaria y mielografía (senos cavernosos, venas oftálmicas, compresión del saco dural y raíces), incompatibles con sus títulos. Se corrigieron conservando los UUID:

1. **Angiografía Cerebral Diagnóstica por Sustracción Digital (Circulación Intracraneal)** — UUID `6855cd08-4a75-41f1-a7c8-ded0cf9c2164`: ahora recoge únicamente la circulación intracraneal efectivamente cateterizada, vasos, lados, proyecciones, fases arterial/capilar/venosa, aneurisma, MAV, fístula, vasoespasmo y limitaciones. Ya no presupone un estudio de arco aórtico o vasos cervicales.
2. **Angiografía Selectiva de Carótidas (Unilateral o Bilateral)** — UUID `547ab5f3-0ed2-4ce9-9042-d946199d6c5b`: separa carótidas comunes, internas y externas, niveles cervical/intracraneal realmente adquiridos y cuantificación NASCET solo cuando corresponde a estenosis aterosclerótica extracraneal.
3. Se retiró del selector **Arteriografía Carotídea (Bilateral/Unilateral) / Espinal / Medular / Vertebral / Panarteriografía Cerebral**, UUID histórico `69f99aa6-fb69-4e55-b8dd-06b77e6696de`. Agrupaba procedimientos de territorios y objetivos distintos; se conserva la plantilla dedicada de arteriografía espinal/medular (`acf53a02-3acf-4186-a457-a3be38a69fdf`) y las plantillas carotídea y cerebral específicas.
4. Se retiró **Flebografía Orbitaria (Bilateral/Unilateral) / Mielografía (Cervical/Dorsal/Lumbar)**, UUID histórico `53600cbc-829a-41f9-a894-341646e7ddb5`. La mielografía tiene su protocolo dedicado (`ecc301a3-d6b9-451b-b0f0-46c83411ea1d`); la flebografía orbitaria no debe mezclarse con ella ni presentarse como parte de una angiografía cerebral rutinaria.

### Fuentes externas contrastadas

1. **ACR–ASNR–SPR.** *Practice Parameter for the Performance of Myelography and Cisternography*. Define la mielografía como punción del espacio subaracnoideo e instilación intratecal de contraste yodado no iónico bajo guía fluoroscópica, con posicionamiento del contraste para el territorio espinal o cisternal de interés; establece indicaciones y cuidados pre/postprocedimiento propios. Esto confirma que no es una fase o componente intercambiable de una angiografía cerebral/carotídea. https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=64
2. **Society of NeuroInterventional Surgery (SNIS).** *Diagnostic cerebral angiography: A report of the SNIS Standards and Guidelines Committee*, 2026. Describe la angiografía cerebral diagnóstica como procedimiento neurointervencionista por catéter, con preparación, acceso, evaluación vascular, contraste y vigilancia específicos. https://jnis.bmj.com/content/early/2026/04/30/jnis-2026-024980
3. **Society of Interventional Radiology.** *Quality Improvement Guidelines for Diagnostic Arteriography*. Define la arteriografía diagnóstica por catéter como procedimiento invasivo con indicaciones, selección de pacientes, adquisición completa del territorio vascular pertinente y control de complicaciones. https://www.scvir.org/misc/Qual_improv_guide_Diag_arteriography.pdf
4. **ASNR.** *Myelography*. Explica la administración intratecal de contraste para evaluar canal espinal, médula y raíces; describe su relación con TC y RM y sus indicaciones específicas. https://www.asnr.org/patientinfo/procedures/myelography.shtml

**Límites:** el informe debe describir solo vasos y territorios realmente cateterizados/opacificados. La clasificación NASCET se aplica a estenosis aterosclerótica de carótida interna extracraneal y no debe extrapolarse a otros segmentos o etiologías. Las recomendaciones de embolización, cirugía, anticoagulación o revascularización no se generan automáticamente; los hallazgos urgentes deben comunicarse al equipo responsable.


## Tanda 73 — Separación de arteriografía y flebografía de miembros superiores e inferiores

Se detectó una plantilla activa de **Angiografía de Miembro Superior / Inferior** y otra de **Flebografía Miembro Inferior / Superior**. Cada una mezclaba dos territorios con anatomía, accesos, cobertura y criterios de informe distintos. Se retiraron del selector conservando sus UUID históricos y se crearon cuatro protocolos independientes:

1. **Angiografía Diagnóstica de Miembro Superior** — UUID `d1a7b9c3-2e4f-4a60-8b12-5c7d9e0f1a23`: documenta desde subclavia/axilar hasta arterias de mano solo cuando se opacifican; distingue lesión, embolia, trauma, extravasación y malformación.
2. **Angiografía Diagnóstica de Miembro Inferior (Runoff)** — UUID `d2b8c0d4-3f50-4b71-9c23-6d8e0f1a2b34`: separa inflow, femoropoplíteo, vasos infrapoplíteos y runoff del pie, consignando segmentos realmente adquiridos y limitaciones.
3. **Flebografía Diagnóstica de Miembro Superior** — UUID `e3c9d1e5-4a61-4c82-ad34-7e9f1a2b3c45`: contempla drenaje superficial/profundo y extensión central solo si fue opacificada; distingue venografía periférica y central.
4. **Flebografía Diagnóstica de Miembro Inferior** — UUID `f4dae2f6-5b72-4d93-be45-8f0a2b3c4d56`: delimita sistema profundo/superficial y extensión ilíaca/VCI solo si adquirida; no infiere reflujo valvular de una flebografía convencional sin maniobras apropiadas.

Los UUID históricos retirados del selector son `22914209-9683-46f6-91a6-19223c9d75a2` (angiografía de miembro superior/inferior) y `9286c4b8-9049-45dc-9db9-c70523724456` (flebografía de miembro inferior/superior).

### Fuentes externas contrastadas

1. **2024 ACC/AHA Multisociety Guideline for Lower Extremity Peripheral Artery Disease.** La angiografía por catéter de miembros inferiores se utiliza principalmente cuando se considera revascularización (claudicación limitante refractaria o isquemia crónica amenazante); no debe realizarse solo para definir anatomía en PAD confirmada cuando no se contempla revascularización. La guía enfatiza la evaluación anatómica para plan terapéutico. https://pmc.ncbi.nlm.nih.gov/articles/PMC12782132/
2. **ACR–SIR Practice Parameter for the Performance of Diagnostic Infusion Venography.** La venografía de infusión es un estudio radiográfico de anatomía venosa por inyección periférica; ecografía dúplex suele reemplazarla para TVP/reflujo periférico. Indicaciones seleccionadas incluyen estudios no diagnósticos o limitados, sospecha persistente, estenosis/obstrucción, planificación intervencionista y evaluación de venas centrales/pélvicas en escenarios apropiados. https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=1
3. **ACR Appropriateness Criteria — Suspected Upper Extremity Deep Vein Thrombosis.** La ecografía dúplex es primera línea para venas periféricas; CTV/MRV ayudan a evaluar estructuras centrales o el trayecto completo cuando se requiere; la venografía por catéter se reserva, en general, para situaciones en que se contempla tratamiento. https://pubmed.ncbi.nlm.nih.gov/32370975/

**Límites:** estas plantillas no deben sugerir angiografía/flebografía invasiva como estudio inicial rutinario. Los hallazgos deben restringirse a los vasos realmente cateterizados y opacificados. La recomendación de anticoagulación, trombectomía, angioplastia, ablación o cirugía requiere indicación clínica y decisión del equipo tratante; no se automatiza en la plantilla.


## Tanda 74 — Separación de procedimientos contrastados e intervencionismo

La revisión de CR encontró contaminación de placeholders en plantillas que se ofrecían como estudios/procedimientos distintos. La plantilla de procedimientos intervencionistas mezclaba biopsia, drenaje, angiografía, embolización, TACE/TARE, ablación, vertebro/cifoplastia, stents y TIPS; además, las plantillas de biopsia y drenaje duplicadas contenían placeholders copiados de ese paraguas. También se identificaron rutas de colangiografía mezcladas y una plantilla que confundía HSG fluoroscópica con histerosonografía ecográfica.

### Cambios aplicados

- Se retiraron del selector, conservando UUID históricos, tres paraguas intervencionistas: `61824315-e8ff-4483-ae3f-f75b7cc4784d`, `26064e18-c633-4ff7-948b-80a52a31df08` y `0585599f-085f-4256-9035-8842e2db93b1`. Ya existen protocolos dedicados para TIPS, vertebroplastia/cifoplastia, biopsia y drenaje; los tratamientos con Y-90 cuentan con planificación, administración y dosimetría separados en NM.
- Se retiraron dos duplicados con contaminación de contenido: biopsia `71ac5cd2-5930-44ea-9950-e36e7fab0131` y drenaje `62b42387-6188-4bff-8ad9-91963ff73743`. Se conservan como históricos.
- Se corrigió la plantilla de TIPS `55956787-9dea-43f5-b29f-2cf33663a1af`: ahora documenta acceso transyugular, trayecto del shunt, presiones y gradiente portosistémico antes/después, resultado y vigilancia; ya no contiene opciones de TACE, TARE o vertebroplastia.
- Se corrigió la plantilla de vertebroplastia/cifoplastia `14bfec3a-c0c6-4265-b878-571b09ca8784`: niveles, abordaje, guía, balón, cemento, distribución y fuga extraósea; eliminada la lista de procedimientos ajenos.
- Se retiró del selector la plantilla combinada HSG/histerosonografía `aa516e4e-a312-41d7-af1c-cfab75d0c57d`. Se conserva HSG fluoroscópica `2bd7920e-6fa6-41a0-875e-12eeae8a3793` y se añadieron protocolos ecográficos distintos de SIS y HyCoSy.
- Se retiraron tres plantillas de colangiografía que mezclaban CPRE, acceso percutáneo y colangiografía intraoperatoria; se añadieron tres protocolos específicos con sus rutas, adquisiciones y objetivos propios.

### Nuevas definiciones

1. **CPRE** — `7a4e1c92-5d63-4f80-9a21-3c6e8f0b2d45`: canulación endoscópica, árbol biliar/pancreático realmente opacificado, intervenciones terapéuticas y vigilancia de complicaciones.
2. **Colangiografía transhepática percutánea (PTC)** — `8b5f2da3-6e74-4081-ab32-4d7f9a1b3c56`: acceso segmentario, obstrucción, fuga, drenaje externo/interno-externo y catéter.
3. **Colangiografía intraoperatoria** — `9c6a3eb4-7f85-4192-bc43-5e8a0b1c4d67`: anatomía biliar opacificada, variantes relevantes, defectos de repleción, paso duodenal y comunicación inmediata al equipo quirúrgico.
4. **Histerosonografía con infusión salina (SIS)** — `ad7b4fc5-8e96-42a3-bd54-6f0a1c2e3b45`: cavidad endometrial, pólipos, miomas submucosos y sinequias; no presume permeabilidad tubárica.
5. **HyCoSy** — `be8c5d06-9fa7-43b4-ce65-7a1b2d3e4f56`: evaluación dinámica ecográfica de permeabilidad tubárica; se diferencia de SIS y de HSG fluoroscópica.

### Fuentes externas contrastadas

1. **ACR–SAR Practice Parameter for Adult Cystography and Urethrography.** Confirma que cistografía y uretrografía tienen objetivos anatómicos/funcionales propios; la uretra puede evaluarse durante micción o mediante inyección retrógrada, y los estudios combinados se seleccionan según indicación. https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=78
2. **EAU Guidelines on Urethral Strictures — Diagnostic Evaluation.** Recomienda uretrografía retrógrada para localizar y medir estenosis; combinarla con VCUG en estenosis casi obliterativas y lesiones uretrales asociadas a fractura pélvica. https://uroweb.org/guidelines/urethral-strictures/chapter/diagnostic-evaluation
3. **ACR Appropriateness Criteria — Female Infertility.** Considera HSG fluoroscópica y sonohisterografía con contraste tubárico como opciones apropiadas para evaluación de permeabilidad, según escenario clínico. https://acsearch.acr.org/docs/3093336/Narrative
4. **AIUM/ACR/ACOG/SRU Practice Parameter for Sonohysterography and HyCoSy, 2025 revision (publicado 2026).** SIS evalúa la cavidad endometrial mediante infusión transcervical de solución estéril; HyCoSy evalúa permeabilidad tubárica con medio ecográfico. El documento aborda cada procedimiento por separado. https://pmc.ncbi.nlm.nih.gov/articles/PMC13356369/
5. **ACR–SIR Practice Parameter for Hysterosalpingography.** HSG evalúa cavidad uterina y trompas mediante contraste yodado bajo fluoroscopia; no es una sonohisterografía. https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=139
6. **SIR Quality Improvement Standards for Percutaneous Cholecystostomy and Percutaneous Transhepatic Biliary Interventions.** Describe PTC como acceso y opacificación percutánea transhepática; PTBD añade manipulación con guía/catéter y drenaje terapéutico. https://www.jvir.org/article/S1051044320305923/pdf
7. **CIRSE Standards of Practice on Percutaneous Transhepatic Cholangiography, Biliary Drainage and Stenting.** Establece un flujo de trabajo intervencionista específico para PTC, drenaje y stent percutáneo. https://pubmed.ncbi.nlm.nih.gov/34327586/
8. **ASGE Guideline on Management of Cholangitis.** Distingue la vía endoscópica ERCP de la vía percutánea de drenaje biliar y establece indicaciones clínicas diferentes. https://www.asge.org/home/resources/publications/guidelines/asge-guideline-on-the-management-of-cholangitis
9. **CIRSE Interventional Radiology Curriculum.** Clasifica biopsia/drenaje, intervenciones hepatopancreatobiliares, vertebroplastia y oncología intervencionista en dominios de procedimiento separados. https://www.cirse.org/wp-content/uploads/2024/09/cirse_IRcurriculum_medical_students_2024_web.pdf

**Límites:** una plantilla de informe no debe prescribir de forma automática tratamiento, embolización, stent, cirugía, antibióticos ni intervalos universales de seguimiento. El contenido debe limitarse a la técnica efectivamente realizada, anatomía opacificada, resultado, complicaciones y plan documentado por el equipo responsable.


## Tanda 75 — Depuración de estudios fluoroscópicos gastrointestinales

La revisión de CR identificó varias plantillas activas duplicadas para enema opaco, tránsito gastroduodenal, esofagograma y tránsito del intestino delgado. Algunas asumían hallazgos normales no necesariamente evaluados (p. ej., reflujo ausente o competencia ileocecal) y mezclaban rutas de administración diferentes. Se consolidaron las variantes simples/dobles cuando comparten el mismo objetivo diagnóstico, pero se separó la enteroclisis por su vía de administración y distensión enteral.

### Cambios

- **Enema opaco:** se conserva `e9a123ef-5120-406b-bb9b-d587d5fb6481` como **Enema Opaco Diagnóstico (Simple o Doble Contraste)**; se retiran los duplicados `711aec2d-7c10-4b78-a186-736f61161039` y `35b42790-627d-4296-adfb-b51c72a3d891`. Se eliminan afirmaciones automáticas de reflujo ileocecal competente y normalidad; se documentan segmentos realmente opacificados, calidad, defectos, fuga y limitaciones. No se recomienda para cribado colorrectal rutinario.
- **Tránsito gastroduodenal:** se conserva `d24cb619-87f6-4480-993a-ef5ad16509f8`; se retiran duplicados `abcf4316-0b8a-4ee9-a6aa-cd61799a7bd0` y `e4744e28-be82-4529-947f-282f86d3a950`. Se especifican distensión/recubrimiento, compresión, rotación, anatomía y vaciamiento realmente observados.
- **Esofagograma:** se conserva `3948e695-fc22-4144-966f-b59887220691`; se retiran duplicados `b9f6ef2a-6e3c-4f4f-b04c-d3442b0e59d8` y `c7f022ec-27e1-45aa-800f-2923e2d57c41`. Se documentan morfología y motilidad; reflujo solo si se observó con maniobras realizadas, y tableta/bolo solo si administrado.
- **Intestino delgado:** `6c457c6c-d2ec-44d6-9cbf-a6224573e839` queda como tránsito oral (small-bowel follow-through); se retiran duplicados `7f6fefef-9425-41ff-990b-8fa6985f8c44` y `330cf28c-0590-48de-b3ab-47e34c3705a9`. Se añade **Enteroclisis Fluoroscópica del Intestino Delgado**, UUID `c5d6e7f8-9012-4a34-bc56-d7e8f9012345`, que documenta colocación de sonda, infusión, distensión y limitaciones propias. No se equipara enteroclisis con enterografía por TC/RM.

### Fuentes externas contrastadas

1. **ACR Practice Parameter for Esophagrams and Upper Gastrointestinal Examinations in Adults.** Distingue esofagograma simple/bifásico y tránsito gastroduodenal; exige documentar anatomía y motilidad bajo fluoroscopia, unión gastroesofágica y hallazgos realmente adquiridos. Reflujo se evalúa con maniobras pertinentes; contraste hidrosoluble puede preferirse si se sospecha fuga/perforación. https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=46
2. **ACR–SPR Practice Parameter for Contrast Small Bowel Examination.** Define el tránsito oral con contraste y radiografías seriadas temporizadas; la enteroclisis requiere sonda enteral y puede elegirse selectivamente para distensión/mucosa. El contraste hidrosoluble en obstrucción es un desafío seleccionado y el intervalo depende del protocolo; enterografía por TC/RM ha reemplazado el estudio fluoroscópico en muchas indicaciones de EII/sangrado. https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=15
3. **ACR Practice Parameter for the Performance of a Single- and Double-Contrast Barium Enema Examination.** Describe técnicas distintas de contraste simple y doble, evaluación completa del colon y control de calidad; incluye enema por colostomía/fístula mucosa con técnica simple. https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=9
4. **ACR Appropriateness Criteria — Colorectal Cancer Screening (revised 2024).** Considera los enemas de bario simple y doble contraste usualmente no apropiados para cribado colorrectal promedio; la plantilla se limita a uso diagnóstico seleccionado. https://acsearch.acr.org/docs/69469/Narrative/
5. **ACR Manual on Contrast Media — GI Contrast Media in Adults.** Diferencia medios baritados e hidrosolubles y explica su selección según la pregunta y sospecha de perforación. https://cs.acr.org/-/media/ACR/Files/Clinical-Resources/Contrast_Media.pdf

**Límites:** no se presuponen segmentos visualizados, tránsito normal, reflujo ausente, competencia valvular ni ausencia de fuga si el protocolo no los evaluó. El estudio fluoroscópico no sustituye TC/RM enterografía cuando la pregunta requiere valoración mural o extramural.


## Tanda 76 — Corrección de contaminación cruzada en radiografía simple y densitometría

La revisión por grupos de placeholders idénticos encontró contaminación entre estudios de anatomía distinta: las dos telerradiografías cefalométricas contenían hallazgos de unión craneocervical; la radiografía de articulaciones esternoclaviculares describía esternón; la densitometría ultrasónica de calcáneo contenía T-scores y criterios OMS propios de DXA; y varias vistas de tórax/abdomen repetían hallazgos normales que no podían establecerse con la proyección solicitada.

### Correcciones aplicadas

- **Cefalometría:** UUID `a8d26dd9-61cb-4d75-8252-dca508094df5` y `64e71b27-0f8a-4c4b-bf8b-396440500975` ahora documentan relaciones maxilomandibulares, dentoalveolares y tejidos blandos, con medidas solo cuando se trazan. Se corrigió por separado la unión craneocervical `c7bd9950-bda5-427f-ad91-cef39ef77c74`, que ahora se limita a estructuras óseas C0–C2 y alineación.
- **Ultrasonido cuantitativo óseo:** `f5833a4e-0039-466f-b9e6-8ca63e95fd91` queda limitado al calcáneo. Se sustituyeron T-score/FRAX/BMD DXA por SOS, BUA e índices propios del equipo; no se aplica la clasificación OMS de T-scores no DXA ni se usa QUS para monitorizar tratamiento.
- **Articulación esternoclavicular:** `fffd6534-e808-4224-97a6-2cbfa3e0bfc5` ahora describe congruencia, alineación, anchura, desplazamiento y cambios degenerativos de ambas articulaciones esternoclaviculares. La radiografía de esternón `8072a324-1d28-4e55-a099-a5f87b2fbfaf` se limita a manubrio, cuerpo y xifoides; se retiró el duplicado `4f9eb2dc-1e8c-4943-8514-695f4b0f9e6a`.
- **Tórax:** se diferenciaron las vistas lordótica/apical (`ea6ea632-1406-486a-ae9d-b292b58cc07c`), decúbito lateral (`ec099914-9c89-447a-bb51-4f499929b29c`), inspiración/espiración (`bb1b5ed7-d103-4ee8-a995-f0cf0e1c4710`) y telecardiograma PA a distancia (`df77c044-5298-45ed-9732-81caec94c448`). Se limita el cálculo del índice cardiotorácico a una PA adecuada; no se extrapola a AP portátil.
- **Abdomen:** se individualizaron las plantillas supina (`f8887bce-2bc5-4740-8de2-f27a5fe3f3c1`), erecta (`c53f9af5-ed3c-4626-905c-3b9ac578335a`), serie (`c6c08c83-2228-43af-b54c-0cad7e610c35`), pediátrica obstructiva (`c2d30e06-9b96-4c7c-acd8-a713a63277b1`) y KUB para litiasis (`390db0cd-8f88-47ee-964b-d3bc664e7da0`). La vista supina aislada ya no afirma excluir neumoperitoneo; KUB ya no afirma excluir litiasis radiolúcida.
- **Angiografía:** se retiraron del selector la plantilla paraguas de arteriografía de miembro superior/inferior (`c6b003ea-74b6-478a-8719-cdb4214c5123`) y la angiografía carotídea genérica (`613c9789-d86f-4089-98b4-c171d9e1ad69`), sustituidas por protocolos específicos de territorio ya presentes.

### Fuentes externas contrastadas

1. **ISCD Official Positions 2023.** La clasificación OMS por T-score se limita a sitios y técnicas DXA apropiados; los T-scores QUS no son equivalentes a DXA. El calcáneo es el único sitio QUS validado para uso clínico en manejo de osteoporosis; QUS no debe utilizarse para monitorizar el efecto del tratamiento. https://iscd.org/official-positions-2023/
2. **ACR Practice Parameter for Chest Radiography.** La radiografía estándar incluye PA erecta y lateral; las vistas decúbito pueden ayudar a detectar neumotórax y diferenciar derrame móvil de loculado. La proyección debe constar en el informe. https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=129
3. **ADA/AAOMR Patient Selection for Dental Radiography and CBCT (2026).** La telerradiografía lateral puede indicarse para valorar severidad de maloclusión clase II/III y planificación dentofacial; la PA cefalométrica puede usarse en escenarios de asimetría cuando CBCT de baja dosis no está disponible. https://pmc.ncbi.nlm.nih.gov/articles/PMC13580382/
4. **Cephalometric Analysis — StatPearls.** Describe el análisis de radiografía lateral para relaciones sagitales/verticales maxilomandibulares, base craneal y dientes; advierte de variabilidad de medición y dependencia del operador. https://www.ncbi.nlm.nih.gov/books/NBK594272/
5. **Gundersen Health System — Sternoclavicular Joint Radiographic Protocol.** Ejemplo técnico de vistas PA y oblicuas bilaterales para demostrar articulaciones esternoclaviculares; se utiliza como referencia de posicionamiento local, no como norma universal. https://www.gundersenhealth.org/sites/default/files/imaging-protocol/Imaging-Protocol-XR-Thorax-Sterno-Clavicular-Joints.pdf

**Límites:** los hallazgos se limitan a anatomía y proyecciones realmente adquiridas. QUS no se informa como DXA; la radiografía simple no excluye patología cuando la técnica o proyección no permite evaluarla. La plantilla no debe generar indicaciones terapéuticas automáticas.


## Tanda 77 — Separación de cavografía y arteriografía visceral por territorio

La revisión de CR detectó dos plantillas activas de cavografía que mezclaban cava superior e inferior, y una plantilla de angiografía que agrupaba arterias renales, mesentéricas y tronco celíaco. También existía una IVU que mezclaba urografía intravenosa con radiografía simple KUB, y una esplenoportografía que proponía TIPS automáticamente por un umbral aislado.

### Cambios aplicados

- Se retiraron dos paraguas de cavografía, UUID `f70fa995-add2-4d54-8c63-4cf922f0f7b4` y `7224365e-4d7c-40f9-b883-f8b2825d9fa2`; se añadieron:
  - **Cavografía de Vena Cava Superior** — `d1e2f3a4-b5c6-4789-8a01-2b3c4d5e6f70`: venas braquiocefálicas, SVC, colaterales torácicas y dispositivos.
  - **Cavografía de Vena Cava Inferior** — `e2f3a4b5-c6d7-4890-9a12-3c4d5e6f7081`: cava infrarrenal/suprarrenal, confluencia ilíaca, venas renales/hepáticas solo si opacificadas y filtro de VCI si presente.
- Se retiró angiografía visceral/renal/mesentérica/celíaca paraguas `5d94cb56-2447-4798-8758-c2fe7981131b`; se añadieron tres estudios selectivos:
  - **Arteriografía Selectiva de Arterias Renales** — `f3a4b5c6-d7e8-4901-ab23-4d5e6f708192`: arterias principales/accesorias, ramas, lesiones y gradiente translesional solo si medido.
  - **Arteriografía Mesentérica Selectiva** — `a4b5c6d7-e8f9-4012-bc34-5e6f708192a3`: vasos realmente cateterizados, fases, extravasación, oclusión y colaterales.
  - **Arteriografía Selectiva del Tronco Celíaco y Ramas Hepatoesplénicas** — `b5c6d7e8-f901-4123-cd45-6f708192a3b4`: variantes del tronco, ramas hepáticas/esplénica/gástrica y hallazgos de sangrado/trauma/tumor según territorio.
- Se retiró la plantilla mixta IVU/KUB `121ead60-a48e-4f54-9091-93534805ebbb`; se mantiene KUB `ae073379-7025-4faa-8b12-c95ff93033bc` y se corrigió la IVU dedicada `44a5107c-974f-4abb-8f2e-9c8a3e0ef6c7`.
- Se corrigió esplenoportografía `59e12175-5ab3-4fcb-8150-d43a88c47eba`: se eliminó el rango fijo universal de presión portal y la recomendación automática de TIPS; el informe exige especificar sitio/método de medición y gradiente de referencia.

### Fuentes externas contrastadas

1. **ACR–SIR Practice Parameter for Renal Artery Stenosis in Adults.** La angiografía renal por catéter es una prueba invasiva de referencia para escenarios seleccionados, especialmente tras imagen no invasiva equívoca o cuando se considera intervención; el gradiente translesional y la significación hemodinámica deben documentarse cuando se midan. https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=184
2. **ACR Appropriateness Criteria — Renovascular Hypertension.** La arteriografía renal no es estudio inicial rutinario ni vigilancia de primera línea; dúplex, CTA o MRA se seleccionan según función renal y contexto. https://acsearch.acr.org/docs/69374/Narrative/
3. **ESVS 2025 Clinical Practice Guidelines on Mesenteric and Renal Arteries and Veins.** Para sospecha de isquemia mesentérica aguda se recomienda CTA urgente multifásica; DSA puede diferenciar algunos mecanismos, pero rara vez se utiliza solo con finalidad diagnóstica. https://lucris.lub.lu.se/ws/files/231452907/ESVS_GL_final.pdf
4. **Mesenteric artery stenosis — Angiography.** Describe aortografía y cateterización selectiva de tronco celíaco, AMS y AMI; los territorios y fases adquiridos deben individualizarse según la indicación. https://www.ncbi.nlm.nih.gov/books/NBK27423/
5. **First International Consensus on Fibromuscular Dysplasia.** Para arteriografía renal en FMD se describen aortografía/angiografía selectiva, ramas, aneurisma/disección y gradiente translesional; la angioplastia y el uso de stent no se indican automáticamente. https://journals.sagepub.com/doi/full/10.1177/1358863X18821816
6. **ACR–SIR Standards for Diagnostic Arteriography** y guías de intervencionismo visceral: la adquisición debe limitarse a territorios cateterizados y a la pregunta clínica; la selección de intervención depende del hallazgo y contexto, no del nombre genérico del procedimiento.

**Límites:** angiografía renal/mesentérica/celíaca por catéter no se presenta como prueba inicial rutinaria cuando CTA/MRA/Doppler son apropiados. La recomendación de anticoagulación, angioplastia, stent, embolización o cirugía no se automatiza. Las mediciones hemodinámicas se informan solo si se obtuvieron y con su método.


## Tanda 78 — Corrección de plantillas musculoesqueléticas y densitométricas

El análisis de grupos con placeholders idénticos encontró contaminación entre articulación acromioclavicular y hombro, mano y muñeca, así como un protocolo dinámico cervical que no describía flexión/extensión. Dos DEXA compartían contenido aunque una incluía VFA/TBS. También había duplicados de rodilla y senos paranasales.

### Cambios aplicados

- **Articulación acromioclavicular** `b02eeb2d-7d3f-4b7c-ad83-6aaf43389064`: se sustituyó el texto de hombro glenohumeral por alineación AC, distancia coracoclavicular, desplazamiento, vistas Zanca/Alexander/axilar y limitaciones para clasificación.
- **Mano** `42744721-14fd-4c0b-bb54-d1f8246eaa91` y **mano + muñeca** `ebc8d17c-04a9-430c-ae41-4d97805a32ae`: ahora separan anatomía de falanges/metacarpianos frente a radio/ulna distal y carpo. Se indica que una serie de mano no sustituye una serie de muñeca.
- **Cervical flexión-extensión** `de7e5593-4f8a-44be-bea3-e7235f9ff63d`: ahora exige comparar alineación dinámica y excursión alcanzada; una movilidad limitada no excluye inestabilidad.
- **DXA central** `7477c241-938f-4ccc-a60b-dfbd0161036f` se diferencia de **DXA con VFA/TBS** `52590944-9bc6-40a6-b499-b77085428f12`; VFA y TBS se informan solo cuando se realizan, con limitaciones técnicas. Se evita que la plantilla central sugiera VFA/TBS sin adquisición.
- **Rodilla:** se conserva `8f2c1810-1204-47c2-a6c6-44ee74b31515` con proyección axial patelofemoral y túnel; se retira el duplicado `333a79de-cb75-4aaa-befe-5508b1fe8ec9`.
- **Senos paranasales:** se conserva la plantilla con Waters, Caldwell y lateral `05ba1048-5658-45e2-8b16-df131477edbd`; se retira el duplicado parcial `bc0f2589-7fad-4ec5-8204-1874a11cdca1`.

### Fuentes externas contrastadas

1. **ISCD Official Positions 2023.** Define sitios válidos para diagnóstico DXA, uso de T-scores/Z-scores por edad/estado menopáusico, requisitos de reporte, VFA y limitaciones de TBS. TBS no debe usarse aislado para decidir tratamiento. https://iscd.org/official-positions-2023/
2. **ACR–ASSR–SPR–SSR Practice Parameter for Spine Radiography.** Las vistas flexión/extensión son adicionales para evaluación seleccionada de inestabilidad cervical; una excursión limitada no permite excluirla y puede requerirse RM. https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=152
3. **ACR Appropriateness Criteria — Acute Shoulder Pain (2024).** Radiografía de hombro es la imagen inicial habitual; la evaluación de lesión AC requiere vistas dirigidas y no debe confundirse con proyecciones glenohumerales. https://acsearch.acr.org/docs/69433/narrative/
4. **The Diagnosis and Treatment of Acute Dislocation of the Acromioclavicular Joint.** Describe evaluación radiográfica específica AC con vistas Zanca, axilar y Alexander, y la importancia de desplazamiento vertical/horizontal. https://pmc.ncbi.nlm.nih.gov/articles/PMC6435864/
5. **ACR Appropriateness Criteria — Acute Hand and Wrist Trauma.** Recomienda vistas adecuadas de cada región; las series de mano y muñeca no son intercambiables y dos proyecciones pueden ser insuficientes en trauma. https://acsearch.acr.org/docs/.
6. **Hand Tips & Tricks: Wrist and Hand Radiography.** Explica que la mano y la muñeca requieren series específicas y que la muñeca no queda posicionada correctamente en una serie de mano. https://www.upoj.org/wp-content/uploads/v27/035_Buterbaugh.pdf

**Límites:** las vistas dinámicas cervicales se reservan para indicaciones seleccionadas y no deben forzarse. No se infiere lesión ligamentaria, estabilidad horizontal AC o diagnóstico de osteoporosis por técnicas/sitios no validados. La recomendación de tratamiento se mantiene fuera de la plantilla.


## Tanda 79 — Parámetros de ecografía esplénica y elastografía hepática

Se revisaron dos plantillas US con umbrales fijos que podían convertir mediciones dependientes del paciente/equipo en diagnósticos automáticos.

- **Ecografía de bazo** `11406064-1241-44c1-b396-03e9f7b0f82e`: se eliminó el índice esplénico con supuesto límite universal «normal <480». Ahora exige dimensiones y método, lesiones focales, hilio/vena esplénica y contexto demográfico; el tamaño debe interpretarse considerando edad, talla, sexo y embarazo.
- **Ecografía hepática/Doppler/elastografía** `fa739df3-0f4d-438f-b209-38f1fb0288d3`: se eliminó la asignación automática de 5,2 kPa a F2. Ahora se registran técnica (VCTE/pSWE/2D-SWE), equipo, transductor, número de adquisiciones, mediana, IQR/mediana y factores de confusión. No se infiere estadio histológico de una sola cifra sin técnica, etiología y contexto.

### Fuentes externas contrastadas

1. **WFUMB Guideline/Guidance on Liver Multiparametric Ultrasound (2024).** Los valores de rigidez varían entre VCTE y ARFI-SWE y entre fabricantes; inflamación, congestión, colestasis, ingesta y obesidad pueden elevar falsamente la rigidez. Los cortes dependen de técnica y etiología, y los valores no se traducen directamente a estadio histológico. https://www.umbjournal.org/article/S030156292400142X/fulltext
2. **WFUMB Position Paper — Incidental Findings: Spleen.** El tamaño esplénico varía con edad, talla, superficie corporal, peso y sexo; la longitud puede ser una medida útil, pero no existe un único umbral que deba aplicarse a todos los pacientes. https://www.umbjournal.org/article/S0301562921001538/fulltext
3. **SoR/BMUS Guidelines for Professional Ultrasound Practice.** Describe técnica ecográfica del bazo y señala la variabilidad demográfica de las dimensiones. https://www.sor.org/getmedia/d4920fb9-043c-47a0-b425-d3545aea73b0/SoR-and-BMUS-guidelines-2022-7th-Ed-docx

**Límites:** la elastografía no equivale a histología; los umbrales se aplican solo a la técnica, dispositivo y etiología para los que fueron validados. El tamaño del bazo no debe clasificarse con un índice fijo aislado.

## Tanda 80 — separación urológica y corrección de escaneogramas

Se revisaron siete UUID CR pendientes y se corrigieron protocolos que mezclaban objetivos de adquisición o presentaban hallazgos de un estudio diferente:

- **Cistouretrografía miccional (VCUG)** `ca505a56-2d59-4ce7-94b2-029638d9df97`: se delimitó a llenado vesical, fase miccional, reflujo vesicoureteral y uretra visible durante la micción. Se retiró la equivalencia implícita con la cistografía retrógrada de llenado.
- **Cistografía retrógrada (llenado vesical)** `d9e8f7a6-b5c4-4321-9876-5a4b3c2d1e0f`: nueva plantilla independiente para distensión retrógrada activa y evaluación de fuga vesical, extravasación intraperitoneal/extraperitoneal y fístula. UUID comprobado contra las ocho modalidades antes de incorporarlo.
- **Uretrografía retrógrada (RUG)** `0bb8b701-3cc2-430c-adc8-7a610597c40c`: se eliminó el término anterógrada del título y se separó la evaluación retrógrada de uretra de la fase miccional/VCUG. Se añadieron límites sobre segmentos no opacificados y la precaución de evitar instrumentación uretral ciega si se sospecha trauma.
- **Fistulografía/sinografía** `06c3d27d-87a5-45ad-a4e9-ac47e37c0f70`: se conservó como una familia técnica común porque ambas usan canulación del orificio cutáneo e instilación fluoroscópica; el texto ahora exige distinguir el trayecto fistuloso con comunicación del seno ciego, y documentar estudios no concluyentes. No se fuerza una separación artificial de técnicas equivalentes.
- **Scanogram de miembros inferiores** `a201d5f4-bf87-4ab1-ad4e-a75e99519675`: se reemplazó el placeholder genérico de radiografía de extremidad por medición de longitud, método, puntos de referencia y alineación mecánica cuando la adquisición en carga lo permite.
- **Radiografía de columna completa** `50db81bc-5a0b-4bc2-ad0d-0d93ad4cd9f1`: se eliminó la mezcla con discrepancia de longitud de miembros y survey óseo. Ahora se limita a escoliosis/deformidad, Cobb y balance coronal/sagital según las imágenes adquiridas.
- **DXA multisitio histórica** `be9bf3cb-d580-48d4-9ccf-c95410149bae`: retirada del selector por mezclar DXA con ultrasonido cuantitativo y sitios/ROIs no intercambiables. Se conservan las plantillas específicas de DXA central, DXA con VFA/TBS y QUS de calcáneo.

### Fuentes externas contrastadas

1. **ACR–SAR Practice Parameter for the Performance of Adult Cystography and Urethrography.** Distingue las indicaciones y técnicas de cistografía y uretrografía; describe evaluación uretral por micción tras llenado vesical o por inyección retrógrada y la necesidad de distensión retrógrada activa para valorar fuga vesical. https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=78
2. **AUA Urotrauma Guideline.** Recomienda cistografía retrógrada en escenarios seleccionados de sospecha de lesión vesical y uretrografía retrógrada ante sangre en meato tras trauma pélvico; advierte contra cateterización diagnóstica previa en sospecha de lesión uretral. https://www.auanet.org/documents/education/clinical-guidance/Urotrauma.pdf
3. **ISCD Official Adult Positions 2023.** QUS clínicamente validado para manejo de osteoporosis se limita al calcáneo; no debe usarse para monitorizar respuesta al tratamiento ni equipararse a DXA central. La clasificación OMS por T-score solo aplica a sitios y modalidades DXA validados. https://iscd.org/official-positions-2023/
4. **ACR–ASSR–SPR–SSR Practice Parameter for Spine Radiography.** Describe la adquisición de columna completa en bipedestación para deformidad espinal y mediciones de alineación; el scanogram de longitud de miembros es un objetivo radiográfico distinto. https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=152
5. **RadiologyInfo — Fistulogram/Sinogram.** Diferencia fístula (comunicación entre estructuras) de seno (trayecto que termina en un orificio), aunque ambos se evalúan mediante instilación de contraste y fluoroscopia. https://www.radiologyinfo.org/en/info/fistulogram-sinogram
6. **Guide to lower extremity radiologic measurements.** Describe la radiografía de miembro completo en carga y el scanogram segmentario como métodos para medir longitud y alineación de miembros inferiores. https://pmc.ncbi.nlm.nih.gov/articles/PMC13369436/

**Límites:** la VCUG solo permite informar los segmentos uretrales realmente opacificados durante la micción; la RUG no demuestra por sí sola reflujo ni evalúa adecuadamente la uretra posterior si no se opacifica. La cistografía negativa no excluye fuga si la distensión fue insuficiente. QUS no se convierte en DXA por reportar T-scores. Las mediciones de scanogram dependen de técnica, carga, rotación y calibración; no se emiten recomendaciones quirúrgicas automáticas.



## Tanda 81 — Retirada de plantillas genéricas/obsoletas y límites de estudios invasivos

La revisión CR identificó una serie abdominal redundante, una plantilla genérica de extremidad que no delimitaba el hueso estudiado y una broncografía con contraste de uso histórico. También se detectaron afirmaciones no sustentadas por la proyección o procedimiento en tórax PA/lateral, cráneo, discografía y angiografía pulmonar.

### Cambios aplicados

- Se retiró del selector la serie abdominal duplicada `a4f2514d-2c9f-4b4c-acb7-c61dd72cb897`, conservando los protocolos separados supino/erecto/serie.
- Se retiró la radiografía genérica de extremidad `c26861eb-d456-4af9-bef0-05107c8939cd`; se conservan las plantillas anatómicas dedicadas de antebrazo, húmero, fémur, pierna, mano, muñeca, dedos, etc.
- Se retiró la broncografía `cbc20bbc-6ee3-4204-a339-b38f649a5e4b` del selector por ser una técnica histórica no apropiada como protocolo rutinario de imagen respiratoria; se conserva el UUID para informes antiguos.
- Se corrigió tórax PA/lateral `2b560cb1-85b7-4580-b894-191384164a6b`: se eliminó la afirmación de movilidad diafragmática normal en radiografía estática y se restringió el índice cardiotorácico a PA técnicamente adecuada.
- Se corrigió cráneo AP/lateral `9afcc4d7-bf5c-43de-8301-e0bf47b0444b`: se eliminó «impresión vascular normal» y se aclara que no es estudio de elección para trauma craneal ni excluye lesión intracraneal.
- Se corrigió discografía `11296449-734d-4be5-b33a-fa5492fa8fba`: se limita a candidatos seleccionados; se registran presión/volumen si medidos, respuesta dolorosa concordante, discos control y complicaciones. No se prescribe cirugía automáticamente.
- Se corrigió angiografía pulmonar `028937ff-6ec8-464c-b18f-309450c1673b` y se renombró como arteriografía pulmonar selectiva por catéter; se separa de CTPA/VQ para diagnóstico inicial de TEP y se limita a evaluación/intervención seleccionada, incluyendo enfermedad tromboembólica pulmonar crónica.

### Fuentes externas contrastadas

1. **ACR Appropriateness Criteria — Suspected Pulmonary Embolism.** CTPA o V/Q son apropiadas para evaluación inicial según probabilidad clínica; la arteriografía pulmonar por catéter no es estudio inicial rutinario. https://acsearch.acr.org/docs/69404/narrative/
2. **2026 AHA/ACC Multisociety Guideline for Acute Pulmonary Embolism.** CTPA es preferida sobre V/Q en muchos escenarios de evaluación de TEP; terapias dirigidas por catéter se reservan para categorías clínicas seleccionadas. https://www.jacc.org/doi/full/10.1016/j.jacc.2025.11.005
3. **ACR Appropriateness Criteria — Head Trauma.** La radiografía simple de cráneo es usualmente no apropiada en trauma craneal agudo; CT es la modalidad de elección según criterios clínicos. https://acsearch.acr.org/docs/69481/Narrative
4. **ACR Appropriateness Criteria — Tracheobronchial Disease.** La TC caracteriza enfermedad traqueobronquial y bronquiectasias; la radiografía simple tiene sensibilidad limitada, apoyando la retirada de broncografía histórica como protocolo rutinario. https://acsearch.acr.org/ACPortal/TopicNarrativePdf?topicId=342
5. **NASS Clinical Guideline — Diagnosis and Treatment of Low Back Pain.** La evidencia sobre discografía provocativa debe interpretarse en contexto y no implica una indicación automática de fusión. https://www.spine.org/portals/0/assets/downloads/researchclinicalcare/guidelines/lowbackpain.pdf
6. **Lumbar Provocative Discography — StatPearls (2025).** Reserva la discografía a pacientes seleccionados cuando el resultado vaya a cambiar decisiones; describe necesidad de concordancia con el dolor habitual y limitaciones/riesgos. https://www.ncbi.nlm.nih.gov/books/NBK572119/

**Límites:** la retirada de broncografía no elimina registros históricos. La plantilla de arteriografía pulmonar no se ofrece como primera línea para TEP. La discografía no se convierte en recomendación automática de cirugía. La radiografía de cráneo no se usa para descartar hemorragia intracraneal.


## Tanda 82 — Revisión de paraguas históricos inactivos CT/MR/NM/PET

Se cotejaron UUID históricos que seguían pendientes en el inventario, pero ya estaban inactivos y habían sido sustituidos por protocolos dedicados. La revisión confirma que no deben reactivarse ni utilizarse como selector genérico: mezclaban adquisiciones, fases, secuencias o radiofármacos con objetivos incompatibles.

### CT — 4 UUID históricos

- `2e1bdbd9-3c54-4d71-8d29-cee00f61493d`: TAC abdomen que mezclaba simple, trifásico, enterografía, urografía, angiografía visceral/renal, suprarrenales y PET/CT. Se conserva inactivo; reemplazado por TC abdominal y protocolos de órgano/indicación.
- `8e259d95-0f29-4d07-a41e-77f1af325006`: angio-TC que mezclaba coronarias, aorta, arterias pulmonares, score calcio y FEVI. Se conserva inactivo; reemplazado por protocolos coronarios, aórticos y pulmonares específicos.
- `6c5dea9a-603c-4269-b3f0-18756a58724c`: TAC craneofacial que mezclaba cerebro, macizo facial, órbitas, silla turca, mastoides, senos y base de cráneo. Se conserva inactivo; reemplazado por protocolos anatómicos específicos.
- `ac1b1dc1-e87e-4ee3-9285-3567ce85e355`: TAC tórax que mezclaba simple, alta resolución, contraste, angiografía, nódulo, pesquisa y enterografía. Se conserva inactivo; reemplazado por TC de tórax, HRCT, CTPA y protocolos de nódulo según indicación.

### MR — 5 UUID históricos

- `dd86589d-41c8-456d-a7e1-405b201c1d76`: RM abdominal que mezclaba LI-RADS, MRCP/IPMN, renal, suprarrenal y vascular.
- `31416d8f-7426-414d-964d-21a809bdc650`: RM articular que mezclaba hombro, codo, muñeca, cadera, rodilla, tobillo, pie y ATM.
- `2c061615-4618-49de-82c2-a0aed294b6cf`: RM cerebral que mezclaba difusión/perfusión, espectroscopia, angio-RM/venografía, flujo de LCR, neurografía, epilepsia y esclerosis múltiple.
- `687d9aac-06be-4def-a60a-94651f3d45ba`: RM de columna que mezclaba segmentos cervical, dorsal, lumbar, total y craneocervical.
- `383bc749-ab02-415c-b595-e480ba5a1da3`: RM pélvica que mezclaba protocolos ginecológico, rectal y urológico.
  
Todos se mantienen inactivos; se reemplazaron por protocolos de órgano, articulación, segmento y pregunta clínica, con secuencias y criterios de interpretación propios.

### NM — 5 UUID históricos

- `a12ffdc1-a2a5-465f-b488-49569ce0474a`: perfusión miocárdica SPECT combinada con ventriculografía nuclear; adquisiciones y cuantificación no intercambiables.
- `b16f5268-a194-4e4f-a602-acb795c78bbd` y `b5de0579-d2f3-4194-a538-f8b6e6628a81`: paraguas gastrointestinal que mezclaban vaciamiento, tránsito, reflujo, Meckel y sangrado.
- `3c600ce3-e157-43ed-889e-254aaebdeb51` y `f787d7b5-7b2d-4ed5-919f-bf1ae76b3193`: plantillas renales que mezclaban renograma diurético, captopril y DMSA cortical, con radiofármacos, tiempos y objetivos distintos.
  
Se conservan inactivas; las pruebas de perfusión, ventriculografía, vaciamiento gástrico, sangrado/Meckel, renograma diurético/captopril y DMSA se informan con protocolos separados.

### PT — 2 UUID históricos

- `90f4cf82-3752-46de-a836-f384efc72c4f`: PET/CT paraguas que mezclaba FDG con radiofármacos específicos.
- `57fd8eb9-857d-4840-87c2-b411663dd6b9`: PET/CT que agrupaba PSMA, DOTATATE y FAPI con biodistribución y criterios de captación incompatibles.
  
Se conservan inactivos; se mantienen plantillas específicas por radiofármaco e indicación. No se intercambian biodistribución, escalas ni criterios de interpretación.

**Resultado:** los 16 UUID históricos quedan revisados como registros inactivos sustituidos; no se reactivaron ni se alteraron los informes históricos. La revisión se apoya en los parámetros ACR por región/modalidad y en los protocolos SNMMI/EANM específicos de cada radiofármaco ya referenciados en las tandas correspondientes.


## Tanda 83 — Revisión de PET SSTR y gammagrafía ¹²³I-MIBG

Se revisaron los dos protocolos NM activos pendientes de auditoría individual:

- **PET/TC de receptores de somatostatina (⁶⁸Ga/⁶⁴Cu-DOTATATE)** `f1a0c007-0001-4000-8000-000000000001`: el contenido ya diferencia biodistribución fisiológica, captación tumoral, correlación anatómica, SUV con método de normalización y tratamiento con análogos de somatostatina. Se mantiene la advertencia de no trasladar sin aclaración el score Krenning de SPECT a PET. No requiere cambio adicional.
- **Gammagrafía ¹²³I-MIBG** `f1a0c007-0001-4000-8000-000000000002`: el contenido ya recoge bloqueo tiroideo cuando corresponda, revisión de fármacos interferentes, adquisición aproximadamente al día siguiente, imágenes planares/SPECT-CT, lesiones MIBG-no ávidas y correlación bioquímica/genética. Se mantiene el plan de ¹³¹I-MIBG como evaluación terapéutica separada y dependiente de equipo especializado. No requiere cambio adicional.

### Fuentes externas contrastadas

1. **ACR–ACNM–SNMMI Practice Parameter for ⁶⁸Ga and ⁶⁴Cu DOTATATE PET/CT Imaging for Neuroendocrine Tumors.** El informe debe identificar radiotrazador, actividad, vía, tiempo inyección-adquisición, medicación concomitante y normalización SUV; se documenta uso de análogos de somatostatina. https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=18
2. **EANM/SNMMI Procedure Standard 2019 for Radionuclide Imaging of Pheochromocytoma and Paraganglioma.** ¹²³I-MIBG es preferido para imagen diagnóstica; bloqueo tiroideo, revisión de fármacos interferentes y adquisición alrededor de 24 h deben individualizarse; ¹³¹I-MIBG se reserva principalmente para terapia/dosimetría. https://pmc.ncbi.nlm.nih.gov/articles/PMC7446938/
3. **EANM Technologist Guide — MIBG Imaging.** Diferencia ¹²³I diagnóstico de ¹³¹I terapéutico y describe adquisición planar/SPECT-CT y usos en neuroblastoma/PPGL. https://eanm.org/wp-content/uploads/2024/06/EANM20_TechGuide_digital.pdf

**Resultado:** ambos UUID quedan revisados y se mantienen activos sin cambios; sus protocolos ya separan radiotrazadores, indicaciones y criterios de interpretación.

## Tanda 84A — separación de drenajes percutáneos por órgano y objetivo

La plantilla genérica de drenaje mezclaba abscesos/colecciones, drenaje biliar, nefrostomía y toracostomía. Se mantuvieron los UUID históricos y se separaron los procedimientos con acceso, anatomía, dispositivos y cuidados distintos:

- **Drenaje percutáneo de absceso o colección** `a8c9523a-1dc2-46f5-8786-a520052a4c25`: conservado y limitado a aspiración/drenaje de colecciones. Ahora documenta caracterización, ruta segura, aspiración diagnóstica, técnica de colocación, calibre/posición, muestras y seguimiento individualizado; se eliminaron el umbral universal de retirada y el plazo fijo.
- **Nefrostomía percutánea (colocación o recambio)** `e0f1a2b3-c4d5-4678-9012-3a4b5c6d7e8f`: nueva plantilla para acceso calicial, sistema colector, posición del catéter, orina/cultivo, obstrucción y complicaciones propias.
- **Drenaje percutáneo del espacio pleural** `f1a2b3c4-d5e6-4789-a012-4b5c6d7e8f90`: nueva plantilla para catéter pleural, lateralidad, compartimento/loculaciones, posición, sistema de drenaje, volumen y control de neumotórax/expansión cuando se obtiene imagen.
- **Colecistostomía percutánea** `a2b3c4d5-e6f7-4890-b123-5c6d7e8f9012`: nueva plantilla independiente para drenaje de vesícula, con ruta transhepática/transperitoneal, posición del catéter, bilis/cultivo y colecistografía solo si se realizó.
- Se mantiene **colangiografía transhepática percutánea/drenaje biliar** `8b5f2da3-6e74-4081-ab32-4d7f9a1b3c56` como protocolo específico de vía biliar; no se fusiona con colecistostomía ni nefrostomía.

### Fuentes externas contrastadas

1. **ACR–SIR–SPR Practice Parameter for Image-Guided Drainage/Aspiration of Abscesses and Fluid Collections.** Define aspiración y drenaje de colecciones, exige adaptar la técnica a indicación/ruta, documentar localización del catéter y prever seguimiento de débito e imagen. https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=2
2. **CIRSE Standards of Practice on Nephrostomy and Ureteric Stent Placement and Exchange (2025).** Describe nefrostomía como procedimiento propio para descompresión del sistema colector, con acceso calicial, planificación de trayecto, monitorización, cultivo y seguimiento del catéter. https://link.springer.com/article/10.1007/s00270-025-04328-9
3. **SIR Quality Improvement Standards for Percutaneous Cholecystostomy and Percutaneous Transhepatic Biliary Interventions.** Distingue colecistostomía (drenaje vesicular) de acceso/drenaje transhepático de los conductos biliares. https://www.jvir.org/article/S1051044320305923/pdf
4. **RadiologyInfo — Biliary Interventions.** Diferencia drenaje biliar externo, interno-externo y colocación de catéter en vesícula mediante colecistostomía. https://www.radiologyinfo.org/en/info/biliary
5. **Percutaneous Chest Tube for Pleural Effusion and Pneumothorax.** Describe el catéter pleural guiado por imagen, elección de trayectoria/posición según aire, líquido y loculaciones, y uso de ecografía como guía habitual para colecciones pleurales. https://pmc.ncbi.nlm.nih.gov/articles/PMC9433150/
6. **Thoracostomy FAQ — ACEP.** Distingue aspiración pleural, drenaje percutáneo con catéter permanente y toracostomía abierta; no deben documentarse como si fueran el mismo procedimiento. https://www.acep.org/administration/reimbursement/reimbursement-faqs/thoracostomy-faq

**Límites:** la plantilla de colección no debe usarse para nefrostomía, drenaje pleural ni colecistostomía. La PTC/PTBD no equivale a drenaje vesicular. El débito, irrigación, succión, recambio y retirada de catéter se individualizan según órgano, dispositivo, evolución e instrucciones del equipo tratante; no se fijan automáticamente en la plantilla.



## Tanda 84B — Separación y corrección de ecografía urológica, cervical y musculoesquelética

La revisión US encontró duplicados de ecografía escrotal y peneana, mezcla de Doppler testicular/peneano, mezcla de tejidos blandos cervicales con Doppler carotídeo/yugular, y una ecografía renal/prostática que incluía testículos. También se separó el estudio diagnóstico prostático de la biopsia y se corrigieron límites de ecografía de rodilla y suprarrenal.

### Cambios aplicados

- **Escroto/testículos:** se conserva `8dc117a3-b85d-4b8e-b666-177ae7d4d125` como protocolo completo de ecografía escrotal con Doppler cuando indicado; se retira duplicado `df8d2b94-3b87-49b6-909a-f223b26e5ae8`. Se exige comparar perfusión bilateral con ajustes equivalentes y documentar flujo arterial/venoso ante dolor agudo.
- **Próstata transrectal:** `91d23331-5076-4b8a-b273-6ae745dcf265` queda como ecografía diagnóstica sin biopsia; `2dc050af-b66f-48b8-a3c8-75ffc51b4aad` queda como procedimiento de biopsia sistemática/dirigida, con ruta, fusión, sectores, cilindros, frascos y complicaciones.
- **Doppler peneano/testicular:** se retira `c3348bc9-73ad-4552-a65f-29f01da3e03d` porque mezclaba Doppler testicular con Doppler peneano y fotopletismografía. Se conserva `e2d330c4-2919-43f0-a576-03de3da4e291` como protocolo peneano dinámico completo y se retira duplicado `9da8c6d1-d64d-4b83-bd20-229d96b1ce4d`.
- **Partes blandas cervicales:** `d73d55b1-bad1-4723-8999-5876b372e71f` se limita a masas/quistes/ganglios y niveles cervicales; se retiran IMT carotídea y permeabilidad yugular del protocolo. Para patología carotídea/yugular se utiliza Doppler vascular independiente.
- **Riñón/vejiga/próstata:** `c5f35fbc-1ee4-46df-993e-e437a8662b21` conserva próstata opcional si se evalúa, pero elimina testículos, que pertenecen a ecografía escrotal.
- **Abdomen completo:** `79fe2c44-0d74-4436-ada6-882a2c77bd3a` ya no incluye útero/ovarios ni próstata como parte rutinaria del estudio; se registran solo órganos realmente incluidos/visualizados.
- **Biopsia mamaria:** `01c43271-0f58-49cd-bf9e-c5cc17600e79` elimina neumotórax como complicación esperada/rutinaria; se centra en aguja, muestra, clip si colocado, hematoma y concordancia radiológico-patológica.
- **Ecografía de rodilla:** `00793d08-412b-4528-be20-1e672a85e2b8` limita la evaluación a tendones, ligamentos colaterales accesibles, derrame, bursas y quiste de Baker; meniscos periféricos solo si visibles. No diagnostica roturas de LCA/LCP ni menisco profundo por ecografía convencional.
- **Ecografía suprarrenal:** `353d9b48-7efc-4ec7-adcc-8b256e2e11c3` exige declarar si la glándula se visualizó; una suprarrenal no identificada no se informa como normal y una ecografía negativa no excluye masa en adultos.

### Fuentes externas contrastadas

1. **ACR–AIUM–SPR–SRU Practice Parameter for Scrotal Ultrasound.** En dolor escrotal agudo se requiere Doppler; deben compararse ambos testículos con ajustes equivalentes y documentarse flujos arterial y venoso. https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=99
2. **ACR Appropriateness Criteria — Acute Onset of Scrotal Pain (2024).** Ecografía escrotal y Doppler son estudios iniciales usualmente apropiados; el Doppler no debe retrasar la valoración urgente ante sospecha clínica de torsión. https://acsearch.acr.org/docs/69363/Narrative
3. **AIUM Practice Parameter for Ultrasound Evaluation of the Prostate (2025).** La ecografía puede caracterizar volumen/anatomía y guiar biopsia, pero el ultrasonido convencional no confirma ni excluye cáncer; la biopsia es un procedimiento separado para obtener tejido. https://onlinelibrary.wiley.com/doi/full/10.1002/jum.70128
4. **AUA/SUO Early Detection of Prostate Cancer Guideline — Biopsy Technique (2023, updated 2026).** La biopsia puede ser transrectal o transperineal; fusión software/cognitiva puede usarse y se recomienda muestreo suficiente por lesión diana. https://www.auanet.org/documents/Guidelines/PDF/Early%20Detection%20Prostate%20Cancer/EDPC%20Unabridged%20FINAL.pdf
5. **AIUM–ACR–SPR–SRU Practice Parameter for Extracranial Head and Neck Ultrasound.** La evaluación de ganglios cervicales es focal o comprehensiva según indicación; Doppler carotídeo/yugular corresponde a estudio vascular diferenciado. https://onlinelibrary.wiley.com/doi/10.1002/jum.14830

**Límites:** ecografía convencional no sustituye RM para ligamentos cruzados/meniscos profundos, ni confirma cáncer prostático. Los protocolos de Doppler genitales se mantienen separados por territorio y objetivo.

## Tanda 85 — precisión de radiografía musculoesquelética y tórax portátil

Se revisaron nueve plantillas CR pendientes para corregir afirmaciones no sustentadas por la adquisición, proyecciones inseguras en trauma y hallazgos que debían condicionarse a la región realmente incluida:

- **Antebrazo** `97e3ed5a-9211-4376-939c-a148512de33c`: se exige lateralidad y se limita la descripción de codo/muñeca a articulaciones efectivamente incluidas; se señala la evaluación dirigida de muñeca/DRUJ cuando se sospecha lesión de Essex-Lopresti.
- **ATM** `3204ff79-b1ad-4380-b62b-40bf9e1ecfc2`: se distingue la proyección transcraneal de panorámica/Towne; la radiografía queda como evaluación ósea limitada, no como prueba de disco o de disfunción interna. CBCT/TC para hueso y trauma; RM para disco/tejidos blandos.
- **Cadera** `6d0e31f3-fb2c-4efe-ae68-12391af43b8b`: se eliminó la suposición de estudio bilateral y el uso indiscriminado de rana/Lauenstein. En trauma/sospecha de fractura se prioriza AP y lateral cross-table; rana solo cuando no se sospecha fractura/luxación y el posicionamiento es seguro.
- **Calcáneo** `4f2be252-9874-4db8-b383-bd3453e5ee6e`: título y técnica ahora requieren lateral y axial Harris; los ángulos de Böhler/Gissane solo se informan si son medibles en proyecciones adecuadas.
- **Codo** `deee4639-7a1f-49cc-97fe-f8cf9e3ca139`: se incorporan línea radiocapitelar, línea humeral anterior y evaluación separada de almohadillas grasas anterior/posterior; un derrame sin fractura visible no se declara normal.
- **Sacro/cóccix** `be64a7d7-ffb2-4f56-96e3-657be8d880e1`: se eliminó la afirmación de luxación sacroilíaca como hallazgo de una serie focal; las articulaciones SI solo se describen si están incluidas. Se delimitan vistas dinámicas a indicación seleccionada.
- **Tórax AP portátil** `9e0714ba-02d0-41e6-a860-31f881e089d9`: se eliminó el hallazgo normal preescrito y la atribución automática de ensanchamiento a proyección; se documentan rotación, inspiración, penetración, magnificación AP, pleura y dispositivos.
- **Tórax PA/lateral** `2b560cb1-85b7-4580-b894-191384164a6b`: se confirma que la movilidad diafragmática no puede inferirse de una radiografía estática; el índice cardiotorácico se limita a PA adecuada y no rotada.
- **Dedo(s)** `a182cdbf-0fc0-41f1-a5d0-ccb0fdfbb4be`: se exige identificar dedo y lateralidad, describir articulaciones realmente incluidas y no extrapolar hallazgos a dedos no adquiridos.

### Fuentes externas contrastadas

1. **ACR Appropriateness Criteria — Acute Hip Pain (2024 Update).** En trauma, la serie estándar incluye AP y lateral cross-table; la rana puede desplazar una fractura y no debe usarse de rutina cuando se sospecha fractura proximal. https://www.sciencedirect.com/science/article/pii/S1546144025001450
2. **ACR Appropriateness Criteria — Acute Elbow and Forearm Pain (2024).** La radiografía del área de interés es apropiada como imagen inicial; ante sospecha persistente con radiografías negativas/indeterminadas, se consideran repetición o TC según escenario. https://acsearch.acr.org/list/TopicNarrativePdf?topicId=335
3. **University of Utah — Traumatic Elbow Injury.** Describe línea radiocapitelar, línea humeral anterior y almohadillas grasas como signos indirectos de derrame/fractura oculta. https://prod.radiology.medicine.utah.edu/radiology/education/msk-ref/elbow/trauma
4. **ADA/AAOMR Patient Selection for Dental Radiography and CBCT (2025).** La panorámica puede detectar alteraciones óseas groseras pero tiene sensibilidad limitada; CBCT/TC es preferible para hueso y RM para disco y tejidos blandos de ATM. https://pmc.ncbi.nlm.nih.gov/articles/PMC13580382/
5. **ACR Practice Parameter for Chest Radiography.** El estudio estándar incluye PA erecta y lateral izquierda con inspiración completa; la técnica se modifica según condición clínica. https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=129
6. **ACR Appropriateness Criteria — Acute Trauma to the Foot.** Las vistas axiales del calcáneo pueden aumentar la especificidad y ayudar a identificar extensión intraarticular; TC caracteriza fracturas complejas. https://gravitas.acr.org/ACPortal/TopicNarrativePdf?topicId=172
7. **Merck Manual Professional — Coccyx Disorders.** Las radiografías focales AP/lateral se dirigen al cóccix; vistas dinámicas sentada/de pie se reservan para valorar inestabilidad en coccigodinia seleccionada. https://www.merckmanuals.com/professional/musculoskeletal-and-connective-tissue-disorders/coccyx-disorders/coccyx-disorders
8. **SAEM — Chest Radiograph.** La proyección AP portátil magnifica corazón/mediastino y suele tener menor inspiración y limitaciones basales frente a PA/lateral; la rotación altera la silueta. https://www.saem.org/about-saem/academies-interest-groups-affiliates2/cdem/for-students/online-education/m3-curriculum/group-diagnostic-testing/chest-radiograph

**Límites:** la radiografía simple de ATM no evalúa de forma definitiva disco articular; el ángulo calcáneo solo se informa si la imagen lo permite; la ausencia de fractura en radiografías iniciales no excluye lesión oculta si la sospecha clínica persiste. En tórax AP no se usa el índice cardiotorácico de PA ni se atribuye toda prominencia a magnificación. La plantilla no debe rellenar hallazgos normales por defecto.



## Tanda 86 — Separación de Doppler transcraneal y precisión de ecografía vascular/mamaria

Se detectaron protocolos que agrupaban adquisiciones TCD diferentes, criterios carotídeos desactualizados, un umbral biliar rígido y elastografía tiroidea incorporada al riesgo TI-RADS. También se mezclaban ecografía mamaria postratamiento e integridad de implantes.

### Cambios aplicados

- **Doppler transcraneal espectral** `d890fa99-e3ab-431c-ae38-e4cd8566b349`: se eliminan rangos normales universales por vaso; ahora se registran valores medidos, profundidad, ventana, relación de Lindegaard si calculada y contexto (edad, hematocrito, CO₂, fiebre, etc.).
- Se retira el paraguas `b7feaa49-9be1-4c14-b635-90ebec3f25bd`, que mezclaba vasoespasmo, señales microembólicas y prueba de shunt derecha-izquierda. Se crean:
  - **Monitorización de Señales Microembólicas por Doppler Transcraneal** — `c6d7e8f9-0123-4a56-bc78-d9e0f1a2b3c4`: vaso/lado, profundidad, duración, HITS/MES y revisión de artefactos.
  - **Prueba de Shunt Derecha-Izquierda con Microburbujas por TCD** — `d7e8f901-2345-4b67-8c90-e1f2a3b4c5d6`: inyección, reposo/Valsalva, HITS y escala validada; no localiza por sí sola el shunt ni diagnostica anatomía de PFO.
- **Doppler carotídeo/vertebral** `9d0ac14e-7ceb-450c-8d09-120976e097f0`: se actualiza a criterios IAC 2023. Para 50–69% se utiliza PSV 180–230 cm/s o 125–180 con ratio ICA/CCA ≥2,0 y placa; se interpreta el conjunto de parámetros. Se abandona el umbral SRU antiguo de 125 cm/s como criterio aislado.
- **Vesícula/vías biliares** `8f6409d9-4998-4ffc-b395-36458bb727af`: el colédoco se mide inner-to-inner y en el nivel indicado; el calibre se interpreta con edad, colecistectomía, opioides, síntomas y pruebas hepáticas, sin usar 6 mm como corte universal.
- **Tiroides con elastografía** `9b54072b-0c93-41be-8a81-d78efa33a3b2`: se separa elastografía de la puntuación ACR TI-RADS. El puntaje se calcula solo con composición, ecogenicidad, forma, márgenes y focos ecogénicos; los valores de elastografía dependen de técnica/equipo y no tienen corte universal.
- **Abdomen superior** `b4707649-dbb5-4bfe-867c-23ec649e0f6b`: el flujo hepatópeto de la porta solo se describe si se adquirió Doppler; no se infiere por B-mode.
- **Mama postratamiento** `69cf8295-d09a-4cfd-9ddc-672197ab93c9`: se limita a cambios posquirúrgicos, radioterapia, colecciones y recurrencia local. Se añade **Ecografía de Implantes Mamarios (Integridad/Complicaciones)** `e8f90123-4567-4c89-9d01-f2a3b4c5d6e7`, que especifica tipo de implante y escenario clínico, con MRI sin contraste como prueba preferida en muchos escenarios de sospecha de ruptura intracapsular de silicona.

### Fuentes externas contrastadas

1. **IAC Vascular Testing — Updated Recommendations for Carotid Stenosis Interpretation Criteria (2023).** Recomienda PSV ≥180 cm/s para 50% de estenosis; casos con PSV 125–180 pueden corresponder a 50–69% si ratio ICA/CCA ≥2,0 y placa significativa. Se deben valorar parámetros combinados. https://intersocietal.org/wp-content/uploads/2023/11/IAC-Updated-Recommendations-for-Carotid-Stenosis-Interpretation-Criteria_11.1.23.pdf
2. **AIUM Practice Parameter for the Performance of Transcranial Doppler Ultrasound.** Define monitorización de MES/HITS, inspección manual de señales, duración de monitorización y prueba con contraste agitado/Valsalva para shunt derecha-izquierda; son procedimientos diferenciados. https://onlinelibrary.wiley.com/doi/10.1002/jum.16234
3. **ACR TI-RADS White Paper.** La elastografía no forma parte del puntaje ACR TI-RADS; la clasificación y las recomendaciones de PAAF/seguimiento se basan en características B-mode y tamaño. https://geiselmed.dartmouth.edu/radiology/wp-content/uploads/sites/47/2019/04/TI-RADS_white_paper.pdf
4. **ACR Appropriateness Criteria — Breast Implant Evaluation (revised 2025).** La modalidad depende de tipo de implante, edad y sospecha clínica; MRI sin contraste suele ser apropiada ante sospecha de ruptura de implante de silicona, mientras US puede ser apropiada en escenarios seleccionados. https://acsearch.acr.org/docs/3100728/Narrative/
5. **Ultrasound of Bile Ducts—An Update on Measurements, Reference Values, and Their Influencing Factors (2025).** El calibre biliar varía con edad y colecistectomía; se debe medir y contextualizar, no aplicar un umbral único aislado. https://pmc.ncbi.nlm.nih.gov/articles/PMC11988351/

**Límites:** el Doppler TCD no localiza por sí solo un shunt ni sustituye ecocardiografía para anatomía de PFO. Los umbrales carotídeos dependen de validación del laboratorio. La elastografía no se suma al TI-RADS. La ecografía de implantes no se presenta como cribado universal de asintomáticas.


## Tanda 87 — Radiografía de extremidades, órbitas y estudios contrastados lacrimales/salivales

Se revisaron los protocolos CR activos pendientes de extremidades y estudios contrastados. Se corrigieron afirmaciones de normalidad de articulaciones no incluidas, campos anatómicos asumidos y técnicas obsoletas o de indicación seleccionada.

### Plantillas activas corregidas

- **Clavícula** `a83bd84f-ce0e-46e1-86c9-54a17ddbc38c`: se limita a clavícula y tercios; articulaciones AC/SC solo si se incluyen.
- **Escápula** `51aab183-e30f-4e92-aedc-76bbac45ab32`: se informa cuerpo, espina, acromion, coracoides y glenoides según vistas; no se presume articulación glenohumeral normal.
- **Fémur** `bfc2a448-d60b-466f-b526-6bc94946f525`: cadera y rodilla solo si el campo/proyecciones las incluyen; se evitan afirmaciones sobre cabeza femoral y cóndilos no visualizados.
- **Húmero** `cce02fb9-1044-40f5-97e3-52ecfeb0aa98`: se exige documentar si hombro y codo quedaron incluidos.
- **Mandíbula** `fdb6d6da-f951-4a1c-a931-9ffb0de3de5a`: se limita a sínfisis, cuerpo, ángulo, rama y cóndilos; se eliminan senos maxilares/dentición como hallazgos rutinarios.
- **Muñeca** `3f3c1ff2-3ae4-4825-99ff-831c71d2ea94`: PA, oblicua y lateral; alineación carpiana, intervalo escafolunar y DRUJ si medibles; una radiografía negativa no excluye lesión ligamentaria o fractura oculta.
- **Pierna/tibia-peroné** `4bfd7516-2234-44c0-b59b-5cf63b2eb780`: rodilla y tobillo solo si incluidos; se documentan proyecciones y limitaciones.
- **Órbitas** `3afb4410-b56b-46f2-be18-1ef847c58486`: título y contenido limitados a indicaciones seleccionadas/cribado de material radiopaco; se aclara que radiografía no sustituye CT en trauma ni excluye cuerpos extraños no radiopacos.
- **Sialografía** `27ad66c1-05cb-4697-98a7-6f28286da1ce`: se especifica glándula y conducto canulado, contraste, ramas opacificadas, estenosis, sialectasias, defectos y evacuación solo si medida; se describe como técnica de uso seleccionado.
- **Dacriocistografía** `35c73634-6bdb-4203-b87f-a0635e08601b`: se documentan puntos/canalículos, saco, conducto nasolagrimal, nivel de obstrucción, reflujo y paso nasal; contraste hidrosoluble y tiempos reales, sin umbral temporal universal.
- **Biopsia percutánea** `3df016d0-2f95-467b-96e7-73f30cf54f79`: se limita a biopsia percutánea guiada por imagen; se excluyen vías transrectal/transvaginal y biopsias mamaria/prostática con protocolos propios. Se eliminan porcentajes universales de complicación y recomendaciones automáticas.

### UUID históricos inactivos revisados como sustituidos

- `90d1d854-3649-46aa-93bd-65c92dadcb9e`: serie abdominal genérica, sustituida por proyecciones abdominales específicas.
- `0b55450b-3262-47a9-844c-d45df8ac7a1c`: artrografía multirregional, sustituida por protocolos articulares individuales.
- `64c5bc31-85bf-4613-92dd-098635f67fda`: columna multisegmentaria, sustituida por columna cervical, dorsal, lumbar y protocolos especiales.
- `f7143b95-7388-40f5-a94a-cdedcff0f5ab` y `7ec24268-c987-4f7c-9c5c-a7b559950656`: cráneo genérico/base de cráneo, conservados inactivos por indicación limitada y sustitución por protocolos anatómicos/CT.
- `b11defb6-6efd-45dc-94b6-7865633c79b3`: extremidad genérica, sustituida por protocolos de cada hueso/articulación.
- `45345550-177d-42a5-b132-5cda1601f625`: mamografía que mezclaba screening, diagnóstico y estereotaxia/BAAF, sustituida por mamografía y biopsia dedicadas.
- `cf005ab6-cca7-4b2b-93b3-8f8c61a69c90`: tórax multi-proyección, sustituido por PA/lateral, AP portátil, lordótica, decúbito y telecardiograma.
- `3dd1a38a-695e-44f4-9411-3378242be041`, `f0bd089b-1b23-4e09-a660-393b309a24ad`, `413059e6-64fc-474e-948a-6051043aa99b` y `464b646c-3c78-4e6e-b326-7776dce38839`: variantes históricas de tórax duplicadas o sustituidas por protocolos actuales específicos.
- `6b845034-8813-4b43-b643-3e645f3c242a`: paraguas de estudios urológicos contrastados, sustituido por IVU, pielografía, cistografía y uretrografía independientes.
- `5482689e-ebdf-441b-8e88-ebffda950b3e`, `53dd4f68-a4ed-4098-b66c-a8fe6a86ca66` y `99ca97e4-acaa-4d94-aa58-92d40e6e2c0c`: colangiografías paraguas, sustituidas por CPRE, PTC y colangiografía intraoperatoria.

### Fuentes externas contrastadas

1. **ACR–SPR–SSR Practice Parameter for Radiography of the Extremities.** Define vistas mínimas recomendadas: clavícula AP/AP angulada, escápula AP/lateral, húmero AP/lateral, muñeca PA/oblicua/lateral, fémur AP/lateral, tibia-peroné AP/lateral y calcáneo lateral/axial; el campo debe adaptarse al escenario clínico. https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=12
2. **ACR Appropriateness Criteria — Vision Loss/Orbital Trauma (2025).** En trauma orbitario, CT de órbitas/maxilofacial sin contraste es usualmente apropiada; radiografía de órbitas suele ser no apropiada y no excluye patología. https://acsearch.acr.org/docs/3196640/Narrative
3. **Diagnostic Work-up in Obstructive and Inflammatory Salivary Gland Disorders.** La sialografía convencional requiere canulación de Stenon/Wharton y contraste para visualizar conductos/ramas; hoy se utiliza selectivamente por la disponibilidad de US, CT y MR. https://pmc.ncbi.nlm.nih.gov/articles/PMC5463527/
4. **Dacryocystography: From Theory to Current Practice.** Describe la inyección intraductal, visualización anatómica y funcional, estenosis/obstrucción y variabilidad del tiempo de tránsito; el tiempo nasal no es un umbral fijo universal. https://pubmed.ncbi.nlm.nih.gov/30954539/
5. **AAO EyeWiki — Secondary Acquired Nasolacrimal Duct Obstruction.** Dacriocistografía es hoy poco frecuente; CT/MR se prefieren ante sospecha traumática, mecánica o tumoral. https://eyewiki.aao.org/Secondary_Acquired_Nasolacrimal_Duct_Obstruction

**Límites:** una radiografía de extremidad solo informa anatomía incluida; no se declaran normales articulaciones fuera del campo. La radiografía orbital no descarta trauma ni cuerpo extraño no radiopaco. Sialografía y dacriocistografía son procedimientos contrastados seleccionados, no estudios de cribado.

## Tanda 88 — auditoría final de UUID pendientes US y correcciones focales

Se cotejaron individualmente los 24 UUID que figuraban pendientes en el inventario de Tanda 87. Los UUID históricos inactivos se revisaron como registros de compatibilidad y no se reactivaron. Los protocolos activos se revisaron contra parámetros de práctica AIUM/ACR y ASE; se corrigieron los puntos que podían inducir a sobreinterpretación o documentación no sustentada.

### Plantillas activas modificadas

- **Glándulas salivales** `84095270-71de-4483-82dc-c165e1c63f9c`: se elimina la denominación ambigua «sialografía US». Se diferencia la ecografía anatómica de la evaluación dinámica tras estímulo secretor, sin equipararla a sialografía convencional. Se explicita qué glándulas/ductos son realmente valorables.
- **Hombro MSK** `4f65a005-efd0-4006-bdd2-7600ce6f91cd`: se elimina la pretensión de evaluar rutinariamente el labrum mediante ecografía; se delimitan manguito, bíceps, bursa y articulación AC y se exige describir maniobras dinámicas solo cuando se realizan.
- **Mama unilateral** `5d7ac432-ba7f-43fa-95c7-10f03d0237d7`: se amplía la categoría BI-RADS para no restringir el informe a 2/3/4A; se sustituye la recomendación incompleta por conducta contextual según categoría y correlación multimodal.
- **Riñón y vejiga** `195d715b-1c96-4b6c-b00a-c877dd8ee2eb`: se elimina la asignación de Bosniak I a partir de ecografía convencional; se describen criterios ecográficos de quiste simple y se separa la clasificación Bosniak de la caracterización ecográfica.
- **Ganglios cervicales** `7c74dd64-cda8-4f3c-aac6-14fe6fc5f3ee`: se alinea el barrido con niveles II-VI del título, se separa la evaluación tiroidea cuando se realiza y se prohíbe aplicar ACR TI-RADS a ganglios.
- **Partes blandas genérica** `1689107a-26fd-4b6d-abc1-a6831392527a`: se exige demostrar hernia con maniobra dinámica y documentar defecto, contenido y reducibilidad; se precisa la descripción de cuerpo extraño.
- **Partes blandas focal** `27450fa5-f446-486f-bda2-d98c8141d96b`: se sustituye la «palpación ecoguiada» por correlación con el punto clínico y se exige describir plano anatómico, maniobras dinámicas y criterios morfológicos antes de asignar etiología.

### UUID cotejados sin cambios de contenido activo

Los siguientes UUID se revisaron y no requirieron modificación en esta tanda: `2900f70a-489d-42ee-b933-aa7fa0b2f45c` (páncreas), `16f968de-bd6c-406f-bbdf-763b91136571` (paratiroides), `e723ff39-e244-4b19-923b-99636dc22ed3` (pelvis transabdominal), `5f0ff94a-dd84-45f9-b714-7ddd6343d569` (tiroides/cuello), `f1a0c001-0001-4000-8000-000000000002` (embarazo temprano transvaginal) y `f1a0c001-0001-4000-8000-000000000003` (Doppler de arterias renales).

### UUID históricos/inactivos cotejados; se conserva su estado

- `ac761238-6a22-4943-9069-2ec61bcf9110` — ecografía abdominal multirregional.
- `8bca37ec-18d5-4d9c-bbb4-0a02240886d3` — ecocardiograma transtorácico heredado.
- `5f8fd408-2cda-44d2-a4dd-80222dd39c5f` — ecografía mamaria bilateral/unilateral genérica.
- `5a73e602-5130-496b-957f-ea1d3e7a1b90` y `32b6981f-0c3e-44e7-8c9a-968dee3e99cf` — paraguas obstétricos por trimestre y múltiples subprotocolos.
- `00b5c1aa-480a-4c1e-96df-ea4e676014d8` — paraguas MSK/pediátrico multirregional.
- `4dca4de3-5dad-43d6-b06a-2a6358ee117c` y `be92e619-ea8d-4157-bcc0-b6b4afa6f1a0` — paraguas pélvico/obstétrico de múltiples vías.
- `e65e1b44-24c0-45ef-934e-206277ccb083` — paraguas urológico/vascular multiterritorio.
- `c829b4d0-fc8f-4fbe-9760-0c1379baef6f` — Doppler arterial de miembros superiores e inferiores combinado.
- `1d2290a5-f179-4ecc-87fa-348de5e35497` — Doppler vascular multiterritorio.

### Fuentes externas contrastadas

1. **ACR–AIUM–SPR–SRU Practice Parameter for Ultrasound Examination of the Abdomen and/or Retroperitoneum (revisión 2026).** El alcance depende de la indicación; los órganos no examinados no deben darse por evaluados. El examen renal completo requiere planos longitudinal/transversal y medición renal; la hernia se caracteriza con defecto, contenido y maniobras dinámicas cuando proceda. https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=189&ReleaseId=2
2. **AIUM Practice Parameter for the Performance of Standard Diagnostic Obstetric Ultrasound.** Define los elementos por trimestre, límites de visualización, biometría, anatomía y cervicometría; los elementos no evaluables deben documentarse y el Doppler no se incorpora indiscriminadamente. https://onlinelibrary.wiley.com/doi/10.1002/jum.16406
3. **ACR Practice Parameter for the Performance of a Breast Ultrasound Examination / AIUM Breast parameter listing.** Sustenta la documentación focal y la integración con BI-RADS y otras modalidades; no corresponde imponer un intervalo universal aislado del contexto. https://www.aium.org/resources/practice-parameters/breast
4. **AIUM Practice Parameter for the Performance of the Musculoskeletal Ultrasound Examination.** Delimita la exploración musculoesquelética por región e indicación; la ecografía tiene limitaciones para estructuras intraarticulares profundas y la exploración de cuerpos extraños requiere localización y relación con tejidos vecinos. https://onlinelibrary.wiley.com/doi/10.1002/jum.16228
5. **AIUM Practice Parameter for Diagnostic Ultrasound of the Thyroid and Extracranial Head and Neck.** Exige localización y morfología ganglionar, y distingue evaluación tiroidea, paratiroidea y ganglionar. https://onlinelibrary.wiley.com/doi/10.1002/jum.16251
6. **ASE Guidelines for Performing a Comprehensive Transthoracic Echocardiographic Examination in Adults (2019).** Recomienda cuantificación volumétrica biplanar de FEVI cuando no se dispone de 3D; las medidas lineales aisladas no sustituyen la cuantificación volumétrica. https://www.asecho.org/wp-content/uploads/2019/01/2019_Comprehensive-TTE.pdf
7. **AIUM Practice Parameter — Abdomen or Retroperitoneum (2026).** Se usa como referencia complementaria para alcance y documentación de abdomen y riñones. https://www.aium.org/resources/practice-parameters/abdomen-or-retroperitoneum

**Límites:** esta revisión del catálogo no valida por sí sola la calidad de adquisición, la competencia del operador ni los informes clínicos reales. Los protocolos históricos permanecen inactivos; no se reactiva ningún paraguas por el hecho de haber sido revisado.

## Tanda 89 — separación de ecografía de partes blandas y corrección de plantilla contaminada

La revisión crítica posterior al inventario 528 detectó que la Tanda 88 había dejado activa una plantilla que seguía agrupando indicaciones distintas. Se corrige la clasificación por pregunta clínica y técnica, sin afirmar que todos los casos de partes blandas sean intercambiables.

### Cambios en US

- **Se desactiva** `1689107a-26fd-4b6d-abc1-a6831392527a` — «Ecografía Partes Blandas Genérica (Masa, Absceso, Hematoma, Cuerpo Extraño, Lipoma, Hernia, Ganglión)». Era un paraguas activo que mezclaba objetivos y maniobras incompatibles como plantilla única.
- **Se refocaliza** `27450fa5-f446-486f-bda2-d98c8141d96b` como «Ecografía de Masa Superficial de Partes Blandas»: caracterización morfológica de una masa, relación con fascia y estructuras vecinas, dimensiones, compresibilidad y Doppler; ya no enumera hernia, absceso, hematoma ni cuerpo extraño como diagnósticos intercambiables.
- Se crean cinco protocolos independientes:
  - `a1d4f6c8-2b30-4e91-8a72-5c6d7e8f9012` — Colección/absceso de partes blandas.
  - `b2e5a7d9-3c41-4f02-9b83-6d7e8f901234` — Hematoma de partes blandas.
  - `c3f6b8e0-4d52-4013-ac94-7e8f90123456` — Detección y localización de cuerpo extraño.
  - `d4a7c9f1-5e63-4124-bda5-8f9012345678` — Hernia de pared abdominal/región inguinal con evaluación dinámica.
  - `e5b8d0a2-6f74-4235-ceb6-90123456789a` — Quiste ganglionar/ganglión.
- Se mantienen separadas las plantillas específicas existentes para partes blandas cervicales y regiones musculoesqueléticas; no se sustituyen por estos protocolos.

### Fuentes externas contrastadas

1. **AIUM Practice Parameter for the Performance of the Musculoskeletal Ultrasound Examination (2023).** Para masas superficiales especifica evaluación en ejes ortogonales, dimensiones, relación con fascia y estructuras vecinas, compresibilidad y Doppler; para cuerpos extraños describe artefactos, reacción inflamatoria y localización respecto a estructuras adyacentes. https://onlinelibrary.wiley.com/doi/10.1002/jum.16228
2. **ACR Appropriateness Criteria — Soft Tissue Masses (2022).** La ecografía o radiografía son apropiadas como imagen inicial de una masa superficial; la masa profunda requiere un enfoque distinto y la RM suele ser apropiada tras estudios iniciales no diagnósticos. https://acsearch.acr.org/docs/69434/Narrative/
3. **AIUM Practice Parameter for the Performance of an Ultrasound Examination of the Abdomen and/or Retroperitoneum (revisión 2026).** Para sospecha de hernia de pared abdominal exige documentar defecto, contenido y relación anatómica; Valsalva y cambios de posición pueden ayudar a demostrar hernia y reducibilidad. https://onlinelibrary.wiley.com/doi/pdfdirect/10.1002/jum.70430
4. **Wagner et al., Ultrasound of Soft Tissue Masses and Fluid Collections (2019).** Revisión de masas y colecciones superficiales, con énfasis en los diagnósticos diferenciales y el riesgo de confundir hematoma con tumor. https://pubmed.ncbi.nlm.nih.gov/30928084/
5. **Society of Radiologists in Ultrasound Consensus Conference Statement — Ultrasonography of Superficial Soft-Tissue Masses (2022).** Describe hallazgos y diferenciales de gangliones, incluyendo morfología quística, vascularidad Doppler, posible cuello de comunicación y lesiones que pueden simular una masa. https://x-ray.ca/wp-content/uploads/2026/02/Soft-Tissue-Masses-Best-Practice.pdf

### Corrección de integridad de datos en CR

- `547ab5f3-0ed2-4ce9-9042-d946199d6c5b` — «Angiografía Selectiva de Carótidas»: los textos heredados de `defaults.Hallazgos`, `defaults.Impresión Diagnóstica` y `defaults.Recomendaciones` contenían contenido de flebografía/mielografía, pese a que las secciones estructuradas describían arteriografía carotídea. Se alinearon los cuatro `defaults` con sus secciones de angiografía. No se cambió la indicación ni se añadió una recomendación terapéutica.

### Estado de la tanda

Cinco UUID nuevos activos; un UUID paraguas pasa a inactivo; una plantilla focal se refina. La separación responde a diferencias en la pregunta clínica, adquisición dinámica y criterios de documentación. Las referencias respaldan los elementos técnicos descritos, pero no constituyen certificación institucional ni validación prospectiva.

## Tanda 90 — separación anatómica y procedimental en CR, MR y US

La revisión semántica encontró agrupaciones activas que no se justificaban por compartir modalidad: mano y muñeca en una misma plantilla, vertebroplastia y cifoplastia, colocación y recambio de nefrostomía, artro-RM directa dentro de RM convencional de hombro, mano y muñeca en RM, y tobillo y pie en ecografía MSK.

### Cambios en CR

- Se desactiva `ebc8d17c-04a9-430c-ae41-4d97805a32ae` — «Radiografía de Mano y Muñeca»: ya existían plantillas activas separadas para mano y muñeca, por lo que el registro combinado era redundante y podía producir un informe de dos regiones cuando solo se adquirió una.
- `14bfec3a-c0c6-4265-b878-571b09ca8784` queda como **Vertebroplastia Percutánea**, sin balón.
- Se crea `f4b5c6d7-e8f9-4012-ab34-567890abcdef` — **Cifoplastia con Balón Percutánea**, con documentación de balón, expansión/cavidad y cementación.
- `e0f1a2b3-c4d5-4678-9012-3a4b5c6d7e8f` queda como **Colocación de Nefrostomía Percutánea**.
- Se crea `a5c7e9f1-2345-4b67-8c90-d1e2f3a4b5c6` — **Recambio de Catéter de Nefrostomía Percutánea**, con registro del catéter previo, intercambio sobre guía y posición final.

### Cambios en MR

- `ce49695b-391b-4e0d-89d6-5700d0d99170` queda como **RM de Hombro sin Contraste Intravenoso**; se retira la artrografía directa de la técnica de RM convencional.
- Se crea `b6d8f0a2-3456-4c78-9d01-e2f3a4b5c6d7` — **Artro-RM Directa de Hombro**, con punción intraarticular, distensión, contraste intraarticular y evaluación labrocapsular diferenciados del gadolinio IV.
- `9e3b1235-d09d-46e4-9794-30543d9a45e7` queda como **RM de Muñeca** y excluye metacarpianos/falanges.
- Se crea `c7e9f1a3-4567-4d89-a012-f3a4b5c6d7e8` — **RM de Mano**, centrada en metacarpianos, falanges, articulaciones y tendones digitales.
- Se retiraron de estas plantillas recomendaciones automáticas de cirugía, inmovilización y controles con intervalos fijos; el informe describe hallazgos y limitaciones, no decide tratamiento.

### Cambios en US

- `a8ecebd3-e1d0-41c1-b4d9-d6fb16dd96a9` queda como **Ecografía MSK de Muñeca**, sin barrido rutinario de articulaciones MCP/IP ni tendones digitales.
- Se crea `d8f0a2b4-5678-4e90-b123-a4b5c6d7e8f9` — **Ecografía MSK de Mano**, con evaluación de tendones digitales, poleas, placas volares y articulaciones MCP/IP.
- `6f47d85b-f825-4fe5-b6be-f4a497e4c19a` queda como **Ecografía MSK de Tobillo**, sin incluir fascia plantar ni antepié.
- Se crea `e9f1a3c5-6789-4f01-c234-b5c6d7e8f901` — **Ecografía MSK de Pie**, centrada en fascia plantar, antepié, articulaciones y tendones distales.

### Fuentes externas contrastadas

1. **ACR Appropriateness Criteria — Chronic Shoulder Pain / labral pathology.** Distingue MRI convencional sin contraste IV y artro-RM directa como procedimientos alternativos según la pregunta clínica; la artro-RM aporta distensión intraarticular y mayor sensibilidad en escenarios seleccionados de patología labral. https://acsearch.acr.org/docs/3101482/narrative/
2. **ACR–SPR–SSR Practice Parameter for MRI of the Shoulder.** Distingue RM sin contraste, RM con contraste IV y artrografía directa con contraste intraarticular; cada técnica debe quedar identificada en el informe. https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=45&ReleaseId=2
3. **RadiologyInfo/ACR-RSNA — Vertebroplasty & Kyphoplasty (revisado 2026).** La vertebroplastia introduce cemento directamente; la cifoplastia incorpora balón para crear una cavidad antes de cementar. La diferencia técnica justifica plantillas de procedimiento separadas. https://www.radiologyinfo.org/en/info/vertebro
4. **CIRSE Standards of Practice on Nephrostomy and Ureteric Stent Placement and Exchange (2025).** Referencia de práctica para colocación y recambio de nefrostomía; ambos procedimientos requieren documentar el contexto y los pasos técnicos correspondientes. https://link.springer.com/article/10.1007/s00270-025-04328-9
5. **AIUM Practice Parameter for the Performance of the Musculoskeletal Ultrasound Examination.** Sustenta exploraciones dirigidas por región anatómica, técnica de alta resolución, evaluación de tendones/estructuras y documentación de las estructuras efectivamente examinadas. https://onlinelibrary.wiley.com/doi/10.1002/jum.16228
6. **ACR–SPR–SSR Practice Parameter for Radiography of the Extremities.** Referencia para vistas y cobertura anatómica de radiografías de mano y muñeca como regiones diferenciadas. https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=12
7. **ACR Appropriateness Criteria — Chronic Hand and Wrist Pain (2023 update).** Distingue la evaluación de dolor crónico de mano y muñeca; MRI sin contraste IV puede ser apropiada para preguntas diferentes en mano y muñeca, y la artro-RM se reserva para escenarios específicos de muñeca. https://acsearch.acr.org/docs/69427/Narrative/
8. **ACR–SPR–SSR Practice Parameter for MRI of the Wrist.** Define cobertura y planos de RM de muñeca, incluidos TFCC, ligamentos intrínsecos, tendones y canal carpiano; la cobertura se centra en carpo y bases metacarpianas, no equivale a una RM de mano completa. https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=147
9. **ACR Practice Parameter for MRI of the Fingers or Toes.** Sustenta la evaluación dedicada de tendones flexores/extensores, poleas anulares, placas volares, ligamentos y lesiones de falanges/dedos. https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=10

**Límites:** las referencias sustentan diferencias técnicas y de alcance; no certifican la ejecución local ni convierten parámetros de un fabricante o institución en estándares universales.


## Tanda 91 — separación de mielografía, TIPS y RM de tobillo/pie

### Cambios en CR

- `55956787-9dea-43f5-b29f-2cf33663a1af` queda como **Creación de TIPS**: acceso inicial, cateterización de vena hepática, punción portal, colocación de stent y gradiente portosistémico pre/post.
- Se crea `a7c9e1f3-5b6d-4f80-9a12-c3d5e7f90123` — **Revisión de TIPS**, centrada en venografía del shunt implantado, manometría, localización de disfunción y maniobras realizadas (angioplastia, extensión/restenting, trombectomía o embolización solo si se efectuaron).
- `ecc301a3-d6b9-451b-b0f0-46c83411ea1d` queda como **Mielografía Cervical**.
- Se crean `b8d0f2a4-6c8e-4012-a345-d6e8f0a1b2c3` — **Mielografía Torácica** y `c9e1f3a5-7d9f-4123-b456-e7f901a2b3c4` — **Mielografía Lumbar**. Cada una documenta región objetivo, distribución del contraste, acceso utilizado y cobertura efectiva; no presupone punción cervical directa ni que se hayan estudiado todos los niveles.

### Cambios en MR

- `e08dc2c9-200d-4794-b859-f09685cc8548` queda como **RM de Tobillo**, con cobertura de mortaja, sindesmosis, ligamentos, tendones y articulación tibiotalar/subtalar; excluye fascia plantar y antepié.
- Se crea `f8b0d2e4-6a8c-4e10-9f32-b4c6d8e0f123` — **RM de Pie**, centrada en tarso, metatarsianos, falanges, fascia plantar, placas plantares y antepié.

### Fuentes externas contrastadas

1. **EASL Clinical Practice Guidelines on TIPS (Journal of Hepatology, 2025).** Diferencia la creación del TIPS de la revisión de una derivación existente; la revisión se basa en evaluación morfológica angiográfica y medición de gradientes, en contexto de sospecha clínica o Doppler de disfunción. No existe un umbral Doppler aislado que justifique revisión automática. https://www.journal-of-hepatology.eu/article/S0168-8278%2825%2900066-2/fulltext
2. **ACR–ASNR–SPR Practice Parameter for Myelography and Cisternography.** Describe la administración intratecal y el uso de fluoroscopia/TC-mielografía, con acceso lumbar o cervical según caso y cobertura del territorio opacificado. https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=64&ReleaseId=2
3. **RadiologyInfo — Myelography (revisado 2026).** Explica el objetivo anatómico de la mielografía y que el contraste se administra habitualmente por vía lumbar, aunque el acceso cervical puede utilizarse en casos seleccionados; la región objetivo y la distribución deben documentarse. https://www.radiologyinfo.org/en/info/myelography
4. **ACR Appropriateness Criteria — Chronic Ankle Pain (revisión 2026).** Trata tobillo como región de estudio propia y distingue evaluación de ligamentos, tendones, lesión osteocondral y estructuras profundas. https://acsearch.acr.org/docs/69422/Narrative/
5. **ACR Appropriateness Criteria — Chronic Foot Pain (revisión 2025).** Trata pie como región diferenciada; contempla fascia, tendones/ligamentos, lesiones óseas, articulaciones y tejidos blandos del pie. https://acsearch.acr.org/docs/69424/Narrative/

**Límites:** la separación de plantillas delimita qué región y qué procedimiento se documentan; no obliga a realizar intervenciones ni a ampliar cobertura anatómica no adquirida.

## Tanda 92 — corrección de nomenclatura e interpretación de DXA según ISCD

La revisión de las dos plantillas densitométricas activas detectó una discordancia de nomenclatura y alcance: la plantilla central se llamaba «DEXA ... Cuerpo Total» aunque su técnica y descripción eran DXA central de columna/cadera; la segunda mezclaba en el título múltiples sitios y complementos sin exigir claramente que VFA/TBS se hubieran realizado.

### Cambios

- `7477c241-938f-4ccc-a60b-dfbd0161036f`: pasa a **Densitometría Ósea Central (DXA - Columna Lumbar / Cadera)**. Se elimina «Cuerpo Total» del nombre y se delimita el estudio a los sitios centrales realmente adquiridos. Se precisan T-score frente a Z-score por grupo, sitios válidos para clasificación, exclusiones vertebrales, comparabilidad y LSC.
- `52590944-9bc6-40a6-b499-b77085428f12`: pasa a **DXA Central con Evaluación Vertebral (VFA) y TBS — cuando realizados**. VFA y TBS se consignan solo si se adquirieron/procesaron; el antebrazo 33% solo si está indicado. Se incorporan vértebras no evaluables, deformidades, compatibilidad con fractura y límites técnicos de TBS.
- Se mantiene inactivo el registro histórico que mezclaba DXA con ultrasonido cuantitativo; el QUS de calcáneo conserva su plantilla propia y no se equipara a DXA central.

### Fuente externa cotejada

1. **International Society for Clinical Densitometry (ISCD), 2023 Adult Official Positions.** Es la fuente primaria para nomenclatura DXA, selección de T-score/Z-score, sitios diagnósticos, contenido de informe VFA y uso de TBS. Especifica T-score para mujeres posmenopáusicas y hombres ≥50 años; Z-score para mujeres premenopáusicas y hombres <50 años; componentes obligatorios del informe VFA; TBS en adultos ≥40 años, dentro del rango de IMC del fabricante, sin reportarlo ante artefacto estructural/patológico severo y sin usarlo aisladamente para decidir tratamiento. https://iscd.org/official-positions-2023/ (texto oficial: https://iscd.org/text-based-official-adult-positions/)
2. **ISCD 2023 Adult Positions — BMD reporting.** Define Z-score ≤−2,0 como «por debajo de lo esperado para la edad» en los grupos correspondientes y limita el diagnóstico densitométrico en hombres menores de 50 años. https://iscd.org/wp-content/uploads/2024/03/2023-ISCD-Adult-Positions.pdf

### Guardarraíles

Se añade una prueba de catálogo que protege la distinción DXA central frente a VFA/TBS, la nomenclatura DXA y los límites de uso de TBS. La revisión de esta tanda no convierte la plantilla en una herramienta de diagnóstico automático ni sustituye la interpretación clínica.

## Tanda 93 — eliminación de textos genéricos en radiografía y HSG

La inspección directa de las plantillas activas encontró 11 registros con «Estudio realizado según protocolo estándar» y/o hallazgos normales preescritos que podían afirmar estructuras normales sin que el usuario documentara lo observado. Se reemplazaron técnica y hallazgos por campos anatómicos/procedimentales específicos, con vistas y estructuras condicionales a la adquisición real.

### Plantillas actualizadas (CR)

- `a33d93bb-071f-4b6d-8eff-664c4a616cee` — columna cervical: cobertura C1-T1, odontoides y unión cervicotorácica solo si evaluables; se evita que una serie incompleta descarte lesión.
- `a181ce5d-6d27-41c5-8ed7-b95aba359fbf` — columna torácica: numeración, uniones, acuñamiento y niveles realmente incluidos.
- `8abc3ff0-6958-4866-bcde-fccdd2f7c825` — columna lumbar: niveles, pars, facetas, listesis y vistas dinámicas solo si adquiridas.
- `ee08946c-9d41-4c1e-a3ce-ffc64ddb46d8` — región lumbosacra: L4-S1 y sacroilíacas solo en campo visible.
- `b47e3489-0a69-4e42-8573-ea5677b91db5` — costillas: lateralidad, arcos evaluados, proyecciones y radiografía de tórax asociada; no se extrapola a lado no estudiado.
- `2bd7920e-6fa6-41a0-875e-12eeae8a3793` — HSG: exclusión de embarazo según protocolo, fase del ciclo, cavidad, trompas derecha/izquierda por separado, derrame peritoneal, obstrucción e intravasación; no se preasume permeabilidad.
- `fba69f10-3f15-4a06-820d-fe12433d3819` — hombro: vistas efectivamente realizadas y alineación solo en proyecciones que la permiten; se elimina la afirmación automática de acromion tipo I/II y ausencia de calcificación.
- `26fda4b0-73b4-45be-a0f7-ab87847abe5c` — pelvis AP: anillo pélvico y caderas por separado; se limitan conclusiones al campo.
- `fe22a51e-7ad6-4e52-a79f-55f0b8df9410` — pie: vistas, carga y evaluación de Lisfranc/deformidad condicionadas a técnica real.
- `5ca1e76b-86a2-40a0-b1b8-ab856a4dd474` — tobillo: mortaja, sindesmosis y mediciones solo si valorables; no se declara integridad ligamentaria por radiografía.
- `ae073379-7025-4faa-8b12-c95ff93033bc` — KUB: calcificaciones radiopacas y limitaciones; se aclara que no excluye litiasis.

### Fuentes externas cotejadas

1. **ACR Practice Parameter for the Performance of Hysterosalpingography (revisado 2022).** HSG evalúa canal cervical, cavidad uterina, trompas y cavidad peritoneal durante la inyección transcervical de contraste bajo fluoroscopia; el documento también describe exclusión de embarazo, cautelas por infección/sangrado y riesgo de intravasación. https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=139&ReleaseId=2
2. **ACR–ASSR–SPR–SSR Practice Parameter for the Performance of Spine Radiography (revisado 2022).** Define vistas rutinarias y cobertura de columna cervical, torácica y lumbosacra, con vistas adicionales según indicación; destaca que la unión cervicotorácica debe evaluarse cuando sea necesario y que la imagen avanzada puede ser preferible ante sospecha de lesión medular/ligamentaria. https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=152&ReleaseId=2
3. **ACR–SPR–SSR Practice Parameter for Radiography of the Extremities.** Especifica las vistas habituales por región: hombro, pelvis, tobillo y pie; las vistas adicionales dependen del escenario clínico. https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=12
4. **ACR Appropriateness Criteria — Chronic Shoulder Pain.** Describe combinaciones de AP interna/externa, Grashey, Y escapular y axilar; las vistas axilar/Y se añaden cuando existe pregunta de inestabilidad o luxación. https://acsearch.acr.org/list/TopicNarrativePdf?topicId=241
5. **ACR Appropriateness Criteria — Rib Fractures.** La radiografía de tórax suele ser apropiada en trauma menor limitado a costillas; las vistas dedicadas de costillas pueden ser apropiadas en escenarios seleccionados y no sustituyen la valoración de complicaciones torácicas. https://acsearch.acr.org/docs/69450/Narrative/
6. **ACR Appropriateness Criteria — Acute Onset Flank Pain / Urolithiasis.** KUB puede mostrar cálculos radiopacos, pero no todos son visibles y flebolitos/calcificaciones vasculares pueden simularlos; la TC sin contraste es habitualmente la modalidad más apropiada en la sospecha inicial de cólico renal en adultos no embarazados. https://acsearch.acr.org/docs/69362/Narrative/

### Pruebas añadidas

Se añade una prueba que protege estos 11 UUID contra el retorno de técnica genérica y hallazgos normales automáticos, y exige que HSG describa ambas trompas, intravasación y exclusión de embarazo, y que KUB conserve su advertencia de sensibilidad limitada.

**Límites:** las recomendaciones de ACR son parámetros de práctica y criterios de adecuación, no reglas rígidas ni certificación del protocolo de cada centro. La plantilla no debe imponer proyecciones, intervenciones ni conclusiones que no se hayan realizado o demostrado.

## Tanda 94 — plantillas vasculares invasivas y TC con hallazgos normales precargados

La revisión semántica detectó plantillas activas que afirmaban permeabilidad, flujo normal, ausencia de lesión o anatomía normal sin campos que obligaran a documentar el territorio estudiado. También se detectaron recomendaciones terapéuticas automáticas y mezcla de procedimientos que no son equivalentes.

### Cambios

- `02b045b8-e65e-4b27-911d-e9a3d72727df` — **Linfangiografía**: distingue acceso intranodal de canulación linfática, registra territorio opacificado, progresión, extravasación y segmentos no visualizados; elimina «canales normales» y recomendaciones automáticas de fisioterapia/cirugía.
- `61e51638-b257-455e-8424-a521504e0296` — **Angiografía Aorto-Ilio-Femoro-Poplítea (± Runoff Distal)**: describe por segmentos y limita el runoff a lo realmente opacificado; elimina afirmaciones globales de permeabilidad y recomendaciones automáticas de antiagregación/revascularización.
- `de928483-be4b-4be0-a667-39589f5b3306` — **Cavernosografía y/o Cavernosometría Dinámica**: separa los parámetros de presión/flujo de cavernosometría de la visualización de fuga en cavernosografía; no mezcla los umbrales del Doppler peneano con estos procedimientos.
- `2e8635f3-37d3-4166-ab8d-a64e3cf4e83e` — **Faloarteriografía Selectiva**: registra arterias selectivamente estudiadas y elimina el supuesto de fuga venosa, que no se puede inferir de una arteriografía.
- `acf53a02-3acf-4186-a457-a3be38a69fdf` — **Arteriografía Espinal / Medular Selectiva**: exige enumerar pedículos cateterizados y territorios no estudiados; una exploración negativa solo se refiere a los territorios evaluados.
- `6d2a5247-290e-4dfb-97d1-ce7d36050eb2` — **Colono-TC**: exige documentar preparación, distensión y segmentos evaluables; C-RADS se asigna según calidad y versión vigente. No se declaran normales apéndice, ciego ni segmentos no evaluables por defecto.
- `cf8d1d77-42b2-4917-ac71-f12888030d39` — **TC de Cráneo sin Contraste**: se reemplaza el párrafo normal precargado por evaluación estructurada de parénquima, hemorragia, efecto de masa, sistema ventricular, fosa posterior, hueso y limitaciones.
- `39006ba9-430a-4231-bf07-73255a8b3ab9` — **TC de Macizo Facial y/o Órbitas**: separa el territorio adquirido y registra contenido orbitario y fracturas por estructura, sin asumir órbitas/senos normales si no están cubiertos.

### Fuentes externas cotejadas

1. **ACR CT Colonography Reporting & Data System (C-RADS), versión 2023.** Define C0 para preparación/distensión inadecuadas, C1 para colon normal/lesiones benignas y categorías para pólipos y hallazgos extracolónicos; justifica documentar calidad por segmento antes de asignar categoría. https://www.acr.org/clinical-resources/clinical-tools-and-reference/reporting-and-data-systems/c-rads
2. **Yee et al., CT Colonography Reporting and Data System (C-RADS): Version 2023 Update, Radiology.** Detalla las categorías C0–C4 y la repercusión de segmentos colapsados o preparación insuficiente. https://pubs.rsna.org/doi/10.1148/radiol.232007
3. **Lymphatic Imaging: Current Noninvasive and Invasive Techniques.** Describe linfangiografía intranodal guiada por ecografía, acceso al ganglio inguinal, progresión del contraste y riesgo de extravasación por punción/inyección inadecuadas. https://pmc.ncbi.nlm.nih.gov/articles/PMC7394578/
4. **Endovascular Treatment of Spinal Arteriovenous Lesions: Beyond the Dural Fistula.** Explica la angiografía espinal selectiva como prueba de referencia para lesiones arteriovenosas y la necesidad de cateterizar los pedículos segmentarios pertinentes; un estudio incompleto no permite excluir lesión fuera del territorio estudiado. https://pmc.ncbi.nlm.nih.gov/articles/PMC7965544/
5. **Percutaneous Treatment of Venous Erectile Dysfunction.** Distingue Doppler dúplex peneano, cavernosometría dinámica (presión/flujo) y cavernosografía (visualización de fuga venosa); estos resultados no deben mezclarse ni interpretarse con umbrales intercambiables. https://pmc.ncbi.nlm.nih.gov/articles/PMC7884342/
6. **BSSM Guidelines on Erectile Dysfunction (2018).** Reserva arteriografía peneana para escenarios seleccionados con evidencia de insuficiencia arterial y posible reconstrucción; cavernosometría/cavernosografía son pruebas especializadas, no exploraciones rutinarias. https://www.bssm.org.uk/wp-content/uploads/2023/02/BSSM-ED-guidelines-2018-1.pdf

### Pruebas añadidas

Se incorporan aserciones para los ocho UUID: campos específicos, ausencia de defaults y límites de interpretación para territorios no estudiados, pruebas vasculares diferenciadas y C-RADS condicionado a la calidad técnica.

**Límites:** las fuentes de procedimientos vasculares especializados incluyen revisiones técnicas y guías de sociedades; no equivalen a una norma universal ni sustituyen protocolos locales. La plantilla no diagnostica por sí sola ni prescribe intervención.

## Tanda 95 — eliminación de órdenes terapéuticas y seguimientos rígidos en RM/DMSA

La auditoría de recomendaciones encontró plantillas de RM que incluían fisioterapia, cirugía, biopsia, punción lumbar, infiltración, tratamientos modificadores o controles por imagen en plazos fijos. Una plantilla de informe no debe convertir un hallazgo aislado en una orden terapéutica ni imponer intervalos universales. Se reescribieron 10 plantillas de RM y una de medicina nuclear para separar hallazgos, comunicación urgente cuando corresponda y decisiones del equipo tratante.

### Plantillas actualizadas

- `b969d09d-d5e5-42f0-bc5a-be309edcc857` — RM de ATM: elimina férula, fisioterapia, artrocentesis/artroscopia y control fijo como recomendaciones predeterminadas.
- `4485e17c-dbcc-4cf4-aa77-f9428ba73f7d` — RM de cadera: elimina fisioterapia/artroscopia automáticas y condiciona la comunicación ante sospecha de infección.
- `b04a19ef-8738-423f-a416-57b2ff9d0938` — RM de esclerosis múltiple: elimina el intervalo universal 6–12 meses y la indicación automática de terapia modificadora.
- `a82bc5f4-8882-4eab-a5e0-833ab3e4d1b1` — RM de tumor cerebral: elimina la recomendación de biopsiar necesariamente el componente de mayor rCBV y el control universal a 6–8 semanas; RANO exige comparabilidad técnica y la decisión temporal depende de tumor/tratamiento.
- `8fa79cf2-1624-4aba-84e2-4bf3b6c28d95` y `44c0ec85-c107-45bd-b0b4-030b11fee599` — RM cerebral: eliminan punción lumbar, biopsia, resección y controles fijos automáticos; estudios adicionales quedan condicionados a pregunta clínica, diagnóstico diferencial y contraindicaciones.
- `cf0ff502-8a6a-4421-ab12-ba65e32dd63d` — RM de mielopatía: conserva la necesidad de comunicación urgente ante compresión relevante, pero no ordena descompresión ni punción lumbar desde la plantilla.
- `c7c9ef86-891f-43f3-8bc7-16cf83ceb66a` — RM lumbar: elimina fisioterapia, infiltración por umbral temporal y cirugía como recomendaciones automáticas; mantiene comunicación urgente ante cauda equina/lesión aguda.
- `c98e4348-63e0-4360-b932-505b838aa283` — RM multiparamétrica de próstata: biopsia y vigilancia dependen de PI-RADS, densidad de PSA, tacto, antecedentes y riesgo; elimina biopsia o RM a 6 meses como mandato universal.
- `7128d087-e578-4489-9503-2c182bfe2b6a` — RM de rodilla: elimina fisioterapia, reconstrucción, reparación meniscal y control a 3–6 meses como órdenes automáticas.
- `e21a6a10-9c3d-4a5b-8f21-001000000005` — DMSA: conserva el mínimo de **6 meses** para valorar cicatriz cortical permanente tras infección urinaria, según guía SNMMI/EANM; la necesidad de repetir el estudio se individualiza. No equipara defectos agudos a cicatriz madura.

### Fuentes externas cotejadas

1. **SNMMI/EANM Practice Guideline on Pediatric [99mTc]Tc-DMSA Renal Cortical Scintigraphy (2022).** Señala que un defecto agudo puede resolverse y que el estudio para valorar cicatriz permanente debe realizarse como mínimo aproximadamente seis meses tras la infección; la persistencia de defectos y la retracción/pérdida de volumen apoyan cicatriz. https://link.springer.com/article/10.1007/s40336-022-00484-x
2. **RANO 2.0 — Response Assessment in Neuro-Oncology (2023).** Recomienda protocolos comparables entre evaluaciones y define criterios de respuesta/progresión; no convierte un intervalo de 6–8 semanas en regla universal para todo tumor cerebral. https://pmc.ncbi.nlm.nih.gov/articles/PMC10860967/
3. **CMSC Consensus Guidelines — Standardized MRI Protocol for Multiple Sclerosis.** El seguimiento por RM se basa en indicación clínica, evolución y decisiones de tratamiento; no es correcto imponer un intervalo fijo a todos los pacientes sin contexto. https://pmc.ncbi.nlm.nih.gov/articles/PMC8148806/
4. **ACR Appropriateness Criteria — Low Back Pain.** Distingue dolor lumbar sin señales de alarma de sospecha de cauda equina, para la cual la RM es apropiada y la radiografía no sustituye la evaluación urgente. https://acsearch.acr.org/docs/69483/narrative/
5. **EAU Guidelines on Prostate Cancer — Diagnostic Evaluation.** La decisión de biopsia tras RM depende de PI-RADS, densidad de PSA y riesgo clínico; permite omitir biopsia en escenarios de baja sospecha y exige individualización. https://uroweb.org/guidelines/prostate-cancer/chapter/diagnostic-evaluation
6. **AUA/ASTRO Guideline — Clinically Localized Prostate Cancer, Active Surveillance.** La RM complementa la estratificación, pero no sustituye la biopsia periódica ni convierte el intervalo de RM en una regla aislada. https://www.auajournals.org/doi/full/10.1097/JU.0000000000002758

**Límites:** la revisión no determina tratamientos ni calendarios clínicos. Se preservan comunicaciones urgentes ante hallazgos potencialmente críticos y recomendaciones diagnósticas cuando están justificadas; la decisión final corresponde al equipo responsable.

## Tanda 96 — límites anatómicos y hallazgos no demostrados en mastoides y TC

Se detectaron diez plantillas con afirmaciones normales precargadas o con técnicas que mezclaban procedimientos/territorios. Se reescribieron para que el informe se limite a estructuras incluidas y evaluables, y para evitar inferencias no justificadas por el protocolo.

### Plantillas actualizadas

- `2c6e5d2c-a0ed-45fe-99b7-fe5ae6a61ca9` — radiografía de mastoides: deja de afirmar neumatización normal, permeabilidad del conducto o integridad del tegmen/seno sigmoideo. Se explicita que la radiografía simple tiene limitaciones y que la TC temporal de alta resolución es la modalidad apropiada cuando la pregunta exige valorar erosión/colesteatoma/complicaciones.
- `d4ee5551-c158-4958-8cc6-725ecf0200ce` — mielo-TC: exige confirmar contraste intratecal y describir solo niveles opacificados; elimina alturas vertebrales y espacios discales normales por defecto.
- `d0ece97e-97e6-4cf3-955e-6a87189c67d8` — TC espectral de cráneo: diferencia adquisición basal real, mapas de yodo e imágenes virtuales; no precarga parénquima, surcos ni hueso normales.
- `619a4de5-eac0-4674-8049-41e6819f102a` — TC de cuello: organiza órganos, espacios, ganglios, colección y vasos por separado; permeabilidad vascular solo si la fase/contraste lo permite.
- `41744b66-d5f1-4152-a7b0-2b18bcdcf5a8` — TC de mediastino: clasifica por compartimentos y describe relación vascular/pleural; elimina la afirmación de mediastino sin masas/adenopatías.
- `404ba098-fbe4-4168-9ff7-f87e746b17d1` — TC de pelvis simple: elimina «sin hallazgos» automáticos en vejiga, próstata, útero, huesos y tejidos; explicita limitaciones sin contraste.
- `fa0975c1-e460-4e61-b8c1-f1ddf0c35cad` — TC ósea de base de cráneo/silla turca: limita la conclusión a anatomía ósea y evita diagnosticar microadenomas o aplicar Knosp desde TC.
- `67323a6b-6fc2-483b-8174-d6966cff554d` — TC de trauma torácico: no concluye taponamiento fisiológico, integridad diafragmática o ausencia de lesión vascular sin protocolo adecuado; separa lesiones pulmonares, pleurales, vasculares, cardíacas y óseas.
- `09ec57ae-3d1c-4035-b992-0630996ca8f1` — TC de baja dosis para tamizaje: se alinea con **ACR Lung-RADS v2026** (versión vigente al momento de revisión); elimina el umbral incorrecto de «nódulo mayor de 30 mm» y exige categoría/justificación y calidad evaluable.
- `8427e723-1925-4a85-aad6-5ed42a56ad34` — TC de tórax simple: diferencia protocolo convencional de HRCT y no infiere permeabilidad vascular ni función cardíaca.

### Fuentes externas cotejadas

1. **ACR Lung-RADS — Current Release v2026.** La página oficial identifica v2026 como la versión vigente y proporciona sus tablas y cambios; por eso la plantilla no conserva los umbrales de v2022 como si fueran actuales. https://www.acr.org/Clinical-Resources/Clinical-Tools-and-Reference/Reporting-and-Data-Systems/Lung-RADS
2. **ACR–ASNR–SPR Practice Parameter for CT of the Extracranial Head and Neck (2026 revision).** Describe la adquisición de huesos temporales, cobertura mastoidea, reconstrucciones axiales/coronales/oblicuas y algoritmo óseo fino; apoya la advertencia sobre las limitaciones de radiografía simple. https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=169
3. **ACR Appropriateness Criteria — Neck Mass/Adenopathy.** Sustenta el uso de TC con contraste para masas cervicales no pulsátiles y la importancia del contraste para detectar abscesos, necrosis ganglionar y extensión a espacios profundos. https://acsearch.acr.org/docs/69504/Narrative/
4. **ACR Appropriateness Criteria — Major Blunt Trauma (Update 2025).** En trauma torácico mayor, TC con contraste es más sensible para lesión vascular que TC sin contraste; la evaluación de lesión cardíaca requiere integrar ECG, biomarcadores y pruebas específicas, no declarar taponamiento funcional por TC. https://www.jacr.org/article/S1546-1440%2826%2900057-8/pdf
5. **ACR Appropriateness Criteria — Blunt Chest Trauma, Suspected Cardiac Injury.** Apoya la selección de TC con contraste/CTA y ecocardiografía según sospecha; la TC no sustituye evaluación fisiológica de taponamiento. https://acsearch.acr.org/docs/3082590/Narrative/

### Pruebas añadidas

Se protegen los diez UUID contra afirmaciones normales precargadas y se verifica el alcance de mielo-TC, TC espectral, cuello, mediastino, pelvis, silla turca, trauma torácico, tamizaje Lung-RADS y TC simple.

**Límites:** Lung-RADS v2026 debe implementarse con la tabla oficial vigente, no con umbrales copiados de versiones anteriores. La plantilla solicita categoría y justificación; no sustituye el juicio clínico ni la elegibilidad del programa de cribado.

## Tanda 97 — límites de fase en TC y conclusión ganglionar en RM prostática

La pasada posterior a Tanda 96 identificó tres afirmaciones residuales que podían exceder la técnica adquirida:

- `10e7264a-c7b5-4995-8e98-a5a655ad8dd5` — TC de columna degenerativa: se elimina la afirmación automática «partes blandas sin masas» y se limita su valoración a lo incluido en el campo.
- `a80b9f54-8323-4010-a535-6babea61cd23` — TC de cráneo simple y con contraste: se aclara que una adquisición convencional pre/postcontraste no equivale a angio-TC ni venografía-TC. No se puede concluir permeabilidad arterial ni ausencia de trombosis de senos durales sin fase, cobertura y protocolo vascular/venográfico dedicados.
- `c98e4348-63e0-4360-b932-505b838aa283` — RM multiparamétrica de próstata: la conclusión ganglionar pasa a ser condicional, por estación y eje corto, y permite «no evaluable» cuando la cobertura/calidad no lo permite; se elimina «sin adenopatías sospechosas» como frase automática.

### Fuentes y fundamento

1. **ACR–ASNR–SPR Practice Parameter for CT of the Extracranial Head and Neck (2026).** Define protocolos de adquisición y cobertura específicos; un estudio convencional de cráneo no debe rotularse como angiografía o venografía si no se adquirió el protocolo correspondiente. https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=169
2. **EAU Guidelines on Prostate Cancer — Diagnostic Evaluation.** La RM prostática y PI-RADS requieren integración con PSA/densidad, tacto rectal y riesgo clínico; la biopsia/seguimiento no se determina por una frase aislada del informe. https://uroweb.org/guidelines/prostate-cancer/chapter/diagnostic-evaluation
3. **ACR Appropriateness Criteria — Low Back Pain.** El estudio de columna debe limitar sus conclusiones al campo y modalidad adquiridos; ante preguntas de tejidos blandos/neural, la elección de RM depende de indicación y signos de alarma. https://acsearch.acr.org/docs/69483/narrative/

Se añade una prueba que protege los tres UUID contra estas extrapolaciones.



## Tanda 98 — separación de TC maxilofacial y TC de órbitas

La revisión de identidad del procedimiento detectó que dos plantillas CT mezclaban campos anatómicos y preguntas clínicas que deben seleccionarse de forma independiente: una para trauma óseo y otra para infección/masa. Se separaron los protocolos de macizo facial y órbitas tanto en adquisición sin contraste para trauma como en adquisición contrastada para infección/inflamación o masa.

### Plantillas resultantes

- `39006ba9-430a-4231-bf07-73255a8b3ab9` — TC maxilofacial sin contraste: trauma/fractura; cobertura facial, huesos nasales, maxilares, cigomas y mandíbula, con órbitas descritas solo si están incluidas.
- `f1a0c003-0001-4000-8000-000000000003` — TC de órbitas sin contraste: trauma orbitario/cuerpo extraño; campo orbitario dedicado y evaluación de paredes, globo, músculos, grasa, hematoma y cuerpos extraños radiopacos.
- `a9c3708f-bcdd-4b9a-84c5-f097fdfd87e1` — TC maxilofacial con contraste: infección, colección o masa facial/dental; no se usa como protocolo inicial de trauma óseo.
- `f1a0c003-0001-4000-8000-000000000004` — TC de órbitas con contraste: celulitis, absceso, inflamación o masa orbitaria; extensión extracampo requiere protocolo maxilofacial específico.

### Fuentes externas cotejadas

1. **ACR Appropriateness Criteria — Imaging of Facial Trauma Following Primary Survey.** Recomienda TC maxilofacial sin contraste para lesiones faciales sospechadas y delimita el campo según región y mecanismo. https://acsearch.acr.org/docs/3179912/Narrative/
2. **ACR Appropriateness Criteria — Vision Loss (New 2025).** Para trauma orbitario, distingue TC de órbitas sin contraste y TC maxilofacial sin contraste según sospecha de lesión limitada a órbita o lesiones faciales adicionales. Para infección/inflamación, respalda TC de órbitas con contraste o TC maxilofacial con contraste según la extensión probable; son alternativas cuyo campo debe cubrir el proceso. https://acsearch.acr.org/docs/3196640/Narrative/
3. **ACR Appropriateness Criteria — Orbits, Vision and Visual Loss.** La TC orbitaria con contraste es apropiada ante sospecha de celulitis orbitaria; la TC maxilofacial contrastada se elige cuando el foco o la extensión pueden superar el campo orbitario. https://acsearch.acr.org/docs/69486/Narrative/

### Pruebas añadidas

Se protege la separación de los cuatro protocolos, el uso de contraste según indicación, la delimitación del campo y la ausencia de contenido precargado como hallazgo normal.

**Límites:** las fuentes ACR orientan la selección del protocolo por escenario clínico; no constituyen una indicación automática para todos los pacientes. La plantilla debe describir solo lo adquirido y evaluable.


## Tanda 99 — separación anatómica de TC de extremidades por trauma

Se retira de uso activo la plantilla paraguas «TAC de Extremidad / Articulación por Trauma», porque una plantilla única para cualquier articulación mezclaba anatomías, patrones de fractura y descriptores de articulación distintos. Se conserva el UUID histórico inactivo y se crean ocho protocolos de TC sin contraste, cada uno limitado a una región anatómica.

### Plantillas nuevas

- `f1a0c003-0001-4000-8000-000000000005` — TC de hombro: húmero proximal, glenoides y escápula; no pretende caracterizar manguito o labrum.
- `f1a0c003-0001-4000-8000-000000000006` — TC de codo: húmero distal, cabeza radial, coronoides y olécranon.
- `f1a0c003-0001-4000-8000-000000000007` — TC de muñeca: radio/ulna distales, carpo, alineación y superficie articular.
- `f1a0c003-0001-4000-8000-000000000008` — TC de mano: metacarpianos, falanges y articulaciones digitales.
- `f1a0c003-0001-4000-8000-000000000009` — TC de cadera: fémur proximal y acetábulo; no equivale a TC de pelvis completa.
- `f1a0c003-0001-4000-8000-000000000010` — TC de rodilla: meseta tibial, cóndilos, rótula y articulación.
- `f1a0c003-0001-4000-8000-000000000011` — TC de tobillo: mortaja, maléolos, plafond y astrágalo.
- `f1a0c003-0001-4000-8000-000000000012` — TC de pie: mediopié, articulación de Lisfranc, retropié y antepié.

Las plantillas aclaran que la TC no es el estudio inicial universal del trauma: las radiografías y los criterios clínicos suelen ser el primer paso. Se limita la TC sin contraste a caracterización ósea/fracturas ocultas seleccionadas; RM/US conservan su papel cuando la pregunta es médula ósea, tendones, ligamentos o meniscos.

### Fuentes externas cotejadas

1. **ACR Appropriateness Criteria — Acute Shoulder Pain.** Radiografía inicial; CT sin contraste para caracterización de fractura proximal humeral/escapular o fractura oculta seleccionada. https://acsearch.acr.org/docs/69433/Narrative/
2. **ACR Appropriateness Criteria — Acute Elbow and Forearm Pain (New 2024).** CT sin contraste puede ser apropiada tras radiografías normales o indeterminadas cuando persiste sospecha de fractura; RM/US se priorizan para tendones/ligamentos. https://acsearch.acr.org/docs/3195154/Narrative/
3. **ACR Appropriateness Criteria — Acute Hand and Wrist Trauma.** Radiografías como imagen inicial; CT sin contraste para caracterización de fracturas carpianas/radio distal y extensión articular; no se recomienda contraste IV para trauma agudo. https://acsearch.acr.org/docs/69418/Narrative/
4. **ACR Appropriateness Criteria — Acute Hip Pain.** Radiografía inicial; CT sin contraste o RM pueden ser apropiadas ante sospecha de fractura con radiografías negativas/indeterminadas. https://acsearch.acr.org/docs/3082587/Narrative/
5. **ACR Appropriateness Criteria — Acute Trauma to the Knee.** Radiografía inicial según criterios; CT sin contraste puede caracterizar fractura de meseta tibial o fractura oculta seleccionada, mientras RM es superior para médula, meniscos y ligamentos. https://acsearch.acr.org/docs/69419/Narrative/
6. **ACR Appropriateness Criteria — Acute Trauma to the Ankle.** Radiografías según reglas de Ottawa; CT sin contraste se utiliza para fracturas complejas, osteocondrales o sospecha persistente tras radiografías. https://acsearch.acr.org/docs/69436/Narrative/
7. **ACR Appropriateness Criteria — Acute Trauma to the Foot.** CT sin contraste puede caracterizar fractura oculta, lesión ósea de Lisfranc o fracturas complejas; RM es preferible para lesión ligamentaria/médula en escenarios pertinentes. https://acsearch.acr.org/docs/70546/Narrative/

### Pruebas añadidas

Se protege el retiro del UUID paraguas, la presencia de los ocho protocolos anatómicos, el uso de contraste no rutinario y la separación de los contenidos por región. 


## Tanda 100 — separación de angio-TC aórtica nativa y vigilancia post-EVAR

La plantilla de aorta abdominal agrupaba enfermedad nativa (aneurisma/síndrome aórtico) con vigilancia de endoprótesis. Se separa el seguimiento post-EVAR porque su objetivo y adquisición pueden requerir fases sin contraste, arterial y tardía, y porque la lectura debe centrarse en dispositivo, saco y endofuga.

### Plantillas resultantes

- `dd8a2d08-82af-41cc-9a20-1613700bea82` — Angio-TC de aorta abdominal nativa: aneurisma, disección y planificación; no contiene evaluación sistemática post-EVAR.
- `f1a0c003-0001-4000-8000-000000000013` — Angio-TC post-EVAR: posición/sellado, componentes, permeabilidad de ramas y miembros, diámetro/volumen del saco, endofugas por fase y comparación temporal.

### Fuentes externas cotejadas

1. **ACR Appropriateness Criteria — Abdominal Aortic Aneurysm or Dissection: Interventional Planning and Follow-up (revised 2026).** Distingue vigilancia de aneurisma/dissección sin reparación de seguimiento tras EVAR/reparación abierta. La CTA abdomen-pelvis es apropiada tras EVAR; el protocolo puede ser contrastado o multipásico según escenario. https://acsearch.acr.org/docs/70548/narrative/
2. **ACR Appropriateness Criteria — Abdominal Aortic Aneurysm or Dissection: Interventional Planning and Follow-up, Update 2025 (JACR 2026).** Describe CTA multipásica en vigilancia post-EVAR, detección de endofugas, migración/kinking y evaluación del saco; los tiempos de vigilancia no deben convertirse en órdenes automáticas dentro del informe. https://www.jacr.org/article/S1546-1440%2826%2900077-3/pdf
3. **ACR Appropriateness Criteria — Suspected Acute Aortic Syndrome.** Respalda CTA de tórax o tórax-abdomen-pelvis según extensión clínica sospechada; no asumir que una CTA abdominal aislada excluye extensión torácica. https://acsearch.acr.org/docs/69402/narrative/

### Pruebas añadidas

Se verifica la separación de los UUID, la ausencia de lenguaje post-EVAR en la plantilla nativa, los campos de dispositivo/saco/endofuga en la plantilla nueva y la ausencia de intervalos de seguimiento automáticos.

**Límites:** las fases y la periodicidad se adaptan al protocolo vascular, hallazgos previos, función renal y contexto clínico. La plantilla no sustituye la decisión del equipo vascular ni establece por sí sola el calendario de seguimiento.


## Tanda 101 — separación de angio-TC aórtica nativa y lesión traumática

La plantilla torácica agrupaba aneurisma/síndrome aórtico espontáneo con lesión aórtica traumática. Se separa la sospecha de lesión aórtica cerrada por trauma de alta energía, cuyo objetivo es detectar lesión de pared, hematoma mediastínico, pseudoaneurisma o extravasación en fase arterial y documentar lesiones torácicas asociadas.

### Plantillas resultantes

- `98e0af4b-721c-4a43-8275-c1b054547599` — Angio-TC de aorta torácica nativa: aneurisma y síndrome aórtico agudo.
- `f1a0c003-0001-4000-8000-000000000014` — Angio-TC de aorta torácica en trauma: lesión aórtica cerrada y lesiones vasculares/torácicas asociadas según cobertura.

### Fuentes externas cotejadas

1. **ACR Appropriateness Criteria — Major Blunt Trauma: Update 2025.** En trauma torácico mayor estable con sospecha vascular, la CTA torácica en fase arterial es apropiada para evaluar lesión aórtica u otros grandes vasos; CT sin contraste tiene menor sensibilidad vascular. https://www.jacr.org/article/S1546-1440%2826%2900057-8/pdf
2. **ACR Appropriateness Criteria — Suspected Acute Aortic Syndrome.** La evaluación de síndrome aórtico agudo espontáneo usa CTA torácica y puede requerir extensión a abdomen/pelvis según sospecha; justifica mantener una plantilla nativa separada de trauma. https://acsearch.acr.org/docs/69402/narrative/

### Pruebas añadidas

Se protege la separación entre la plantilla de aorta nativa y la de trauma, y se verifican los descriptores de lesión intimal, istmo, pseudoaneurisma, extravasación y hematoma mediastínico.

**Límites:** la cobertura y la decisión entre CTA selectiva y CT de trauma corporal dependen de mecanismo, estabilidad y evaluación clínica. La plantilla no sustituye el protocolo de trauma ni clasifica lesiones si los hallazgos no permiten hacerlo.


## Tanda 102 — separación de cavernosometría y cavernosografía

La plantilla «Cavernosografía y/o Cavernosometría» agrupaba dos componentes que responden preguntas diferentes: cavernosometría mide la respuesta funcional mediante presión intracavernosa y flujo; cavernosografía documenta anatómicamente el drenaje venoso y posibles sitios de fuga. Se conservan tres opciones diferenciadas: cada procedimiento por separado y el DICC combinado cuando ambos se realizan en la misma sesión.

### Plantillas resultantes

- `de928483-be4b-4be0-a667-39589f5b3306` — DICC combinado: registra por separado parámetros funcionales y hallazgos anatómicos.
- `f1a0c005-0002-4000-8000-000000000001` — Cavernosometría dinámica: presión intracavernosa, flujo para inducir/mantener rigidez y decaimiento de presión; no presupone venografía.
- `f1a0c005-0002-4000-8000-000000000002` — Cavernosografía dinámica: opacificación y localización de drenaje/fuga; no presupone medición manométrica.

### Fuentes externas cotejadas

1. **American Urological Association — Erectile Dysfunction Guideline.** Describe cavernosometría como medición de presión intracavernosa y cavernosografía como administración de contraste radiopaco para localizar áreas de fuga; habitualmente se combinan, pero son componentes diferenciables. https://www.auanet.org/guidelines-and-quality/guidelines/erectile-dysfunction-(ed)-guideline
2. **European Association of Urology — Sexual and Reproductive Health, Management of Erectile Dysfunction.** Señala que la cavernosometría/cavernosografía dinámica son pruebas poco frecuentes y de uso selectivo; no deben proponerse como pruebas rutinarias ni convertir sus resultados en indicaciones terapéuticas automáticas. https://uroweb.org/guidelines/sexual-and-reproductive-health/chapter/management-of-erectile-dysfunction
3. **International Continence Society — DICC terminology (2022).** Define DICC como evaluación combinada de presión intracavernosa y evaluación radiológica del flujo sanguíneo peneano, reservada a escenarios selectos. https://ics.org/glossary/investigation/dynamicinfusioncavernosometryandcavernosographydicc
4. **Percutaneous Treatment of Venous Erectile Dysfunction (2021).** Describe el papel anatómico de la cavernosografía y el papel funcional de la cavernosometría, y la selección tras evaluación Doppler en casos considerados para tratamiento endovascular. https://pmc.ncbi.nlm.nih.gov/articles/PMC7884342/

### Pruebas añadidas

Se verifica que los dos procedimientos individuales no mezclen campos manométricos y venográficos, que exista una plantilla DICC combinada y que no se incluyan umbrales o tratamientos automáticos.

**Límites:** las pruebas son invasivas y de uso especializado; los parámetros dependen del protocolo validado local. La revisión no recomienda su uso rutinario ni determina elegibilidad para intervención.

**Matiz de vigencia clínica:** la guía EAU consultada califica cavernosometría/cavernosografía de infusión dinámica como pruebas infrecuentes y señala que el concepto de disfunción eréctil venogénica está cuestionado. La guía AUA de 2018 también las describe como raramente realizadas y establece que la cirugía venosa no está recomendada. Por tanto, las plantillas se mantienen para documentar procedimientos selectivos efectivamente realizados, no como sugerencia de solicitar la prueba ni como ruta estándar de diagnóstico/tratamiento.


## Tanda 103 — separación de linfangiografía transpedal e intranodal

La plantilla «Linfangiografía (Convencional / Intranodal según técnica)» mezclaba dos accesos invasivos distintos. Se retira como plantilla activa y se crean dos protocolos específicos: transpedal con disección/canulación de un vaso linfático del pie e intranodal mediante punción percutánea ecoguiada de ganglio.

### Plantillas resultantes

- `02b045b8-e65e-4b27-911d-e9a3d72727df` — UUID paraguas histórico conservado inactivo.
- `f1a0c005-0003-4000-8000-000000000001` — Linfangiografía transpedal convencional: acceso periférico, canulación del vaso linfático del pie y seguimiento del contraste oleoso.
- `f1a0c005-0003-4000-8000-000000000002` — Linfangiografía intranodal ecoguiada: punción de ganglio (habitualmente inguinal), inyección directa y seguimiento de vasos eferentes/linfáticos centrales.

### Fuentes externas cotejadas

1. **Lymphatic Imaging: Current Noninvasive and Invasive Techniques (2020).** Revisa linfangiografía pedal e intranodal como accesos invasivos diferenciados y sus aplicaciones en fugas/intervenciones linfáticas. https://pmc.ncbi.nlm.nih.gov/articles/PMC7394578/
2. **Lymphangiography to Treat Postoperative Lymphatic Leakage: A Technical Review (Korean Journal of Radiology).** Describe la disección y canulación pedal frente a la punción ecoguiada intranodal, con diferencias en invasividad, tiempo y territorio de evaluación. https://www.kjronline.org/DOIx.php?id=10.3348%2Fkjr.2014.15.6.724
3. **Lymphatic Intervention, the Frontline of Modern Lymphatic Medicine: Part I (2022).** Describe la evolución hacia el acceso intranodal ecoguiado y mantiene indicaciones específicas para la vía pedal, especialmente fugas infrainguinales. https://www.kjronline.org/DOIx.php?id=10.3348%2Fkjr.2022.0688
4. **Nodal Lymphangiography and Embolization for Postoperative Lymphatic Leakage (2025).** Revisa la técnica intranodal contemporánea y su papel en el mapeo/intervención de fugas linfáticas. https://www.jstage.jst.go.jp/article/interventionalradiology/10/0/10_2024-0012/_article

### Pruebas añadidas

Se protege el retiro de la plantilla paraguas, los accesos técnicos diferenciados y la prohibición de atribuir opacificación o normalidad a territorios no visualizados.

**Límites:** la selección del acceso depende de la localización de la fuga, anatomía, experiencia y objetivo intervencionista. La plantilla no indica automáticamente embolización ni sustituye la planificación del equipo de radiología intervencionista.


## Tanda 104 — separación de arteriografía aortoilíaca y runoff de miembro inferior

La plantilla «Angiografía Aorto-Ilio-Femoro-Poplítea (± Runoff Distal)» mezclaba la caracterización del inflow aortoilíaco con el estudio femoropoplíteo e infrapoplíteo. Se retira como plantilla activa y se mantiene una definición específica para cada territorio:

- `61e51638-b257-455e-8424-a521504e0296` — plantilla paraguas histórica conservada inactiva.
- `f1a0c005-0004-4000-8000-000000000001` — **Arteriografía Aortoilíaca Diagnóstica**: aorta distal, bifurcación e ilíacas; gradiente translesional solo si realmente medido; no presupone runoff.
- `d2b8c0d4-3f50-4b71-9c23-6d8e0f1a2b34` — **Angiografía Diagnóstica de Miembro Inferior (Runoff)**: inflow/outflow, femoropoplíteas, tibiales y vasos del pie según cobertura; no presupone evaluación bilateral.

### Fuentes externas cotejadas

1. **2024 ACC/AHA Guideline for the Management of Lower Extremity Peripheral Artery Disease.** La angiografía por catéter (junto con dúplex, CTA o MRA) es útil para definir anatomía y estrategia cuando se considera revascularización en claudicación limitante refractaria o isquemia crónica amenazante; no la propone como cribado universal. https://pmc.ncbi.nlm.nih.gov/articles/pmid/38743805/
2. **ACR Appropriateness Criteria — Management of Iliac Artery Occlusive Disease.** En claudicación estable inicial, la angiografía dirigida por catéter suele ser no apropiada como primera prueba; CTA/MRA/dúplex y manejo médico se consideran antes según escenario. https://acsearch.acr.org/docs/69341/Narrative
3. **ACR Appropriateness Criteria — Lower Extremity Arterial Claudication: Imaging Assessment for Revascularization.** La imagen anatómica se selecciona para planificar revascularización y debe cubrir el territorio relevante; la evaluación no invasiva puede preceder a la angiografía invasiva. https://acsearch.acr.org/list/TopicNarrativePdf?topicId=2

### Pruebas añadidas

Se protege la retirada de la plantilla combinada, la separación del territorio aortoilíaco frente al runoff distal, la medición condicional del gradiente y la prohibición de asumir evaluación distal o bilateral no adquirida.

**Límites:** la angiografía invasiva no es estudio inicial de rutina. El territorio y la necesidad de mediciones hemodinámicas dependen de la pregunta clínica, estudios previos y estrategia vascular.


## Tanda 105 — retiro de esplenoportografía diagnóstica histórica y separación del acceso transesplénico moderno

La plantilla activa «Esplenoportografía (± Prueba Hemodinámica)» mezclaba una técnica diagnóstica histórica de punción esplénica para opacificar el sistema portal con el acceso transesplénico percutáneo contemporáneo, utilizado de forma selectiva para portografía directa y procedimientos endovasculares. También dejaba abiertos accesos transhepático y otros sin distinguir sus riesgos ni el objetivo del procedimiento.

### Plantillas resultantes

- `59e12175-5ab3-4fcb-8150-d43a88c47eba` — Esplenoportografía percutánea histórica; se conserva inactiva para compatibilidad, sin ofrecerla para nuevos estudios.
- `f1a0c005-0005-4000-8000-000000000001` — **Portografía transesplénica percutánea**: acceso guiado por imagen, portografía directa, intervenciones portales cuando se realizan, mediciones de presión solo si se obtienen y documentación del cierre del trayecto esplénico.

### Fuentes externas cotejadas

1. **A Review of Transsplenic Access for Portal Vein Interventions (2022).** Revisa el acceso transesplénico moderno como vía para intervenciones del sistema portal, sus indicaciones y consideraciones técnicas/complicaciones. https://pmc.ncbi.nlm.nih.gov/articles/PMC9671679/
2. **The Role of Imaging in Portal Vein Thrombosis: From the Diagnosis to the Interventional Radiological Management (2022).** Distingue portografía directa transhepática y transesplénica y describe su papel en caracterización de trombosis, extensión y medición directa de presión cuando se realiza. https://pmc.ncbi.nlm.nih.gov/articles/PMC9689990/
3. **Radiological Diagnosis of Portal/Mesenteric Vein Occlusion (2015).** Describe la esplenoportografía directa clásica por punción del parénquima esplénico como técnica abandonada y diferencia los abordajes portográficos directos modernos. https://pmc.ncbi.nlm.nih.gov/articles/PMC4513838/

### Pruebas añadidas

Se protege la inactivación del procedimiento histórico, la identificación del acceso transesplénico guiado por ecografía, la documentación del cierre del trayecto y la separación entre presión portal directa y gradiente hepático venoso. La plantilla no presupone trombectomía, trombólisis, angioplastia, stent ni embolización si no se realizaron.

**Límites:** el acceso transesplénico es invasivo y se reserva a escenarios intervencionistas seleccionados. No equivale a un estudio de cribado ni establece por sí solo indicación de TIPS, anticoagulación o tratamiento de hipertensión portal.


## Tanda 106 — retiro de CT pélvica genérica para estadificación oncológica y delimitación de fase única

Se identificó una plantilla activa «TAC de Pelvis con Contraste (Oncológico / Ginecológico / Urológico)» que agrupaba preguntas clínicas diferentes y podía sugerir que una adquisición limitada a pelvis era suficiente para estadificación. Se conserva su UUID histórico, pero se inactiva. La plantilla de CT pélvica de fase única queda delimitada a una adquisición postcontraste seleccionada, sin opciones incompatibles de fase simple ni extrapolación al abdomen fuera de cobertura.

### Plantillas resultantes

- `1b7134cb-e4b6-4a2e-8a6d-52a27be5beb0` — CT pélvica «oncológica/ginecológica/urológica» histórica; inactiva para nuevos estudios.
- `2b51055a-5838-486c-9e23-359e9ae2beec` — **TC de pelvis con contraste IV (fase única)**: fase postcontraste seleccionada según la pregunta clínica, con cobertura declarada y sin asumir fases sin contraste, nefrográficas o excretoras.

### Fuentes externas cotejadas

1. **ACR Appropriateness Criteria — Acute Nonlocalized Abdominal Pain.** Describe que la TC habitual para dolor abdominal no localizado se realiza como TC de abdomen y pelvis con contraste IV en una fase postcontraste; las imágenes precontraste no son necesarias de rutina en ese escenario. https://acsearch.acr.org/list/TopicNarrativePdf?topicId=125
2. **ACR Appropriateness Criteria — Pretreatment Staging of Urothelial Cancer (revised 2024).** Para estadificación de cáncer vesical músculo-invasivo, CT abdomen-pelvis con contraste IV es apropiada; CT pelvis aislada con contraste no es equivalente ni debe sustituir la cobertura abdominopélvica. https://acsearch.acr.org/docs/69370/Narrative/
3. **ACR Appropriateness Criteria — Acute Pelvic Pain in the Reproductive Age Group.** En escenarios no ginecológicos seleccionados, CT abdomen-pelvis puede ser apropiada, mientras CT pelvis aislada no se considera equivalente; la selección depende de embarazo y sospecha clínica. https://acsearch.acr.org/docs/69503/Narrative/

### Pruebas añadidas

Se protege la inactivación de la plantilla paraguas, la coherencia entre nombre y fase postcontraste única, la ausencia de opciones de fase simple en esta plantilla y la prohibición de declarar normalidad abdominal fuera del campo.

**Límites:** esta plantilla no es protocolo universal de estadificación oncológica, uro-TC ni caracterización de masa anexial. La cobertura y fase dependen de la pregunta clínica y de los protocolos dedicados disponibles.


## Tanda 107 — Doppler transcraneal general y vigilancia de vasoespasmo en HSA aneurismática

Se identificaron dos plantillas activas que se solapaban: una genérica de Doppler transcraneal y otra «espectral» cuyo contenido también era genérico, aunque mencionaba vasoespasmo. Se mantiene el UUID de ambas, pero se delimita su indicación para evitar que la plantilla general mezcle cribado de anemia falciforme/shunt/otras evaluaciones con la vigilancia seriada de vasoespasmo tras HSA aneurismática.

### Plantillas resultantes

- `ec84a895-f0d1-4ceb-bb37-3718b4faa763` — Doppler transcraneal hemodinámico general, sin mezclar criterios específicos de vasoespasmo, shunt o drepanocitosis.
- `d890fa99-e3ab-431c-ae38-e4cd8566b349` — Doppler transcraneal dedicado a vigilancia de vasoespasmo en HSA aneurismática: día desde el sangrado, tendencias seriadas, velocidades por territorio, relación de Lindegaard, ventanas limitadas y correlación clínica. No se permite excluir isquemia cerebral tardía por un TCD normal.
- `d7e8f901-2345-4b67-8c90-e1f2a3b4c5d6` — Prueba de shunt derecha-izquierda con microburbujas por TCD; se mejora la documentación de inyección, reposo/Valsalva, calidad de maniobra y límites para localizar PFO.
- `f1a0c006-0001-4000-8000-000000000007` — Cribado de riesgo de ictus en drepanocitosis pediátrica, con ACI distal/ACM proximal y separación explícita de TAMMV (no imagen) y TAMX (imagen).

### Fuentes externas cotejadas

1. **AHA/ASA 2023 Guideline for the Management of Patients With Aneurysmal Subarachnoid Hemorrhage**, sección 8.2. Considera razonable el monitoreo con TCD para detectar vasoespasmo y predecir isquemia cerebral tardía (COR 2a, LOE B-NR); describe la dependencia del operador, ventanas acústicas y factores fisiológicos que afectan la medición. https://www.ahajournals.org/doi/pdf/10.1161/STR.0000000000000436
2. **ASH 2020 Guidelines for Sickle Cell Disease: Cerebrovascular Disease.** El cribado pediátrico requiere método y criterios específicos (TAMMV, técnica Doppler no imagen); no se deben transferir umbrales a TCD dúplex de imagen ni usar PSV como sustituto. https://pmc.ncbi.nlm.nih.gov/articles/PMC7189278/
3. **AHA/ASA 2024 Guideline for the Primary Prevention of Stroke**, sección de enfermedad falciforme. Reitera que los umbrales difieren entre Doppler dedicado y TCD de imagen y que debe documentarse la técnica utilizada. https://www.ahajournals.org/doi/pdf/10.1161/STR.0000000000000475
4. **Italian Society of Neurosonology and Cerebral Haemodynamics — Position Statement on Right-to-Left Shunt and TCD (2025).** Describe c-TCD con microburbujas, adquisición basal y con Valsalva, duración del registro y gradación del shunt; el TCD detecta el paso funcional pero no localiza anatómicamente PFO. https://www.frontiersin.org/journals/neurology/articles/10.3389/fneur.2025.1668891/full
5. **Transcranial Doppler With Microbubbles: Screening Test to Detect and Grade Right-to-Left Shunt After an Ischemic Stroke (Stroke, 2024).** Revisa protocolo cTCD y su uso como detección funcional de shunt derecha-izquierda. https://www.ahajournals.org/doi/10.1161/STROKEAHA.124.046907

### Pruebas añadidas

Se verifica la separación entre hemodinámica general, vasoespasmo post-HSA, shunt con microburbujas y cribado de drepanocitosis; se comprueba que TAMMV/TAMX no se intercambian y que el TCD de shunt no atribuye localización anatómica.

**Límites:** TCD es una prueba hemodinámica indirecta, dependiente de operador y ventanas. No sustituye el examen neurológico ni CTA/CTP/DSA cuando la sospecha clínica lo requiere. Los criterios y umbrales deben corresponder a la indicación, edad, equipo y método.


## Tanda 108 — Angio-TC de pelvis e ilíacas: alcance anatómico y terminología vascular

**Plantilla:** `2c4c884b-8d07-4f34-9935-7fa7b198eb9a` (permanece activa con nombre y contenido corregidos).

**Hallazgo de auditoría:** el título previo «TAC de Pelvis - Angio-TAC Ilíacas / Runoff» sugería que una adquisición cuyo rango descrito terminaba en muslos proximales equivalía a un runoff de miembros inferiores. Además, el texto contenía afirmaciones normales precargadas y permitía consignar Rutherford, que es una clasificación clínica y no debe asignarse por CTA aislada.

**Corrección:** se renombra como «Angio-TC de Pelvis e Ilíacas (Evaluación Vascular Dirigida)»; se delimita la cobertura realmente adquirida, se exige describir segmentos no incluidos y limitaciones, se eliminan normalidades no verificadas y se prohíbe asignar Rutherford por imagen. Se distingue explícitamente del protocolo aortoilíaco/femoropoplíteo y del CTA abdomen/pelvis con runoff completo.

**Fuentes externas contrastadas:**

1. **ACR Appropriateness Criteria — Lower Extremity Arterial Claudication-Imaging Assessment for Revascularization (2022 update).** Distingue CTA de abdomen/pelvis con runoff bilateral de CTA de extremidad inferior y describe la necesidad de cobertura anatómica apropiada para valorar el territorio arterial y planificar revascularización. https://acsearch.acr.org/docs/69411/Narrative/ ; https://acsearch.acr.org/list/TopicNarrativePdf?topicId=70
2. **2024 ACC/AHA Guideline for the Management of Lower Extremity Peripheral Artery Disease.** Recomienda imagen anatómica (dúplex, CTA, MRA o angiografía) cuando se planifica revascularización o cuando pruebas fisiológicas son inconcluyentes; no recomienda CTA/MRA/angiografía solo para cartografía anatómica si no se contempla revascularización. https://www.ahajournals.org/doi/full/10.1161/CIR.0000000000001251

**Prueba de no regresión:** comprueba nombre, alcance anatómico, ausencia de normalidad precargada y que el protocolo femoropoplíteo siga siendo independiente.

**Límite:** la indicación y cobertura final dependen de la pregunta clínica, la técnica y el protocolo institucional; la plantilla no prescribe adquisición universal ni tratamiento.


## Tanda 109 — Desagregación de vaciamiento gástrico sólido, líquido y dual

**Resultado:** se retira del selector activo la plantilla paraguas `e21a6a10-9c3d-4a5b-8f21-001000000001` y se crean tres plantillas específicas: comida sólida estandarizada en adultos (`f1a0c00a-0001-4000-8000-000000000001`), fase líquida (`f1a0c00a-0001-4000-8000-000000000002`) y estudio dual sólido-líquido (`f1a0c00a-0001-4000-8000-000000000003`). El UUID anterior se conserva inactivo para informes históricos.

**Justificación clínica:** la comida sólida estandarizada, la fase líquida y el estudio dual difieren en composición, fisiología medida, adquisición, trazadores y valores de referencia. La fase líquida puede ser complementaria o realizarse separadamente; el protocolo dual exige separar y cuantificar cada fase. No se deben aplicar valores de referencia de una fase a la otra.

**Fuentes externas contrastadas:**

1. **ACR–ACNM–SNMMI–SPR Practice Parameter for the Performance of Gastrointestinal Tract, Hepatic, and Splenic Scintigraphy.** Describe protocolos separados de fase sólida y líquida, referencias específicas de comida y el protocolo dual con trazadores diferenciados. https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=80&ReleaseId=2
2. **SNMMI Appropriate Use Criteria — Gastrointestinal Transit Scintigraphy.** Identifica la fase sólida como referencia estándar y explica el uso complementario/seleccionado de fase líquida. https://sites.snmmi.org/common/Uploaded%20files/Web/Clinical%20Practice/Appropriate%20Use%20Criteria/GI_Transit_Booklet.pdf
3. **Abell et al. Consensus Recommendations for Gastric Emptying Scintigraphy (ANMS/SNM, 2008).** Establece el método estandarizado de comida sólida baja en grasa con imágenes en 0, 1, 2 y 4 horas. https://pubmed.ncbi.nlm.nih.gov/18287197/

**Prueba de no regresión:** verifica que el paraguas quede inactivo, que las tres modalidades de adquisición se seleccionen por separado y que las referencias no se intercambien.

**Límites:** los valores de referencia dependen de comida, edad, trazador, vía y protocolo validado; no se fijan umbrales universales para estudios líquidos o pediátricos.


## Tanda 110 — RM cerebral general frente a RM dedicada de pares craneales/meninges

**Plantillas:** `8fa79cf2-1624-4aba-84e2-4bf3b6c28d95` (RM cerebral general) y `44c0ec85-c107-45bd-b0b4-030b11fee599` (RM dedicada de pares craneales/meninges); ambas permanecen activas con alcance diferenciado.

**Hallazgo:** ambas plantillas activas solapaban realce meníngeo, pares craneales, hipófisis y estructuras vasculares; la general también sugería perfusión/angio-RM opcionales y la dedicada fijaba dosis/velocidad/tiempos de contraste. Además, los campos heredados `defaults` contenían un menú genérico de diagnósticos, afirmaciones de normalidad y recomendaciones terapéuticas no coherentes con las secciones actuales.

**Corrección:** la RM general queda limitada a parénquima y caracterización convencional de lesión/infección/neoplasia, con secuencias avanzadas solo si se adquirieron mediante protocolo indicado. La RM dedicada exige documentar el nervio/segmento y cobertura anatómica, secuencias de alta resolución y evaluación meníngea cuando proceda; no presume angiografía/venografía ni normalidad de segmentos no cubiertos. Se vacían los campos heredados `defaults` en ambas para evitar contenido residual contradictorio.

**Fuentes externas contrastadas:**

1. **ACR–ASNR–SPR Practice Parameter for MRI of the Brain (revisión vigente).** Describe secuencias base, individualización por pregunta clínica, contraste cuando está indicado y valor potencial de FLAIR postcontraste para enfermedad meníngea. https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=67
2. **ACR Appropriateness Criteria — Cranial Neuropathy: 2022 Update.** Señala que la evaluación debe cubrir el trayecto completo del nervio y que MRI con/sin contraste suele ser la modalidad de elección. https://pubmed.ncbi.nlm.nih.gov/36436957/
3. **ACR MRI Exam-Specific Parameters: Head and Neck Module (revisado 2026).** Detalla secuencias de alta resolución y cobertura específica para IAC/pares VII-VIII, lo que respalda no sustituirlas por un protocolo cerebral rutinario. https://accreditationsupport.acr.org/support/solutions/articles/11000061019-mri-exam-specific-parameters-head-and-neck-module-revised-4-6-2026-

**Prueba de no regresión:** verifica la separación del alcance, cobertura específica de pares craneales, ausencia de afirmaciones vasculares no evaluadas y eliminación de campos heredados contradictorios.

**Límites:** la cobertura y secuencias dependen del nervio, segmento, indicación, equipo y protocolo local; no se fijan dosis ni tiempos universales de gadolinio.


## Tanda 111 — Tiroides, mapeo ganglionar cervical y elastografía

**Plantillas:** `5f0ff94a-dd84-45f9-b714-7ddd6343d569` (tiroides B-mode), `7c74dd64-cda8-4f3c-aac6-14fe6fc5f3ee` (mapeo ganglionar II-VI) y `9b54072b-0c93-41be-8a81-d78efa33a3b2` (tiroides con elastografía complementaria). Se mantienen activas, con alcance y títulos diferenciados.

**Hallazgo:** las tres plantillas mezclaban en títulos y/o secciones la evaluación del parénquima tiroideo, el mapeo ganglionar completo y la elastografía. La revisión cervical breve de una ecografía tiroidea no equivale a la estadificación ganglionar sistemática; la elastografía es una técnica complementaria y no debe mezclarse con el puntaje B-mode ACR TI-RADS.

**Corrección:** la plantilla tiroidea se limita a glándula/nódulos y revisión cervical breve; la de ganglios se limita al mapeo por niveles II-VI; la tercera se reserva para elastografía realmente adquirida, separando su resultado del ACR TI-RADS. Se eliminan los campos heredados `defaults` para estas definiciones y se mantienen secciones con placeholders sin hallazgos normales precargados.

**Fuentes externas contrastadas:**

1. **AIUM Practice Parameter for the Performance and Interpretation of Diagnostic Ultrasound of the Thyroid and Extracranial Head and Neck (2023).** Distingue evaluación tiroidea, evaluación ganglionar focal/completa según indicación y señala que el papel de elastografía no está definitivamente establecido. https://onlinelibrary.wiley.com/doi/10.1002/jum.16251
2. **ACR TI-RADS.** Define el léxico y los dominios B-mode utilizados para estratificar nódulos tiroideos; elastografía no forma parte de los dominios puntuables. https://www.acr.org/clinical-resources/clinical-tools-and-reference/reporting-and-data-systems/ti-rads
3. **AIUM–ACR–SPR–SRU Practice Parameter for Extracranial Head and Neck Ultrasound.** Describe el examen tiroideo y la necesidad de evaluación ganglionar comprehensiva en pacientes con cáncer tiroideo conocido/sospechado cuando se planifica cirugía. https://www.aium.org/docs/default-source/resources/guidelines/extracranial_head_neck.pdf

**Prueba de no regresión:** verifica que los tres alcances estén separados, que el mapeo ganglionar no se confunda con ecografía tiroidea y que la elastografía no altere el puntaje TI-RADS.

**Límites:** la extensión ganglionar depende de indicación; elastografía no debe presentarse como estándar universal ni como criterio diagnóstico independiente.


## Tanda 112 — Gammagrafía tiroidea: I-123 frente a 99mTc-pertecnetato

**Resultado:** se inactiva el paraguas `dade0760-afc5-47c8-a024-6c5c6f807e04` y se crean plantillas independientes para radioyodo I-123 (`f1a0c00a-0001-4000-8000-000000000004`) y 99mTc-pertecnetato (`f1a0c00a-0001-4000-8000-000000000005`).

**Justificación clínica:** ambos trazadores se acumulan mediante NIS, pero el I-123 se organifica y permite RAIU con mediciones temporales; el pertecnetato solo refleja atrapamiento, no organificación, y se adquiere precozmente tras administración IV. La mezcla podía inducir a informar organificación/RAIU con el trazador incorrecto.

**Fuentes externas contrastadas:**

1. **ACR–ACNM–SNMMI–SPR Practice Parameter for Scintigraphy and Uptake Measurements for Benign and Malignant Thyroid Disease.** Diferencia la vía oral y los tiempos de I-123 frente a la administración IV y adquisición precoz de pertecnetato; describe el uso de I-123 para RAIU y la limitación del pertecnetato para organificación. https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=60&ReleaseId=2
2. **EANM Practice Guideline/SNMMI Procedure Standard for RAIU and Thyroid Scintigraphy (2019).** Explica la fisiología distinta: I-123 se organifica, mientras que 99mTc-pertecnetato es atrapado pero no organificado; también diferencia ventanas de adquisición y medición. https://snmmi.org/common/Uploaded%20files/Web/Clinical%20Practice/Procedure%20Standards/2019/EANM%20SNMMI%20Radio%20Iodine%20Uptake%20%28RAIU%29%20and%20Scintigraphy.pdf

**Prueba de no regresión:** verifica la retirada del paraguas, la independencia de los dos trazadores y que el informe de pertecnetato no atribuya organificación ni RAIU de radioyodo.

**Límites:** actividades, tiempos y referencias dependen de edad, indicación, equipo y protocolo local; no se fijan valores universales.


## Tanda 157 — Segunda pasada semántica de tres protocolos gastrointestinales NM

**Alcance:** se revisan las cuatro secciones de Meckel, sangrado digestivo con eritrocitos autólogos y vaciamiento gástrico sólido adulto. Se mantienen como estudios independientes.

| UUID | Plantilla | Resultado |
|---|---|---|
| `e21a6a10-9c3d-4a5b-8f21-001000000002` | Gammagrafía para divertículo de Meckel | Se especifica la secuencia dinámica (flujo si se realiza y adquisición abdominal de al menos 30 min, con extensión según sospecha), preparación/pretratamiento individualizados, actividad fisiológica tardía y falsos positivos urinarios/inflamatorios/vasculares. Detecta mucosa gástrica ectópica funcionante, no todo divertículo; un resultado negativo no excluye divertículo sin mucosa funcionante. |
| `e21a6a10-9c3d-4a5b-8f21-001000000003` | Sangrado digestivo con eritrocitos autólogos marcados | Se limita la indicación a sangrado manifiesto activo/recurrente y se desaconseja uso rutinario para sangrado oculto crónico. Se aclaran métodos de marcaje, adquisición dinámica continua inicial de al menos 60 min, cobertura completa y criterios diagnósticos simultáneos: actividad extravascular nueva, aumento de intensidad y movimiento intestinal. Se corrige el riesgo de localizar erróneamente el origen a partir de imágenes tardías tras intervalos sin adquisición. |
| `f1a0c00a-0001-4000-8000-000000000001` | Vaciamiento gástrico — comida sólida estandarizada adulto | Se refuerza protocolo de 4 h, medición directa a 4 h (no extrapolada), registro de comida/ingesta y referencias específicas, glucemia y confusores farmacológicos, incluidos agonistas GLP-1. Se evita indicar suspensión universal de medicamentos; si falta el punto de 4 h o la comida no es válida, se limita la conclusión. |

**Fuentes externas contrastadas:**
1. SNMMI/ACNM — *Procedure Standard/Practice Guideline for Gastrointestinal Bleeding Scintigraphy 3.0* (2025; DOI 10.2967/jnmt.124.269004): indicaciones, no ayuno, marcaje de eritrocitos, adquisición dinámica, criterios de actividad extravascular/aumento/movimiento y límites de imágenes tardías. https://snmmi.org/Web/Clinical-Practice/Procedure-Standards/Standards/Gastrointestinal%20Bleeding%20Scintigraphy%203_0
2. EANM — *TechGuide 2023*, capítulo 5: protocolos de adquisición de Meckel y gammagrafía gastrointestinal, fase de flujo, dinámica mínima de 30 min y extensión cuando la sospecha persiste. https://eanm.org/wp-content/uploads/2024/06/EANM_2023_TechGuide.pdf
3. SNMMI — *Meckel Diverticulum Scintigraphy 2.0* (actualización pendiente): fundamento del pertecnetato para detectar mucosa gástrica ectópica funcionante y límites de detección. https://snmmi.org/Web/Web/Clinical-Practice/Procedure-Standards/Standards/Meckel-Diverticulum-Scintigraphy-2.0.aspx
4. AGA — *Clinical Practice Guideline on Management of Gastroparesis* (octubre 2025): preferencia por prueba de vaciamiento de 4 h frente a 2 h o menos, medición directa a 4 h, comida con valores de referencia validados y control de confusores como hiperglucemia, opioides, agonistas GLP-1 y procinéticos. https://www.gastrojournal.org/article/S0016-5085(25)05857-3/fulltext
5. ACR–ACNM–SNMMI–SPR — *Practice Parameter for the Performance of Gastrointestinal Tract, Hepatic, and Splenic Scintigraphy*: preparación, glucemia y protocolo estandarizado de comida sólida. https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=80&ReleaseId=2

**Pruebas:** se añade `test_tanda_157_meckel_gi_bleeding_and_solid_gastric_emptying`. Las tres plantillas quedan `REVISADA_Y_CORREGIDA_T157`; siguen `PENDIENTE_VALIDACION_FINAL` y `NO_APROBADA_PARA_LIBERACION`. NM 12/37 con segunda pasada; total acumulado 20/425. Sin cambios de inventario.

## Tanda 156 — Segunda pasada semántica de gammagrafía pulmonar (NM, 3 plantillas)

**Alcance:** revisión de las cuatro secciones de V/Q planar/SPECT, V/Q SPECT/CT y perfusión-only urgente. Se mantienen separadas porque la presencia/ausencia de ventilación, la adquisición planar frente a tomográfica y los criterios de interpretación no son intercambiables.

| UUID | Plantilla | Resultado de la segunda pasada |
|---|---|---|
| `e5a34f2d-ff6b-441f-a165-5b4c4fef095c` | Gammagrafía pulmonar V/Q (planar y/o SPECT) | Se aclara preferencia por Technegas cuando está disponible, especialmente en EPOC; se incorporan documentación de embarazo/lactancia y estrategias de reducción de dosis. Se separan los criterios EANM tricotómicos para SPECT de los criterios probabilísticos PIOPED II/PISA-PED para planar. Un único mismatch subsegmentario se describe, pero no cumple por sí solo criterio diagnóstico EANM. |
| `a5fe6c5c-422e-4c69-a00d-bd5f7042fb3d` | Gammagrafía pulmonar V/Q SPECT/CT | Se mantiene separada de planar y de CTPA; se añade el límite explícito de un único defecto mismatch subsegmentario y las consideraciones de embarazo/lactancia/TC de baja dosis. |
| `276a9c64-f2cc-4843-b186-462a3dd806d4` | Perfusión pulmonar urgente (Q-only) | Se delimita como estrategia selectiva cuando se prioriza reducción de dosis (p. ej. embarazo/pediatría) o se omite ventilación por riesgo infeccioso. Se exige radiografía correlativa y criterio PISAPED/PIOPED II modificado validado; no se aplican criterios V/Q ni mismatch si no hay ventilación. |

**Fuentes externas contrastadas:**
1. SNMMI/EANM/ACNM/ANZSNM — *2026 Procedure Standard/Procedure Guideline for Ventilation–Perfusion Pulmonary Scintigraphy* (Roach et al.; DOI 10.2967/jnumed.126.273689): indicaciones V/Q, ventilación-only y perfusión-only; preferencia por V/Q combinado para TEP, Technegas, protocolos SPECT/SPECT-CT, criterios EANM, embarazo, lactancia y reducción de dosis. https://snmmi.org/Web/Clinical-Practice/Procedure-Standards/Standards/SNMMI%20EANM%20ACNM%20ANZSNM%20Guideline%20for%20Ventilation-Perfusion%20Pulmonary%20Scintigraphy y https://sites.snmmi.org/common/Uploaded%20files/Web/Clinical%20Practice/Procedure%20Standards/2026/Ventilation-Perfusion%20PS%20Summary-JNM%20Web%20Version.pdf
2. EANM — *Guideline for Ventilation/Perfusion SPECT for Diagnosis of Pulmonary Embolism and Beyond* (2019): mismatch de al menos un segmento o dos subsegmentos con distribución vascular; un único mismatch subsegmentario no cumple criterio diagnóstico; diferencias entre SPECT y planar. https://pmc.ncbi.nlm.nih.gov/articles/PMC6813289/
3. ACR–ACNM–SNMMI–SPR–STR — *Practice Parameter for the Performance of Pulmonary Scintigraphy*: radiografía reciente para correlación; criterios modificados PIOPED II para V/Q y PISA-PED para perfusión-only; clasificación tricotómica en V/Q SPECT. https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=20&ReleaseId=2

**Pruebas:** se añade `test_tanda_156_pulmonary_scintigraphy_respects_2026_vq_standards`. Las tres plantillas quedan `REVISADA_Y_CORREGIDA_T156`; siguen `PENDIENTE_VALIDACION_FINAL` y `NO_APROBADA_PARA_LIBERACION`. NM 9/37 con segunda pasada; total acumulado 17/425. Sin cambios de inventario.

## Tanda 155 — Segunda pasada semántica de cardiología nuclear (NM, 6 plantillas)

**Alcance:** se releen Técnica, Hallazgos, Impresión Diagnóstica y Recomendaciones de seis plantillas NM. Se mantienen separadas perfusión SPECT/CT de un día y dos días, ERNA/MUGA general, ERNA de seguimiento cardio-oncológico, gammagrafía ósea cardíaca para ATTR y viabilidad perfusión/FDG. No se agrupan procedimientos con objetivos o adquisiciones diferentes.

| UUID | Plantilla | Resultado de la segunda pasada |
|---|---|---|
| `5095d0fa-109b-4c5d-a8c9-0a20fc2fcf0f` | Perfusión miocárdica SPECT/CT (2 días) | Se amplía Técnica para documentar preparación según agente, cafeína/estimulantes, medicación, embarazo/lactancia y riesgos/contraindicaciones relevantes; Hallazgos registra cambio de agente/modalidad, terminación precoz y eventos adversos. La actividad y el protocolo siguen individualizados; no se fijan dosis universales. |
| `6faa8471-71a6-4a78-912c-ca2cb23c1fdc` | Perfusión miocárdica SPECT/CT (1 día) | Mismos guardarraíles de preparación y seguridad. Se conserva estrés-primero con reposo opcional solo cuando la revisión de imágenes y el contexto lo permiten; si solo se adquirió estrés, no se afirma comparación con reposo. |
| `b9d8ded0-c916-45ed-896c-7772a8bde803` | ERNA/MUGA general | Sin cambios: adquisición ECG-gateada, FEVI, reproducibilidad, límites de interpretación y separación explícita respecto a perfusión/isquemia están adecuadamente delimitados. |
| `96105748-052c-4a31-96a0-04267577b17a` | ERNA/MUGA cardio-oncológica | Sin cambios: permanece como modalidad de tercera línea cuando TTE no es diagnóstica y CMR no está disponible/está contraindicada; no se automatizan decisiones de suspensión o modificación de terapia oncológica. |
| `f1a0c009-0001-4000-8000-000000000001` | Gammagrafía cardíaca para ATTR | Se actualiza Recomendaciones según ASH 2026: cribado con sFLC e inmunofijación sérica/urinaria; no usar gammagrafía ósea para diagnosticar AL ni retrasar biopsia tisular ante discrasia monoclonal; documentar historia familiar y ofrecer asesoramiento/prueba genética TTR tras confirmar ATTR. SPECT confirma captación miocárdica y evita confundir pool sanguíneo. |
| `f1a0c009-0001-4000-8000-000000000002` | Viabilidad miocárdica perfusión/FDG | Sin cambios: perfusión de reposo y preparación metabólica son necesarias; match/mismatch no garantizan recuperación funcional ni beneficio de revascularización; la decisión sigue siendo clínica y multidisciplinaria. |

**Fuentes externas contrastadas:**
1. ASNC — *2026 Guideline for Stress Testing in SPECT and PET Myocardial Perfusion Imaging* (publicada el 8-sep-2026): preparación, cafeína, manejo de medicación, lactancia, condiciones de cautela/contraindicaciones, riesgo de convulsiones, terminación del estrés y documentación de capacidad funcional, síntomas, ECG, FC y TA. https://www.asnc.org/news/asnc-releases-new-guideline-for-stress-testing-in-spect-and-pet-myocardial-perfusion-imaging/ y https://www.journalofnuclearcardiology.org/article/S1071-3581%2826%2900351-X/fulltext
2. ASH — *2026 Guidelines on Diagnosis of Light Chain Amyloidosis*: no utilizar gammagrafía ósea PYP/DPD/HMDP para diagnosticar AL; en sospecha de ATTR sin discrasia plasmocitaria, usar gammagrafía con SPECT, no planar aislada; evaluar sFLC e inmunofijación sérica/urinaria y no retrasar biopsia cuando hay evidencia monoclonal. https://ashpublications.org/bloodadvances/article/10/14/5113/566264/American-Society-of-Hematology-2026-guidelines-on
3. ESC — *2022 Guidelines on Cardio-Oncology*: TTE como primera línea, CMR cuando TTE no es diagnóstica y MUGA solo como tercera línea si ambas no están disponibles/no son utilizables; evitar MUGA cuando sea posible por radiación y datos funcionales limitados. https://academic.oup.com/ehjcimaging/article/23/10/e333/6675075
4. ASNC — *Imaging Guidelines for SPECT Nuclear Cardiology Procedures*: secuencias de uno/dos días, selección de dosis según paciente/cámara/protocolo, adquisición gateada cuando factible y estrategia stress-first con revisión antes de administrar reposo. https://www.journalofnuclearcardiology.org/article/S1071-3581%2823%2906859-9/fulltext
5. ASNC/AHA/ASE/EANM/HFSA/ISA/SCMR/SNMMI — *Expert Consensus Recommendations for Multimodality Imaging in Cardiac Amyloidosis*: captación grado 2–3 solo permite diagnóstico no invasivo de ATTR con cribado monoclonal negativo; sFLC e inmunofijación sérica/urinaria son esenciales. https://www.journalofnuclearcardiology.org/article/S1071-3581%2823%2906390-0/fulltext
6. ASNC — *PET Assessment of Myocardial Viability*; y AHA/ACC 2023 Chronic Coronary Disease Guideline: interpretación de perfusión/FDG y evaluación de isquemia/riesgo; viabilidad no debe convertirse en recomendación automática de revascularización. https://www.asnc.org/wp-content/uploads/2024/05/Positron-Emission-Tomography-Assessment-of-Myocardial-ViabilityaE%E2%80%B9.pdf y https://www.jacc.org/guidelines/doi/10.1016/j.jacc.2023.04.003

**Pruebas:** se añade `test_tanda_155_nuclear_cardiology_uses_2026_stress_and_amyloidosis_safeguards`. El ledger registra tres plantillas `REVISADA_Y_CORREGIDA_T155` y tres `REVISADA_SIN_CAMBIOS_T155`. Las seis continúan `PENDIENTE_VALIDACION_FINAL` y `NO_APROBADA_PARA_LIBERACION`. NM 6/37 con segunda pasada; total acumulado 14/425. Sin cambios en el inventario de plantillas.

## Tanda 154 — Segunda pasada semántica de radiografía dental (DX, 5 plantillas)

**Alcance:** se revisaron las cuatro secciones de las cinco plantillas DX, sin agrupar procedimientos intraorales y panorámicos. La revisión se hizo contra recomendaciones ADA/AAOMR 2026 y recomendaciones pediátricas AAPD 2026.

| UUID | Plantilla | Resultado de la segunda pasada |
|---|---|---|
| `252520e0-810c-4b2e-913c-8b553252751b` | Ortopantomografía (Panorámica) | Se ajusta Recomendaciones: indicar tras historia médica/odontológica, examen clínico y revisión de imágenes previas; no usar como cribado rutinario ni repetir por calendario; aplicar ALARA/ALADA y no escalar a CBCT si la imagen 2D responde la pregunta. |
| `a318c600-0c80-422b-a85c-b1baee8ab841` | Radiografía Periapical Diagnóstica | Sin cambios: conserva técnica periapical dirigida, límites de inferencia pulpar/histológica y CBCT de campo pequeño solo si la evaluación 2D no resuelve una pregunta relevante. |
| `d99b501b-6241-453f-9736-bf059f314ede` | Radiografía Periapical de Control Endodóntico | Sin cambios: comparación longitudinal reproducible, no declarar curación clínica por imagen aislada, no imponer intervalos fijos y reservar CBCT para preguntas que puedan cambiar la conducta. |
| `5ddfaa18-bd4b-43c9-9f15-b9a73e43ffd9` | Ortopantomografía para Dentición Mixta / Erupción | Sin cambios: selección por desarrollo/indicación individual; no es cefalometría, no diagnostica maloclusión esquelética y no se recomienda repetición automática. |
| `9a5a150a-9df7-431f-aa7f-80d19dacefed` | Radiografía Interproximal (Bitewing) | Sin cambios: selección según superficies proximales, examen clínico y riesgo individual; no determina cavitación/actividad ni enfermedad periapical y no prescribe intervalos fijos. |

**Pruebas:** se añade `test_tanda_154_dental_radiography_selection_matches_2026_ada_aaomr_guidance`; se conserva la prueba de separación por modalidad y procedimiento de Tanda 114.

**Fuentes externas contrastadas:**
1. ADA/AAOMR — *Patient Selection for Dental Radiography and Cone-Beam Computed Tomography: Clinical Recommendations* (2026): evaluación clínica previa, revisión de antecedentes e imágenes, selección 2D/3D por escenario; radiografía intraoral como herramienta diagnóstica estándar y CBCT solo cuando la información adicional sea necesaria. https://www.ada.org/resources/ada-library/oral-health-topics/x-rays-radiographs/
2. ADA — comunicado de publicación de recomendaciones clínicas de selección 2D/3D (5 enero 2026), desarrollado por panel experto y respaldado por AAOMR. https://www.ada.org/about/press-releases/new-recommendations-confirm-dental-x-rays-most-effectively-used-in-moderation
3. AAPD — *Prescribing Dental Radiographs for Infants, Children, Adolescents, and Individuals with Special Health Care Needs* (revisión 2026): selección según encuentro clínico, edad y etapa de dentición, antecedentes, hallazgos y riesgo. https://www.aapd.org/research/oral-health-policies--recommendations/prescribing-dental-radiographs-for-infants-children-adolescents-and-individuals-with-special-health-care-needs/
4. FDA — *The Selection of Patients for Dental Radiographic Examinations*: historia, examen y criterio individual antes de prescribir; ALARA. https://www.fda.gov/radiation-emitting-products/medical-x-ray-imaging/selection-patients-dental-radiographic-examinations

**Estado del ledger:** una plantilla `REVISADA_Y_CORREGIDA_T154`; cuatro `REVISADA_SIN_CAMBIOS_T154`; las cinco siguen `PENDIENTE_VALIDACION_FINAL` y `NO_APROBADA_PARA_LIBERACION`. DX 5/5 con segunda pasada; total acumulado 8/425. Sin cambios de inventario.

## Tanda 153 — Segunda pasada semántica de PET/CT (PT, 3 plantillas)

**Alcance real:** revisión de la definición completa y de sus cuatro secciones en las tres plantillas PT. Esta tanda no añade plantillas y no declara validación final ni aprobación clínica.

### 1. PET/CT con 18F-FDG para Oncología
UUID: `1550dbac-e2ce-4851-9f5b-56ad66e03c7f`

**Cambios realizados:**
- Se exige documentar actividad administrada y residual para calcular actividad neta, vía/sitio de inyección y posible extravasación.
- Se explicita la normalización SUVbw/SUL, la reconstrucción cuantitativa armonizada y la comparabilidad técnica para estudios seriados.
- Se limita Deauville-Lugano a linfoma y PERCIST 1.0 a tumores/escenarios en los que se cumplan sus requisitos. Se especifican SULpeak y referencias hepática/mediastínica cuando se aplica PERCIST.
- Se prohíbe inferir respuesta cuantitativa comparando SUV/SUL cuando hayan cambiado de forma invalidante el trazador, intervalo de captación, preparación, calibración o reconstrucción.

### 2. PET/CT con 18F-FDG para Infección e Inflamación
UUID: `2993652e-77c9-46cf-8a94-76dc3ded711c`

**Cambios realizados:**
- Para sospecha de infección de injerto/endoprótesis vascular, se aclara que CTA es la evaluación anatómica inicial y que la imagen nuclear complementa CTA negativa/equívoca con sospecha persistente.
- En los primeros cuatro meses tras cirugía vascular, se prioriza leucocitos autólogos marcados con SPECT/CT cuando estén disponibles; FDG-PET/CT no queda prohibida, pero una captación positiva exige cautela por inflamación estéril.
- Después de cuatro meses FDG-PET/CT puede ser útil, sin tratar la captación periprotésica como sinónimo automático de infección.

### 3. PET/TC de Receptores de Somatostatina (68Ga / 64Cu-DOTATATE)
UUID: `f1a0c007-0001-4000-8000-000000000001`

**Cambios realizados:**
- Se incorporan ventanas de captación para objetivo de 60 min: 55–75 min para 68Ga-DOTATATE y 45–90 min para 64Cu-DOTATATE; se señala que 64Cu puede requerir más tiempo por posición y ajustes específicos de adquisición/reconstrucción.
- Se añaden trampas de interpretación: captación fisiológica en proceso uncinado pancreático y falsos positivos en tejidos no tumorales SSTR-positivos (inflamación, fractura/cicatrización, meningioma, bazo accesorio, entre otros).
- Se matiza Krenning: puede describirse un score adaptado a PET si se declara método y referencia; no debe equipararse sin explicación a la puntuación histórica de gammagrafía SPECT.
- Se explicita que SUV de 68Ga-DOTATATE y 64Cu-DOTATATE no son directamente intercambiables y que la comparación seriada requiere mismo trazador, configuración, reconstrucción, intervalo y método de VOI cuando sea posible.

**Pruebas:** se añade `test_tanda_153_pet_templates_enforce_quantitative_and_tracer_specific_limits` para proteger estos guardarraíles.

**Fuentes externas contrastadas:**
1. ACR–ACNM–SNMMI — *Practice Parameter for the Performance of Gallium-68 and Copper-64 Dotatate PET/CT Imaging for Neuroendocrine Tumors* (revisión vigente consultada): ventanas de captación específicas, limitaciones de SUV entre trazadores, proceso uncinado pancreático, falsos positivos y puntuación Krenning adaptada. https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=18
2. EANM/SNMMI — *FDG PET/CT: Guidelines for Tumour Imaging, version 2.0*: control de calidad, armonización SUV, SUL, revisión de PET corregido/no corregido y requisitos de comparabilidad. https://pmc.ncbi.nlm.nih.gov/articles/PMC4315529/
3. Wahl et al. — *From RECIST to PERCIST: Evolving Considerations for PET Response Criteria in Solid Tumors*: SULpeak, referencias y requisitos de PERCIST 1.0. https://pmc.ncbi.nlm.nih.gov/articles/PMC4976461/
4. EANM — *Evidence-based guideline on imaging infection in vascular grafts*: CTA como primera línea, cautela FDG en fase posquirúrgica temprana y utilidad de leucocitos marcados. https://pmc.ncbi.nlm.nih.gov/articles/PMC9308572/
5. ESVS — *2026 Clinical Practice Guidelines on the Management of Vascular Graft and Endograft Infections*: WBC SPECT/CT puede preferirse durante los primeros cuatro meses tras cirugía. https://www.sciencedirect.com/science/article/pii/S1078588426005149

**Estado del ledger:** las tres plantillas pasan a `REVISADA_Y_CORREGIDA_T153`; validación final independiente pendiente. Sin cambios de inventario (PT 3; total 425).

## Tanda 152 — Reconciliación y auditoría de ocho UUID sin cobertura documental (MR/NM)

**Motivo de la tanda:** la reconciliación automática entre los ocho JSON activos y los UUID citados en esta auditoría encontró ocho plantillas sin entrada individual: siete plantillas de RM cardíaca añadidas en las Tandas 148–151 y una gammagrafía NM de leucocitos autólogos marcados. No se asumió que la inclusión en el inventario equivaliera a revisión clínica. Se revisaron los cuatro apartados de cada una y se aplicaron correcciones donde las fuentes mostraron matices que faltaban.

### RM cardíaca

1. **MCH** (`f1a0c002-0004-4000-8000-000000000001`). Se cotejó con ESC 2023 y SCMR 2022: espesor telediastólico en todos los segmentos y niveles, incluyendo región apical/anterolateral; aparato mitral/papilares, SAM/LVOT, aneurisma apical y trombo; LGE y función. Se conserva que la ausencia de LGE no excluye MCH y que gradiente/obstrucción deben correlacionarse con Doppler y provocación cuando corresponda. No inferir etiología genética ni riesgo arrítmico por RM aislada.

2. **Miocardiopatía arritmogénica** (`f1a0c002-0004-4000-8000-000000000002`). Se reforzó la aplicación multiparamétrica de criterios Padua: volúmenes/FE con nomogramas por edad, sexo y superficie corporal; para criterio morfofuncional mayor del VD, alteración regional acompañada de dilatación o disfunción global; LGE del VI con patrón en estría y exclusión del realce de unión septal aislado. La grasa no es criterio aislado. No emitir diagnóstico ni estratificación arrítmica solo por CMR.

3. **Circulación Fontan** (`f1a0c002-0004-4000-8000-000000000003`). Se cotejó con SCMR 2024 de cardiopatía congénita: etapa/tipo de conexión, fenestración, conducto/Glenn, ramas pulmonares, colaterales y retorno venoso; función/volúmenes del ventrículo dominante y flujos de contraste de fase con VENC y correcciones documentadas. Qp/Qs solo si el balance de flujo es técnicamente interpretable; fenestración y colaterales pueden invalidar una lectura simple. CMR no mide directamente presión Fontan ni sustituye cateterismo.

4. **Tetralogía de Fallot reparada** (`f1a0c002-0004-4000-8000-000000000004`). Se cotejó con SCMR 2024: volúmenes indexados y FE de ambos ventrículos, masa, volumen/fracción regurgitante pulmonar, tracto de salida/parche, ramas pulmonares y distribución de flujo, VSD residual, aorta y lesiones asociadas. La decisión de intervención valvular no debe basarse en un parámetro aislado, sino en tendencias, función, síntomas y evaluación congénita.

5. **Sobrecarga férrica T2*** (`f1a0c002-0004-4000-8000-000000000005`). Se cotejó con SCMR 2022, consenso SCMR/EACVI y actualización de valores SCMR 2025. Se reforzó ROI septal en eje corto medio, multi-eco GRE, documentación de campo/secuencia/TE/ajuste, T2* y R2* si calculado, volúmenes/FE y calidad. La actualización 2025 presenta valores y umbrales diferenciados para 1,5 T y 3 T; no se deben transferir directamente entre campos ni aplicar conversiones sin validar método y secuencia. Se corrigió la redacción para permitir 3 T con protocolo validado, sin imponer 1,5 T como única opción.

6. **Amiloidosis cardíaca** (`f1a0c002-0004-4000-8000-000000000006`). Se cotejó con SCMR 2022 y consenso ACC 2023: morfología biventricular/auricular, LGE difuso y dificultad de nulling, T1 nativo/ECV si adquiridos con hematocrito y datos técnicos. CMR puede apoyar infiltración, pero no es suficiente por sí sola para diagnosticar ni distinguir AL de ATTR. Se mantiene correlación con cadenas ligeras libres e inmunofijación sérica/urinaria y algoritmo de gammagrafía ósea; la presencia de proteína monoclonal impide concluir ATTR solo por captación.

7. **Sarcoidosis cardíaca** (`f1a0c002-0004-4000-8000-000000000007`). Se cotejó con AHA 2024, SCMR 2022 y ACC 2024: LGE no isquémico con distribución típica posible, pero inespecífica; CMR y FDG-PET son complementarias. Si la probabilidad pretest es alta, FDG-PET se considera aunque CMR sea normal, negativa o equívoca. LGE no establece por sí solo actividad inflamatoria, histología ni riesgo arrítmico.

### Medicina nuclear

8. **Gammagrafía con leucocitos autólogos marcados** (`f1a0c005-0001-4000-8000-000000000001`). Se cotejó con la guía procedimental EANM. Se corrigieron ventanas de adquisición de 99mTc-HMPAO para evitar adquisición abdominal tardía rutinaria por elución y excreción intestinal del trazador: para infección abdominal/IBD, habitualmente 30 min y 2–3 h; 4–6 h se reserva a sospecha de fístula/absceso según protocolo. Se mantiene 111In como alternativa útil en infección abdominal/low-grade, con imágenes tardías; se documentan trazador, tiempos, corrección por decaimiento, control de calidad, identidad autóloga y limitaciones por leucopenia/marcaje deficiente.

**Fuentes externas contrastadas:**
1. ESC — *2023 Guidelines for the management of cardiomyopathies*: evaluación segmentaria de espesor, hipertrofia apical/anterolateral, aneurismas, trombos y marcadores sutiles de MCH. https://academic.oup.com/eurheartj/article/44/37/3503/7246608
2. Corrado et al. — *The 2020 Padua Criteria for Diagnosis and Phenotype Characterization of Arrhythmogenic Cardiomyopathy*: criterios morfofuncionales y estructurales VD/VI, nomogramas y exclusión de LGE de unión septal. https://pmc.ncbi.nlm.nih.gov/articles/PMC8746198/
3. SCMR — *Guidelines for reporting CMR examinations in patients with congenital heart disease* (2024): evaluación de Fontan, tracto de salida VD, ramas pulmonares y tetralogía de Fallot reparada. https://www.journalofcmr.com/article/S1097-6647%2824%2901089-5/fulltext
4. SCMR — *Reference values in cardiovascular magnetic resonance: 2025 update*: ROI septal, R2*=1000/T2* y valores/umbrales de T2* diferenciados por campo 1,5 T y 3 T. https://www.journalofcmr.com/article/S1097-6647%2825%2900015-8/fulltext
5. ACC — *2023 Expert Consensus Decision Pathway on Comprehensive Multidisciplinary Care for the Patient With Cardiac Amyloidosis*: CMR no tipifica AL/ATTR; cribado monoclonal como primer paso y limitaciones de gammagrafía en presencia de proteína monoclonal. https://www.jacc.org/doi/10.1016/j.jacc.2022.11.022
6. AHA — *Diagnosis and Management of Cardiac Sarcoidosis: A Scientific Statement* (2024): CMR y FDG-PET como modalidades fundamentales/complementarias; FDG-PET si persiste alta probabilidad con CMR negativa/equívoca. https://www.ahajournals.org/doi/full/10.1161/CIR.0000000000001240
7. EANM — *Clinical indications, image acquisition and data interpretation for white blood cells and anti-granulocyte monoclonal antibody scintigraphy* (2018): ventanas de 99mTc-HMPAO, elución/excreción intestinal y preferencia de 111In en infección abdominal. https://pmc.ncbi.nlm.nih.gov/articles/PMC6097781/
8. SCMR — *Guidelines for Reporting Cardiovascular Magnetic Resonance Examinations* (2022): elementos estructurales, funcionales y tisulares para hierro y amiloidosis. https://pmc.ncbi.nlm.nih.gov/articles/PMC9052489/

**Resultado:** ocho de ocho UUID antes sin cobertura quedan ahora auditados individualmente y vinculados a fuentes. Se actualizaron las plantillas de miocardiopatía arritmogénica y T2* cardíaco y se corrigió la adquisición de leucocitos HMPAO. No se añadieron ni retiraron plantillas en esta tanda.

## Tanda 151 — RM cardíaca para sospecha de sarcoidosis cardíaca (MR)

**Resultado:** se añade una plantilla dedicada para sarcoidosis cardíaca, separada de miocarditis, miocardiopatía genérica y amiloidosis.

**Elementos de reporte:** contexto clínico y extracardíaco, bloqueo AV/arritmias/síncope, ECG/Holter/eco, dispositivos implantables, función y volúmenes VI/VD, alteraciones regionales, adelgazamiento septal basal/aneurismas, patrón y distribución de LGE (midwall/subepicárdico, septo basal/RV insertion, VD, multifocal) y secuencias de edema/mapping cuando adquiridas.

**Guardarraíles clínicos:** el patrón de LGE no es patognomónico y no confirma sarcoidosis por sí solo; no se impone un umbral universal de carga de LGE. Una CMR normal no excluye sarcoidosis cuando la probabilidad clínica es moderada/alta, especialmente enfermedad temprana. CMR caracteriza principalmente fibrosis/estructura; FDG-PET es complementaria para actividad inflamatoria y seguimiento según indicación. No se infiere diagnóstico histológico ni riesgo arrítmico solo por RM.

**Fuentes externas contrastadas:**
1. AHA, *Diagnosis and Management of Cardiac Sarcoidosis: A Scientific Statement* (2024): CMR y FDG-PET como modalidades fundamentales y complementarias; LGE aporta información diagnóstica/prognóstica, pero ningún patrón aislado es suficiente y ausencia de LGE no excluye enfermedad temprana. https://www.ahajournals.org/doi/full/10.1161/CIR.0000000000001240
2. SCMR, *Guidelines for Reporting Cardiovascular Magnetic Resonance Examinations* (2022): elementos recomendados para sarcoidosis cardíaca, función/volúmenes, adelgazamiento/aneurismas, LGE, mapping y función auricular. https://pmc.ncbi.nlm.nih.gov/articles/PMC9052489/
3. ACC, *Management of Cardiac Sarcoidosis: Key Points* (2024): distribución habitual pero inespecífica de LGE y papel complementario de FDG-PET. https://www.acc.org/latest-in-cardiology/ten-points-to-remember/2024/08/19/15/18/management-of-cardiac-sarcoidosis
4. Delphi internacional de expertos (2025): consenso sobre valor pronóstico de LGE, sin umbral universal de carga ni acuerdo definitivo de cuantificación; CMR negativa no descarta enfermedad con probabilidad pretest moderada/alta. https://www.jacc.org/doi/full/10.1016/j.jcmg.2025.02.010

**Conteo:** una plantilla específica adicional; MR 83, total 425, pendiente de validación automatizada del inventario completo.

## Tanda 150 — RM cardíaca: sobrecarga férrica y amiloidosis (MR)

**Resultado:** se separan dos indicaciones de caracterización tisular que no deben quedar absorbidas por la plantilla genérica de miocardiopatías: cuantificación de hierro miocárdico mediante T2* y sospecha de amiloidosis cardíaca.

**Sobrecarga férrica — nueva plantilla:** requiere secuencia multi-eco GRE T2*, preferentemente a 1,5 T cuando sea posible, ROI septal medio y documentación de campo, ecos/TE, método de ajuste y calidad. Se informa T2* en ms y R2* si calculado, además de volúmenes/FE VI y VD. Se prohíbe extrapolar umbrales de 1,5 T a 3 T o derivar concentración tisular/riesgo con ecuaciones no validadas para campo/secuencia. T2* hepática se informa solo si se adquiere y valida como medición independiente.

**Amiloidosis — nueva plantilla:** integra cine biventricular, espesores, aurículas, válvulas, trombos y derrames; LGE difuso con técnica PSIR y dificultad de nulling; T1 nativo, ECV y T2 cuando estén adquiridos, con hematocrito y datos técnicos para ECV. Se informa probabilidad por imagen y se explicita que CMR no diferencia de forma definitiva AL frente a ATTR ni excluye AL por sí sola.

**Fuentes externas contrastadas:**
1. SCMR, *Guidelines for Reporting Cardiovascular Magnetic Resonance Examinations* (2022): elementos recomendados para cardiomiopatía por sobrecarga férrica (T2* septal, T1 opcional, volúmenes/FE) y amiloidosis/restrictiva (morfología, LGE, T1 y ECV). https://pmc.ncbi.nlm.nih.gov/articles/PMC9052489/
2. SCMR, *Reference values in cardiovascular magnetic resonance: 2025 update*: técnica T2* multi-eco GRE, preferencia de ROI septal medio, dependencia de campo y valores de referencia separados para 1,5 T y 3 T. https://www.journalofcmr.com/article/S1097-6647%2825%2900015-8/fulltext
3. SCMR/EACVI, consenso de mapping T1/T2/T2*/ECV: T2* para hierro preferiblemente a 1,5 T, secuencia multi-eco GRE, ROI septal y control de rangos locales. https://pmc.ncbi.nlm.nih.gov/articles/PMC5633041/
4. ASNC/AHA/ASE/EANM/HFSA/ISA/SCMR/SNMMI, consenso multimodal de amiloidosis cardíaca, Parte 1: PSIR/LGE, dificultad de nulling, T1 nativo, ECV, límites de CMR para tipificar AL frente a ATTR e integración con cadenas ligeras e imagen nuclear. https://www.journalofnuclearcardiology.org/article/S1071-3581%2823%2906390-0/fulltext

**Conteo:** dos plantillas nuevas y específicas; MR 82, total de catálogo 424, pendiente de validación automatizada del inventario completo.

## Tanda 149 — RM cardíaca congénita: Fontan y Tetralogía de Fallot reparada (MR)

**Resultado:** se incorporan dos plantillas de indicación específica, manteniendo la plantilla general de cardiopatía congénita para otras lesiones. La guía SCMR de reporte de cardiopatía congénita y las plantillas de SCMR distinguen explícitamente lesiones como Fontan y Tetralogía de Fallot.

**Fontan — nueva plantilla:** tipo/etapa de conexión cavopulmonar, fecha y reparaciones, fenestración, conducto/Glenn, ramas pulmonares, colaterales venovenosas y aortopulmonares, retorno venoso y función del ventrículo dominante. Se exige describir planos/VENC/FC/corrección de fondo y calidad de contraste de fase. Se evita calcular Qp/Qs cuando colaterales o anatomía compleja invalidan supuestos y se explicita que la RM no mide directamente presiones Fontan ni sustituye cateterismo.

**Tetralogía de Fallot reparada — nueva plantilla:** volúmenes/FE/masa del VD, volumen y fracción regurgitante pulmonar, tracto de salida/parche, aneurisma/disquinesia, arterias pulmonares y flujo, función VI, lesiones residuales (VSD, válvulas, aorta) y comparación seriada. Se evita indicar reemplazo valvular por un parámetro aislado.

**Fuente externa:** SCMR, *Guidelines for reporting cardiovascular magnetic resonance examinations in patients with congenital heart disease* (2024), que establece los elementos de reporte de lesiones congénitas y cuantificación hemodinámica; SCMR Reporting Templates (Fontan y Tetralogy of Fallot). https://www.journalofcmr.com/article/S1097-6647%2824%2901089-5/fulltext · https://scmr.org/scmr-reporting-templates/

**Conteo:** dos nuevas plantillas activas y diferenciadas; MR 80, total 422. No se elimina ni se fusiona la plantilla congénita general.

## Tanda 148 — RM cardíaca: separación de MCH/miocardiopatía arritmogénica y flujos congénitos (MR)

**Resultado:** la plantilla genérica de miocardiopatías no debe absorber fenotipos con elementos de reporte específicos. Se añadieron dos plantillas independientes y activas: RM para miocardiopatía hipertrófica (MCH) y RM para miocardiopatía arritmogénica (VD/VI). Se conserva la plantilla general para otros fenotipos y se refuerza la plantilla congénita existente.

**MCH — nueva plantilla:** espesor máximo telediastólico por segmento y nivel, patrón de hipertrofia, segmentos no hipertróficos, volúmenes/FE/masa VI y VD, aparato papilar, criptas, SAM, LVOT, insuficiencia mitral, aurícula izquierda, aneurisma apical/trombo y LGE. Se advierte que el gradiente por RM puede infraestimar Doppler y que la RM no establece etiología genética ni reemplaza evaluación hemodinámica.

**Miocardiopatía arritmogénica — nueva plantilla:** volúmenes indexados y FE del VD, anomalías regionales (acinesia/discinesia/abombamiento) con localización, función VI y LGE/afectación biventricular cuando evaluable. La grasa aislada no se trata como criterio diagnóstico; no se fuerza un diagnóstico por RM aislada y se requiere integración con ECG, arritmias, familia y genética.

**Cardiopatía congénita — refuerzo:** se exige documentar VENC, frecuencia cardíaca, plano, corrección de fondo/aliasing, dirección y calidad de las medidas de contraste de fase; flujos netos/anterógrados/retrógrados, volumen y fracción regurgitante cuando proceda; método y limitaciones de Qp/Qs, especialmente ante shunts múltiples, colaterales o regurgitación.

**Fuentes externas contrastadas:**
1. SCMR, *Guidelines for Reporting Cardiovascular Magnetic Resonance Examinations* (2022), protocolo específico MCH y miocardiopatía arritmogénica; incluye distribución de hipertrofia, espesor, SAM/LVOT, papilares, aneurisma apical, volúmenes/función VD y criterios de reporte ARVC. https://pmc.ncbi.nlm.nih.gov/articles/PMC9052489/
2. ESC, *2023 Guidelines for the Management of Cardiomyopathies*: fenotipos MCH/DCM/ARVC/NDLVC y rol de cine, T2, T1 pre/postcontraste, LGE y T2* cuando se sospecha sobrecarga férrica. https://academic.oup.com/eurheartj/article/44/37/3503/7246608
3. SCMR, *Reporting Templates*: plantillas separadas para cardiomiopatía, MCH, Fontan y Tetralogía de Fallot, entre otras. https://scmr.org/scmr-reporting-templates/
4. SCMR, *Guidelines for reporting CMR examinations in patients with congenital heart disease* (2024): requisitos de reporte de anatomía, flujo, estrés y lesiones congénitas. https://www.journalofcmr.com/article/S1097-6647%2824%2901089-5/fulltext
5. SCMR FLIICR Workgroup (2026), *4D flow CMR postprocessing in congenital heart disease*: flujo neto/anterógrado/retrógrado, volumen/fracción regurgitante, VENC, corrección de aliasing y cálculo de Qp:Qs. https://www.journalofcmr.com/article/S1097-6647%2826%2900107-9/fulltext

**Conteo:** se añaden dos plantillas específicas, no se reemplaza ni elimina la genérica. Total de MR pasa de 76 a 78; total del catálogo pasa de 418 a 420, sujeto a validación automatizada del inventario completo. Sin cambios de base de datos, main o producción.

## Tanda 147 — RM cardíaca isquémica: viabilidad y perfusión de estrés (MR)

**Resultado:** revisión de las dos plantillas existentes de cardiopatía isquémica/viabilidad y perfusión de estrés. Se confirma que son protocolos diferentes: la primera caracteriza cicatriz, extensión transmural, función y potencial de recuperación; la segunda evalúa isquemia inducible bajo estrés farmacológico. La presencia de cine y LGE en ambas no justifica fusionarlas.

**Ajustes implementados:**
- En viabilidad se documentan fecha del evento y tiempo desde infarto/revascularización, territorio/tipo de revascularización y estado de injertos si conocido.
- El LGE se informa por segmentos AHA y categorías de transmuralidad (0, ≤25%, 26–50%, 51–75%, 76–100%) cuando la medición sea fiable; se describe patrón isquémico frente a no isquémico y su relación con grosor parietal/motilidad. Reserva contráctil solo si se adquirió dobutamina a baja dosis.
- En perfusión de estrés se registran variables hemodinámicas/ECG y síntomas en basal, etapas de estrés, pico y recuperación; agente/dosis, respuesta, objetivo alcanzado, interrupción, reversión (p. ej. aminofilina) y eventos adversos; además de preparación/cafeína cuando corresponda.
- Se refuerza el análisis visual por modelo AHA de 17 segmentos, extensión/transmuralidad y persistencia del defecto; la comparación con reposo/LGE se hace solo si esas secuencias fueron adquiridas. Se exige distinguir defectos verdaderos de artefactos y no inferir anatomía coronaria ni indicar revascularización automáticamente.

**Fuentes externas contrastadas:**
1. SCMR — *Guidelines for Reporting Cardiovascular Magnetic Resonance Examinations* (2022): apartados de cardiopatía isquémica crónica/viabilidad, perfusión vasodilatadora y función bajo estrés; segmentación AHA de 17 segmentos, extensión/transmuralidad de LGE, persistencia de defectos y comparación con LGE/perfusión de reposo. https://pmc.ncbi.nlm.nih.gov/articles/PMC9052489/
2. SCMR — *Standardized Cardiovascular Magnetic Resonance Imaging Protocols: 2020 Update*: módulos para cardiopatía isquémica crónica/viabilidad, dobutamina a baja dosis para reserva contráctil y perfusión de estrés/reposo. https://pmc.ncbi.nlm.nih.gov/articles/PMC7038611/
3. ACR — *Practice Parameter for the Performance of Cardiac Magnetic Resonance Imaging*: documentación con modelo de 17 segmentos para función, perfusión, viabilidad e infarto. https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=179&ReleaseId=2
4. SCMR — *Cardiac MRI Stress Perfusion Studies Template* (aprobación 2025): marco estructurado de informe para perfusión de estrés. https://scmr.org/wp-content/uploads/2026/02/SCMR-Stress-Perfusion-Template.pdf

**Resultado de contenido:** se mantienen separadas las dos indicaciones y se enriquecen técnica/hallazgos sin imponer umbrales universales de viabilidad ni convertir la RM en una orden de revascularización. Prueba de regresión ampliada. Sin cambio de conteo. La selección del estrés y la interpretación cuantitativa dependen de protocolo, equipo y contexto clínico.

## Tanda 146 — RM cardíaca para miocarditis: Lake Louise revisado y control de mapping (MR)

**Resultado:** se revisó la plantilla específica de miocarditis frente a los criterios Lake Louise revisados (2018), el consenso SCMR sobre mapping T1/T2/ECV y el documento ACC 2024. Se conserva separada de RM de cardiopatía isquémica/viabilidad, perfusión de estrés, fenotipado de miocardiopatías y cardiopatía congénita.

**Ajustes clínicos implementados:**
- Para ECV se solicita registrar hematocrito (preferentemente antes o dentro de las 24 h), momento postcontraste y método.
- T1, T2 y ECV deben interpretarse con referencias locales validadas para campo, equipo y secuencia; se exige revisar mapas y controles de calidad antes de utilizar los valores diagnósticamente.
- Se explicitan derrame/pericarditis y disfunción sistólica regional/global como criterios de apoyo, sin confundirlos con los dos dominios principales.
- Se aclara que un marcador aislado T1-based o T2-based puede apoyar inflamación en un contexto clínico adecuado, pero tiene menor especificidad y no equivale a cumplir el criterio principal combinado: al menos un marcador T2 (edema) más uno T1 (lesión miocárdica).

**Fuentes externas contrastadas:**
1. ACC — *2024 Expert Consensus Decision Pathway on Strategies and Criteria for the Diagnosis and Management of Myocarditis*: criterios Lake Louise revisados, limitaciones por momento/técnica, dependencia de campo y secuencia, rangos normales locales y control de calidad de mapas. https://www.jacc.org/doi/10.1016/j.jacc.2024.10.080
2. Ferreira et al. — *Cardiovascular Magnetic Resonance in Nonischemic Myocardial Inflammation: Expert Recommendations*, JACC 2018: fundamento de los dos dominios T1/T2 y criterios de apoyo. https://www.jacc.org/doi/10.1016/j.jacc.2018.09.072
3. SCMR/EACVI — *Clinical recommendations for cardiovascular magnetic resonance mapping of T1, T2, T2* and extracellular volume*: hematocrito, tiempos de adquisición ECV, requisitos técnicos y validación de valores de mapping. https://pmc.ncbi.nlm.nih.gov/articles/PMC5633041/
4. SCMR — *Guidelines for reporting cardiovascular magnetic resonance examinations* (2022): campos y secuencias recomendadas para informes CMR. https://events.scmr.org/wp-content/uploads/2024/08/Reporting-CMR.pdf

**Resultado de contenido:** se refuerza la interpretación cuantitativa y el uso correcto de los criterios revisados sin introducir umbrales universales. Prueba de regresión ampliada. Sin cambio de conteo. No sustituye la correlación clínica, bioquímica ni la validación local de secuencias/mapas.

## Tanda 145 — RM prostática: diagnóstico, mapeo prebiopsia y vigilancia activa (MR)

**Resultado:** se revisaron las tres plantillas prostáticas activas y se mantiene su separación clínica:
1. **mpMRI diagnóstica PI-RADS v2.1:** detección/localización de cáncer clínicamente significativo en próstata sin tratamiento radical previo.
2. **Mapeo prebiopsia:** comunicación de blancos para fusión RM-ecografía/biopsia dirigida; no informa el procedimiento de biopsia ni vigilancia activa.
3. **Vigilancia activa PRECISE v2:** evaluación longitudinal en cáncer confirmado, con comparación de imágenes y cambio radiológico; no es diagnóstico inicial ni mapeo prebiopsia.

**Correcciones implementadas tras cotejo:**
- En diagnóstico PI-RADS, Hallazgos ahora explicita hasta cuatro lesiones PI-RADS 3–5 ordenadas por sospecha, sector PI-RADS v2.1, tamaño, plano/secuencia, serie/imagen, lesión índice, margen/EPE, haces neurovasculares y vesículas seminales. Se conservan los campos de PSA, PSAd, calidad y antecedentes.
- En vigilancia activa, Técnica exige calidad diagnóstica mínima PI-QUAL ≥4 para aplicar PRECISE v2; si la calidad es insuficiente, se asigna PRECISE X y se explica por qué no se puede puntuar 1–5.
- La comparación incluye explícitamente la RM basal (primera RM asociada al diagnóstico histológico) y la inmediatamente previa. Se documentan cambios por lesión, medición en T2 (al menos dos diámetros cuando sea posible), secuencia/imagen y mapa visual si disponible.
- Se explicita que la puntuación PRECISE global corresponde a la máxima de cualquier lesión, y se mantienen 3-V/3-NonV y PRECISE 5 solo para progresión radiológica a ≥T3a.

**Fuentes externas contrastadas:**
1. ACR — *PI-RADS v2.1 Report Template*: recomienda documentar PSA/biopsias previas, técnica conforme a PI-RADS, volumen y densidad de PSA, hasta cuatro lesiones en orden de sospecha, sector e imagen/serie, tamaño, secuencias, margen/EPE, haces neurovasculares y vesículas seminales. https://cs.acr.org/-/media/ACR/Files/RADS/PI-RADS/PIRADS-V2-1Report-Template.pdf
2. ACR — página oficial PI-RADS: acceso al estándar y léxico v2.1. https://www.acr.org/Clinical-Resources/Clinical-Tools-and-Reference/Reporting-and-Data-Systems/PI-RADS
3. Englman et al. — *PRECISE Version 2: Updated Recommendations for Reporting Prostate Magnetic Resonance Imaging in Patients on Active Surveillance for Prostate Cancer*, European Urology, 2024. Consenso sobre calidad mínima, comparación basal y previa, score máximo por lesión, subcategorías 3-V/3-NonV, medición en T2 y PRECISE X. https://pubmed.ncbi.nlm.nih.gov/38556436/
4. Texto completo PRECISE v2: https://discovery.ucl.ac.uk/id/eprint/10190430/1/1-s2.0-S0302283824022322-main.pdf

**Resultado de contenido:** las tres indicaciones siguen separadas; se refuerza la estructura de mapeo PI-RADS y se corrigen requisitos de calidad y comparación PRECISE v2. Se añadieron aserciones de regresión. Sin cambio de conteo. La puntuación final y las decisiones de biopsia/vigilancia siguen requiriendo interpretación radiológica y contexto clínico.

## Tanda 144 — PET con FDG y SSTR: indicaciones y comparabilidad cuantitativa (PT)

**Resultado:** revisión de las tres plantillas PET activas. Se confirma que FDG-PET/CT oncológico y FDG-PET/CT para infección/inflamación son estudios distintos, con preparación, historia clínica, cobertura, interpretación y conclusiones específicas. La plantilla SSTR-DOTATATE permanece como PET híbrido y no se mezcla con gammagrafía SPECT ni con PRRT terapéutica.

La revisión de SSTR identificó una precisión cuantitativa necesaria: ACR–ACNM–SNMMI advierte que los SUV de ⁶⁸Ga-DOTATATE y ⁶⁴Cu-DOTATATE no son directamente comparables. Se añadió al apartado de Hallazgos que, si se informa SUV, deben documentarse trazador, intervalo inyección-adquisición, equipo/reconstrucción y método; la comparación longitudinal requiere condiciones técnicas comparables. Se conserva la cautela de no trasladar sin aclaración el Krenning validado en gammagrafía SPECT a PET, aunque el concepto pueda adaptarse con método explícito.

**Fuentes externas contrastadas:**
1. EANM — *[¹⁸F]FDG PET/CT: EANM Procedure Guidelines for Tumour Imaging, Version 3.0* (2025): indicaciones oncológicas, historia y tratamientos concomitantes, estandarización de adquisición/reconstrucción, control de calidad y comparabilidad de cuantificación. https://www.sciencedirect.com/science/article/pii/S3051292125000065
2. EANM/SNMMI — *Guideline/Procedure Standard for [¹⁸F]FDG Hybrid PET Use in Infection and Inflammation in Adults, v2.0*: preparación, indicaciones, tiempos, cobertura, tratamientos y factores que modifican la interpretación. https://link.springer.com/article/10.1007/s00259-024-06915-3
3. ACR–ACNM–SNMMI — *Practice Parameter for the Performance of Gallium-68 and Copper-64 DOTATATE PET/CT Imaging for Neuroendocrine Tumors*: indicaciones, adquisición, tiempo de captación, cuantificación y limitaciones de SUV entre trazadores. https://gravitas.acr.org/PPTS/GetDocumentView?docId=18

**Resultado de contenido:** se mantiene la separación por indicación y modalidad; se añade salvaguarda de comparabilidad SUV para SSTR PET y prueba de regresión. Sin cambio de conteo. La selección del radiotrazador y la interpretación final siguen dependiendo de la indicación, disponibilidad y protocolo validado local.

## Tanda 143 — Doppler transcraneal: separación de indicaciones (US)

**Resultado:** se revisaron cinco protocolos con objetivos fisiológicos y criterios de interpretación distintos. Se mantienen independientes: (1) TCD hemodinámico general; (2) vigilancia seriada de vasoespasmo en hemorragia subaracnoidea aneurismática; (3) monitorización de señales microembólicas (HITS/MES); (4) detección funcional de shunt derecha-izquierda con microburbujas y maniobra provocadora; y (5) cribado pediátrico de riesgo de ictus en enfermedad falciforme.

Se verifican estos límites clínicos en las cuatro secciones de cada plantilla:

- El TCD hemodinámico general informa vasos, ventanas, profundidades y velocidades efectivamente muestreados; no se convierte en diagnóstico anatómico de estenosis ni incorpora contraste/maniobras de un estudio de shunt.
- En vasoespasmo post-HSA se registra tendencia seriada y relación de Lindegaard cuando procede. La velocidad aislada no basta para diagnosticar vasoespasmo; el TCD no diagnostica por sí solo isquemia cerebral tardía (DCI). CTA/CTP/angiografía se consideran según clínica y discordancia, no como recomendación automática.
- La monitorización de HITS/MES informa duración, vaso, ventana, calidad y revisión manual de señales automáticas. Un resultado negativo solo describe el periodo y territorio monitorizados; no excluye embolización fuera de ese muestreo.
- El TCD con burbujas detecta y gradúa funcionalmente shunt derecha-izquierda, pero no localiza por sí solo el origen intracardíaco frente al intrapulmonar ni demuestra PFO anatómico. La ecocardiografía/TEE se reserva para caracterización anatómica cuando esté indicada.
- En drepanocitosis pediátrica se documentan fenotipo, edad, transfusión/tratamiento y técnica (TCD no imagen frente a TCCD). Se distingue TAMMV de TAMX y se prohíbe sustituirlos por PSV o intercambiar umbrales entre técnicas; la categoría se remite al protocolo validado del centro y a la guía vigente.

**Fuentes externas contrastadas:**
1. AHA/ASA — *2023 Guideline for the Management of Patients With Aneurysmal Subarachnoid Hemorrhage*: TCD seriado es razonable para detectar vasoespasmo y ayudar a predecir DCI; CTA/CTP aportan evaluación complementaria en pacientes seleccionados. https://www.ahajournals.org/doi/10.1161/STR.0000000000000436
2. ASH — *2020 Guidelines for Sickle Cell Disease: Prevention, Diagnosis, and Treatment of Cerebrovascular Disease*: criterios de cribado por TCD en niños con HbSS/HbSβ0; los umbrales difieren entre técnica no imagen y TCD con imagen, y no se debe basar la decisión en PSV. https://ashpublications.org/bloodadvances/article/4/8/1554/454384/American-Society-of-Hematology-2020-guidelines-for
3. ACR — *Practice Parameter for the Performance of Transcranial Doppler Ultrasound*: alcance de los procedimientos TCD, monitorización de embolia, detección de shunt y requisitos de interpretación/documentación. https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=160
4. Alexandrov et al. — *Practice Standards for Transcranial Doppler (TCD) Ultrasound. Part II: Clinical Indications and Expected Outcomes*: indicaciones establecidas y diferenciación entre hemodinámica, vasoespasmo, embolia y shunt. https://pubmed.ncbi.nlm.nih.gov/20977531/
5. *Standards in Neurosonology. Part II*: protocolo de detección de shunt derecha-izquierda, maniobra de Valsalva, graduación de señales y limitación anatómica del TCD. https://pmc.ncbi.nlm.nih.gov/articles/PMC4834370/

**Resultado de contenido:** las cinco indicaciones quedan diferenciadas y se amplía la prueba de regresión para impedir que la monitorización microembólica se fusione con el estudio de shunt. Sin cambio en el conteo del catálogo. Esta revisión de plantillas no sustituye acreditación del laboratorio, control de calidad del equipo ni validación clínica local.

## Tanda 142 — Cardiología nuclear: perfusión, ERNA/MUGA, ATTR y viabilidad

**Resultado:** cotejo de seis plantillas cardíacas NM contra guías de ASNC/SCMR/ESC:

- Perfusión miocárdica SPECT/CT de 1 día y 2 días se conserva separada: el protocolo de 1 día permite estrategia estrés-primero con reposo opcional; el de 2 días documenta la separación temporal para evitar interferencia de actividad residual. No se fijan actividades universales.
- MUGA/ERNA de reposo/estrés se mantiene separado de perfusión; no se infiere isquemia coronaria desde ventriculografía radionúclida.
- MUGA de seguimiento cardio-oncológico se refuerza para dejar claro que es una alternativa de tercera línea cuando TTE no es diagnóstica y CMR no está disponible/está contraindicada, no una modalidad de vigilancia universal.
- Gammagrafía PYP/DPD/HMDP para ATTR exige SPECT para confirmar captación miocárdica; H/CL no se usa como diagnóstico aislado. La plantilla exige cadenas ligeras libres e inmunofijación sérica y urinaria, y prohíbe concluir ATTR si existe proteína monoclonal.
- Viabilidad miocárdica perfusión/FDG requiere perfusión en reposo y preparación metabólica específica; no equivale a perfusión de estrés ni determina por sí sola el beneficio de revascularización.

**Fuentes externas contrastadas:**
1. ASNC/AHA/ASE/EANM/HFSA/ISA/SCMR/SNMMI — *Expert Consensus Recommendations for Multimodality Imaging in Cardiac Amyloidosis* y addendum: SPECT obligatorio para localizar captación miocárdica, distinguir pool sanguíneo/hueso y evitar diagnóstico basado solo en H/CL. https://www.journalofnuclearcardiology.org/article/S1071-3581%2823%2901519-2/fulltext
2. ASNC — *Imaging Guidelines for SPECT Nuclear Cardiology Procedures*: protocolos de 1 y 2 días, actividades adaptadas a paciente/cámara y uso de stress-first cuando sea posible. https://www.journalofnuclearcardiology.org/article/S1071-3581%2823%2906859-9/fulltext
3. ESC — *2022 Guidelines on Cardio-Oncology*: ecocardiografía como primera línea; CMR si TTE no es diagnóstica; MUGA solo como tercera línea si TTE y CMR no están disponibles. https://academic.oup.com/ehjcimaging/article/23/10/e333/6675075
4. SCMR — *Standardized Cardiovascular Magnetic Resonance Imaging Protocols: 2020 Update*: perfusión de estrés como adquisición de primer paso y secuencias de perfusión en reposo cuando correspondan. https://pmc.ncbi.nlm.nih.gov/articles/PMC7038611/

**Resultado de contenido:** se corrige la jerarquía de selección de MUGA cardio-oncológica; las demás plantillas ya contenían las salvaguardas clave. Se agregan pruebas de regresión para mantener separadas estas indicaciones. No se cambió el conteo del catálogo.

## Tanda 141 — Terapias radionúclidas y radioembolización

**Resultado:** revisión de la separación entre diagnóstico, administración terapéutica, planificación y verificación postratamiento:

- Rastreo corporal diagnóstico con radioyodo (¹²³I / baja actividad de ¹³¹I) y administración terapéutica de ¹³¹I permanecen como informes distintos. El rastreo posterapéutico se documenta por separado; la indicación y actividad de radioyodo no se prescriben automáticamente desde la plantilla.
- PRRT con ¹⁷⁷Lu-DOTATATE se mantiene separada del PET SSTR diagnóstico. Se refuerza el registro de análogos de somatostatina (formulación y última dosis), aminoácidos nefroprotectores, premedicación, parámetros de laboratorio y radioprotección/prevención de contaminación por fluidos y excretas.
- Terapia con ²²³Ra se mantiene como procedimiento terapéutico específico para la indicación aprobada, con ciclo, actividad, hemograma y eventos adversos; el informe no se presenta como evaluación de respuesta.
- Radioembolización ⁹⁰Y conserva tres fases independientes: mapeo pretratamiento con ⁹⁹ᵐTc-MAA, administración de microesferas y verificación/dosimetría postratamiento. La MAA no se presenta como predicción exacta de la distribución final; la dosimetría absoluta requiere adquisición y calibración cuantitativa validadas.

**Fuentes externas contrastadas:**
1. SNMMI — *Guideline for Therapy of Thyroid Disease with ¹³¹I (Sodium Iodide) 3.0*: evaluación, administración, radioprotección y documentación de terapia con radioyodo. https://snmmi.org/Web/Clinical-Practice/Procedure-Standards/Standards/SNMMI%20guideline%20for%20Therapy-of-Thyroid-Disease-with-131I--Sodium-Iodide--3-0.aspx
2. ATA 2025 — *Management Guidelines for Adult Patients with Differentiated Thyroid Cancer*: selección individualizada de RAI; rastreo diagnóstico con ¹²³I o baja actividad de ¹³¹I puede considerarse antes de terapia y no equivale a administración terapéutica. https://journals.sagepub.com/doi/10.1177/10507256251363120
3. NANETS/SNMMI — *Procedure Standard for Somatostatin Receptor–Based PRRT with ¹⁷⁷Lu-DOTATATE*: selección multidisciplinaria, intervalo respecto a análogos de somatostatina, aminoácidos, radioprotección, monitorización renal/hematológica y seguimiento. https://pmc.ncbi.nlm.nih.gov/articles/PMC12079155/
4. ACR–ACNM–ARS–SNMMI — *Practice Parameter for the Performance of Therapy With Radium-223 Dichloride* (actualización 2025): indicaciones, evaluación, administración, manejo del radiofármaco y seguridad. https://pubmed.ncbi.nlm.nih.gov/40851434/
5. AAPM — *Medical Physics Practice Guideline 14.a: Yttrium-90 Microsphere Radioembolization*: diferencias entre MAA pretratamiento y distribución real de ⁹⁰Y; requisitos de cuantificación postratamiento. https://pmc.ncbi.nlm.nih.gov/articles/PMC10860558/

**Resultado de contenido:** se añade trazabilidad de análogos de somatostatina y medidas de radioprotección al informe PRRT. Las demás separaciones y guardarraíles revisados se mantienen. Esta revisión documental no sustituye la validación prospectiva ni la aprobación institucional.

## Tanda 140 — PET/CT FDG, SSTR y separación de modalidad (PT/NM)

**Resultado:** se recuperó el snapshot anterior al commit `35bc8821` y se cotejaron las tres definiciones que se retiraron de NM con el catálogo PT resultante. Las dos definiciones FDG retiradas eran duplicaciones de clasificación/modalidad: una para oncología y otra para infección/inflamación. No eran una sola indicación compartida ni se fusionaron entre sí. Ambas permanecen como plantillas PT separadas, cada una con sus cuatro secciones (Técnica, Hallazgos, Impresión Diagnóstica y Recomendaciones) y campos/criterios propios. El contenido PT fue revisado y ampliado, por lo que no es una copia textual byte a byte de los registros NM históricos; conserva y desarrolla el mismo alcance clínico. La plantilla SSTR-DOTATATE también se trasladó a PT; su contenido clínico histórico coincide con la definición PT al excluir los metadatos de modalidad y región anatómica. La evaluación de viabilidad miocárdica por perfusión/18F-FDG permanece en NM: exige correlación perfusión-metabolismo, preparación metabólica de viabilidad y análisis match/mismatch, y no se debe confundir con FDG-PET oncológico ni infeccioso. Se añadió una prueba que protege esta separación y la integridad de las cuatro secciones.

La plantilla PT de FDG para infección/inflamación se amplía para registrar intervalo inyección-adquisición (mínimo habitual ≥60 min; considerar ~90 min o imágenes tardías en indicaciones seleccionadas como vasculitis, sarcoidosis cardíaca o endocarditis, según protocolo), y se conserva la preparación específica para inflamación cardíaca y el registro de tratamientos/condiciones que alteran captación. Se añade cautela de interpretación en infección de injerto vascular en periodo posoperatorio temprano.

**Fuentes externas contrastadas:**
1. ACR–ACNM–SNMMI — *Practice Parameter for the Performance of Gallium-68 and Copper-64 Dotatate PET/CT Imaging for Neuroendocrine Tumors*: identifica SSTR-DOTATATE como PET híbrido y describe sus indicaciones; diferencia esta modalidad de gammagrafía planar/SPECT. https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=18
2. EANM/SNMMI — *Guideline/Procedure Standard for [18F]FDG Hybrid PET Use in Infection and Inflammation in Adults, v2.0*: preparación, intervalo de captación, cobertura, tratamiento concomitante, vacunación, cirugía/procedimientos recientes, interpretación visual y limitaciones del SUV. https://link.springer.com/article/10.1007/s00259-024-06915-3
3. EANM/SNMMI — *FDG PET/CT: Guidelines for Tumour Imaging*: guía para indicación, adquisición, interpretación e informe oncológico. https://snmmi.org/Web/Web/Clinical-Practice/Procedure-Standards/Standards/EANM%20SNMMI%20FDG-PET-CT-guidelines-for-tumour-imaging.aspx
4. AAPM — *Medical Physics Practice Guideline 14.a: Yttrium-90 microsphere radioembolization*: la MAA pretratamiento no predice perfectamente la distribución final; la dosimetría postratamiento requiere PET o SPECT cuantitativa validada y no debe presentarse una imagen no cuantitativa como dosimetría absoluta. https://pmc.ncbi.nlm.nih.gov/articles/PMC10860558/

**Conteo tras reclasificación/consolidación:** CR 117; CT 64; DX 5; MG 10; MR 76; NM 37; PT 3; US 106. Total: 418. UUID únicos: 418; inactivos: 0.

**Límite:** esta tanda resuelve duplicación y clasificación de modalidad de los protocolos PET indicados y revisa guardarraíles concretos; no certifica la totalidad de los protocolos PET/NM ni sustituye validación prospectiva o aprobación institucional.

## Tanda 139 — TC de cráneo: sin contraste, postcontraste y simple más postcontraste (CT)

**Resultado:** se confirmó que son tres adquisiciones distintas y no deben confundirse: (1) TC sin contraste IV para escenarios agudos/no agudos según indicación; (2) TC postcontraste de fase única, sin asumir una fase simple previa; y (3) TC con fase simple y postcontraste cuando ambas aportan información para una pregunta seleccionada. Se renombró la segunda como «TC de Cráneo Postcontraste IV (Fase Única; Indicación Seleccionada)» y se reforzó la descripción de la tercera. Ambas variantes contrastadas se limitan a indicaciones justificadas y no se presentan como estudio inicial rutinario de trauma o ictus. Se añade regresión que protege la distinción de fases y prohíbe inferir permeabilidad arterial/venosa desde TC convencional.

**Fuentes externas contrastadas:**
1. ACR–ASNR–SPR — *Practice Parameter for the Performance of Computed Tomography (CT) of the Head*: el contraste IV puede aumentar sensibilidad para masas, infección o algunas alteraciones vasculares; su uso depende de la indicación y no convierte el estudio en angiografía/venografía. https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=76&ReleaseId=2
2. ACR — *Appropriateness Criteria: Altered Mental Status, Coma, Delirium, and Psychosis*: la TC craneal contrastada puede considerarse ante sospecha de infección, tumor o inflamación, pero no aporta valor significativo como primera línea aguda frente a TC sin contraste; el estudio simple+contraste no tiene respaldo como imagen inicial rutinaria en ese escenario. https://acsearch.acr.org/list/TopicNarrativePdf?topicId=271
3. ACR — *Appropriateness Criteria: Brain Tumors* (2024): MRI sin y con contraste es el examen preferido para evaluación tumoral; CT con o sin contraste no sustituye el protocolo de RM cuando esta está disponible y es apropiada. https://acsearch.acr.org/list/TopicNarrativePdf?topicId=336

**Límite:** no usar la TC postcontraste convencional para declarar permeabilidad de senos durales o arterias; no inferir una fase simple que no se adquirió; no usar simple+contraste como protocolo universal.



## Tanda 158 — hemangioma hepático y gammagrafía ósea (2026-12-25)

Se revisaron las cuatro secciones de cada plantilla y se cotejaron con estándares de sociedades profesionales. Se actualizaron placeholders y resúmenes `defaults`; `sections[].default_text` permanece vacío para no precargar hallazgos.

- **Hemangioma hepático con eritrocitos autólogos marcados** (`6e3a4ca7-5272-4579-8c7d-941e38a576af`): se detalló fase dinámica inicial (aprox. 1–2 s/frame durante 60 s), adquisición tardía de pool habitualmente 30–120 min y posibilidad de prolongar según tamaño/llenado, SPECT/CT para localización (especialmente lesiones pequeñas), patrón de llenado progresivo y límites de un estudio sin fase tardía suficiente. La práctica ACR–ACNM–SNMMI–SPR confirma uso de eritrocitos autólogos, preferencia de marcaje in vitro por eficiencia, y actividad/protocolo dependientes del paciente y del servicio. Fuente: [ACR–ACNM–SNMMI–SPR Practice Parameter for GI, Hepatic and Splenic Scintigraphy](https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=80&ReleaseId=2), apartados de radiotrazadores y pool hepático; [EANM Technologist’s Guide 2023, capítulo 6](https://eanm.org/wp-content/uploads/2024/06/EANM_2023_TechGuide.pdf).
- **Gammagrafía ósea de cuerpo entero** (`2fe70a1d-4f45-421e-9832-1cf7ee297811`): se precisó survey anterior/posterior de todo el esqueleto axial y apendicular, imágenes tardías usualmente 2–4 h, hidratación/micción, vistas focales y SPECT/CT como complementos, retraso adicional cuando proceda y limitación para metástasis predominantemente líticas. Fuente: [SNMMI Practice Guideline for Bone Scintigraphy 4.0](https://snmmi.org/common/Uploaded%20files/Web/Clinical%20Practice/Procedure%20Standards/2023/Bone%20Scintigraphy_UPDATED2024.pdf), definiciones, adquisición e interpretación; [ACR–ACNM–SNMMI–SPR Practice Parameter for Skeletal Scintigraphy](https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=127&ReleaseId=2); [EANM Practice Guidelines for Bone Scintigraphy](https://pmc.ncbi.nlm.nih.gov/articles/PMC4932135/).
- **Gammagrafía ósea regional** (`1bd4ab07-d5ff-490c-b2d6-1320d90556c8`): se hizo explícito que puede ser vista focal complementaria o adquisición inicial limitada, pero no un survey corporal; las conclusiones se restringen al campo adquirido. Fuente: SNMMI Bone Scintigraphy 4.0, definiciones de whole-body y limited-area/spot-view imaging, y ACR–ACNM–SNMMI–SPR Practice Parameter.

Estado tras esta tanda: 23/425 con segunda pasada semántica completa; 402/425 pendientes. Validación final independiente y aprobación clínica para liberación permanecen en 0/425. La revisión documental no sustituye revisión por especialistas ni validación institucional.


## Tanda 159 — renograma dinámico y gammagrafía renal cortical DMSA (2026-12-25)

Se releen las cuatro secciones de ambas plantillas y se cotejan con estándares de sociedades profesionales. Se actualizan placeholders y los resúmenes heredados `defaults`; `sections[].default_text` permanece vacío para no precargar hallazgos.

- **Renograma dinámico (MAG3/DTPA)** (`e21a6a10-9c3d-4a5b-8f21-001000000004`): se delimita el objetivo como perfusión, captación, función diferencial, tránsito y drenaje. MAG3 se prioriza para evaluación tubular/diurética, especialmente con función reducida; DTPA se identifica como agente de filtración glomerular y GFR. Se incorporan hidratación y micción previa, posición/proyección (incluido trasplante), protocolos diuréticos diferenciados (F−15, F=0, F+10 sentado, F+20), ajuste individual de furosemida, documentación de imágenes postmicción/upright y limitaciones por función baja, pelvis dilatada, vejiga llena y diuresis inadecuada. Se elimina la mezcla ambigua del protocolo ACEI/captopril dentro del renograma diurético y se advierte que T½ aislado no diagnostica obstrucción; tampoco se usa el término impreciso «obstrucción parcial».
- **Gammagrafía renal cortical 99mTc-DMSA** (`e21a6a10-9c3d-4a5b-8f21-001000000005`): se precisa adquisición habitual a 2–4 h, vistas posterior y oblicuas, uso selectivo de pinhole/SPECT y SPECT/CT solo si añade valor, imágenes tardías si función reducida/hidronefrosis y cuantificación de función diferencial con ROI/corrección de fondo y media geométrica cuando la anatomía lo exige. Se diferencia defecto agudo de cicatriz madura, se mantiene el intervalo mínimo de 6 meses para valorar secuela y se evita usar DMSA como cribado rutinario de infección urinaria no complicada o para inferir reflujo/drenaje.

**Fuentes externas contrastadas:**
1. Taylor AT et al. *SNMMI Procedure Standard/EANM Practice Guideline for Diuretic Renal Scintigraphy in Adults With Suspected Upper Urinary Tract Obstruction 1.0* (2018), secciones de hidratación, selección de radiofármaco, protocolos F, dosis/ajuste de diurético, imágenes postmicción y criterios de interpretación. https://pmc.ncbi.nlm.nih.gov/articles/PMC6020824/
2. ACR–ACNM–SPR. *Practice Parameter for the Performance of Renal Scintigraphy* (revisión publicada 2025), secciones de renografía dinámica, MAG3/DTPA, DMSA, protocolo F+10 sentado, función renal pediátrica y adquisición cortical 2–4 h. https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=151&ReleaseId=2
3. SNMMI/EANM. *Pediatric [99mTc]Tc-DMSA Renal Cortical Scintigraphy: An Update* (2022), distinción entre pielonefritis aguda y cicatriz, variantes anatómicas y estudio para cicatriz al menos 6 meses tras la última UTI. https://link.springer.com/article/10.1007/s40336-022-00484-x

Se añade prueba de regresión T159 para asegurar los límites de ambas modalidades y la estructura de cuatro secciones. El registro CSV marca estos dos UUID como `REVISADA_Y_CORREGIDA_T159`. Estado global: 25/425 con segunda pasada semántica completa; 400/425 pendientes; validación final y aprobación clínica 0/425. La revisión documental no sustituye validación institucional.


## Tanda 160 — perfusión cerebral, DaT-SPECT y paratiroides (2026-12-25)

Se revisaron las cuatro secciones de las tres plantillas NM en orden de catálogo. Se ampliaron placeholders para recoger la indicación, adquisición, interpretación, limitaciones y condiciones técnicas sin introducir hallazgos predeterminados; `sections[].default_text` permanece vacío.

- **SPECT de perfusión cerebral HMPAO/ECD** (`f1a0c004-0001-4000-8000-000000000001`): se separan ventanas de adquisición por trazador (ECD ≥45 min; HMPAO >90 min), condiciones ambientales reproducibles, medicación/sustancias que alteran perfusión, evaluación ictal/interictal con EEG y tiempos de inyección, protocolo de reserva cerebrovascular con acetazolamida/CO₂ y limitaciones. Se evita confundir perfusión cerebral con DaT-SPECT o PET amiloide. Fuente: [ACR–ACNM–SNMMI–SPR Practice Parameter for Single-Photon Emission Brain Perfusion Imaging](https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=187), apartados de trazadores, preparación, reserva cerebrovascular, epilepsia y adquisición.
- **DaT-SPECT ¹²³I-ioflupano** (`f1a0c004-0001-4000-8000-000000000002`): se documentan fármacos con posible interferencia sin recomendar retirada automática; hora estandarizada de adquisición (habitualmente 3–6 h), posicionamiento/cobertura, parámetros de ¹²³I y cuantificación dependiente de cámara, reconstrucción, ROI y base normativa. Se explicita que un déficit presináptico no distingue por sí solo las distintas enfermedades parkinsonianas. Fuentes: [EANM practice guideline/SNMMI procedure standard for dopaminergic imaging in Parkinsonian syndromes](https://link.springer.com/article/10.1007/s00259-020-04817-8), [EMA DaTSCAN Product Information](https://www.ema.europa.eu/en/documents/product-information/datscan-epar-product-information_en.pdf).
- **Gammagrafía paratiroidea con sestamibi** (`f1a0c004-0001-4000-8000-000000000003`): se delimita a localización preoperatoria o enfermedad persistente/recurrente con hiperparatiroidismo bioquímicamente establecido; se detallan fases temprana/tardía, cobertura hasta mediastino, SPECT/CT temprano, doble trazador/sustracción y causas de falsos negativos/positivos. Se aclara que no es cribado ni establece el diagnóstico bioquímico. Fuentes: [ACR–ACNM–SNMMI–SPR Practice Parameter for Parathyroid Scintigraphy](https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=52&ReleaseId=2), [EANM practice guidelines for parathyroid imaging](https://pmc.ncbi.nlm.nih.gov/articles/PMC8263421/).

Se añadió prueba de regresión T160 para los tres protocolos y sus límites de interpretación. El ledger registra los tres UUID como `REVISADA_Y_CORREGIDA_T160`. Estado global tras T160: 28/425 con segunda pasada semántica completa; 397/425 pendientes; NM 20/37; validación final y aprobación clínica 0/425. La revisión documental no sustituye validación institucional.

## Tanda 161 — leucocitos marcados, coloide hepatoesplénico y ¹²³I-MIBG (2026-12-25)

Se revisaron las cuatro secciones de las tres plantillas NM siguientes en el orden del catálogo. Se actualizaron placeholders y defaults; sections[].default_text continúa vacío.

- **Leucocitos autólogos marcados** (f1a0c005-0001-4000-8000-000000000001): se precisa recuento leucocitario (habitualmente ≥3.000/µL, preferible >5.000/µL para marcaje), selección del trazador según edad/indicación, adquisición con ¹¹¹In a 18–30 h, HMPAO a 30 min y 2–4 h, y limitación de actividad intestinal tardía en infección abdominal/IBD. Se incorpora QC temprano y comparación medular selectiva para osteomielitis. Fuentes: ACR–ACNM–SNMMI–SPR Practice Parameter for Imaging Infection and Inflammation (https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=19&ReleaseId=2); EANM guideline for WBC scintigraphy (https://pmc.ncbi.nlm.nih.gov/articles/PMC6097781/); EANM Technologist’s Guide, Blood Labelling (https://eanm.org/wp-content/uploads/2024/06/EANM_2019_TechGuide.pdf).
- **Gammagrafía hepatoesplénica con ⁹⁹ᵐTc-sulfuro coloidal** (f1a0c006-0001-4000-8000-000000000001): se concreta la adquisición planar a 10–20 min con vistas anterior, posterior, laterales y oblicuas; distribución reticuloendotelial hepática, esplénica y medular, desplazamiento coloidal y uso selectivo de SPECT/CT. Se limita la caracterización de defectos fotopénicos y se distingue del estudio de hemangioma con eritrocitos marcados. Fuentes: ACR–ACNM–SNMMI–SPR Practice Parameter for GI, Hepatic and Splenic Scintigraphy (https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=80&ReleaseId=2); ACR–SNM–SPR Practice Guideline for Liver and Spleen Scintigraphy (https://snmmi.org/common/Uploaded%20files/Web/Clinical%20Practice/Procedure%20Standards/2010/Liver_Spleen_Scintigraphy_1382731942520_6.pdf).
- **¹²³I-MIBG para feocromocitoma/paraganglioma/neuroblastoma** (f1a0c007-0001-4000-8000-000000000002): se incorporan cribado de fármacos interferentes y coordinación de cualquier retirada con el prescriptor, bloqueo tiroideo, función renal/embarazo/lactancia, adquisición habitual a 24 h (rango 18–48 h), micción previa y SPECT/CT focal. Se evita interpretar captación adrenal variable como tumor y se explicita que MIBG negativo no excluye enfermedad, especialmente por biología/genotipo. Fuentes: EANM/SNMMI radionuclide imaging of pheochromocytoma and paraganglioma guideline (https://pmc.ncbi.nlm.nih.gov/articles/PMC7446938/); ACR Practice Parameter for MIBG scintigraphy (https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=92); EANM Technologist’s Guide, MIBG (https://eanm.org/wp-content/uploads/2024/06/EANM20_TechGuide_digital.pdf); SIOPEN neuroblastoma imaging recommendations (https://onlinelibrary.wiley.com/doi/10.1002/1545-5017.70180).

Se añade prueba de regresión T161 para ventanas temporales, selección de trazador, adquisición y límites de interpretación. El ledger marca estos tres UUID como REVISADA_Y_CORREGIDA_T161. Estado tras T161: 31/425 con segunda pasada semántica completa; 394/425 pendientes; NM 23/37, con 14 pendientes. Validación final independiente y aprobación clínica para liberación permanecen en 0/425. La revisión documental no sustituye validación institucional.


## Tanda 162 — rastreo con radioyodo, terapia ¹³¹I y PRRT ¹⁷⁷Lu-DOTATATE (2026-12-25)

Se revisaron las cuatro secciones de las tres plantillas NM siguientes en orden de catálogo y se actualizaron placeholders/defaults sin agrupar procedimientos.

- **Rastreo corporal diagnóstico ¹²³I/¹³¹I** (`f1a0c007-0001-4000-8000-000000000004`): se restringe el uso de rastreo de seguimiento según riesgo y respuesta; se diferencia ¹²³I de baja actividad ¹³¹I, se documentan preparación TSH, fuentes de yodo, cobertura corporal, SPECT/CT, captaciones fisiológicas/contaminación y límites de un rastreo negativo. El rastreo posterapéutico queda como estudio separado. Fuentes: ATA 2025 Recommendations 36–38 y 49 (https://pmc.ncbi.nlm.nih.gov/articles/PMC13090833/; https://journals.sagepub.com/doi/10.1177/10507256251363120).
- **Terapia ¹³¹I** (`f1a0c007-0001-4000-8000-000000000005`): se refuerzan indicación/objetivo, preparación TSH, dieta baja en yodo 1–2 semanas y exposición a yodo (contraste/amiodarona), exclusión de embarazo y lactancia, actividad prescrita frente a neta administrada, método empírico/dosimétrico, radioprotección individual y rastreo posterapéutico habitualmente 2–10 días después. Fuentes: ATA 2025 (https://pmc.ncbi.nlm.nih.gov/articles/PMC13090833/; https://journals.sagepub.com/doi/10.1177/10507256251363120); SNMMI Appropriate Use Criteria DTC 2025 (https://snmmi.org/common/Uploaded%20files/Web/Clinical%20Practice/Appropriate%20Use%20Criteria/DTC%20AUC%202025%20Update%20FINAL.pdf).
- **¹⁷⁷Lu-DOTATATE PRRT** (`f1a0c007-0001-4000-8000-000000000006`): se añade selección por expresión SSTR y evaluación multidisciplinaria, laboratorio previo a cada ciclo, pauta habitual (7,4 GBq cada 8 ± 1 semanas por cuatro ciclos, no universal), protección renal con lisina/arginina, inicio de aminoácidos 30 min antes y continuación durante/al menos 3 h después según ficha FDA o 4 h según ficha EMA, control de acceso venoso, antiemesis, actividad residual, vigilancia hematológica/renal/hepática y límites de imágenes posterapia. Fuentes: NANETS/SNMMI Procedure Standard (https://pmc.ncbi.nlm.nih.gov/articles/PMC12079155/); FDA DailyMed LUTATHERA (https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=72d1a024-00b7-418a-b36e-b2cb48f2ab55); EMA LUTATHERA product information (https://www.ema.europa.eu/en/documents/product-information/lutathera-epar-product-information_en.pdf).

Se añadió prueba de regresión T162 para verificar separación de procedimientos, preparación/seguridad, administración y límites interpretativos. Ledger: tres UUID marcados `REVISADA_Y_CORREGIDA_T162`. Estado global: 34/425 con segunda pasada semántica completa; 391/425 pendientes; NM 26/37 completadas y 11/37 pendientes. Validación final independiente y aprobación clínica para liberación permanecen en 0/425. La revisión documental no sustituye validación institucional.


## Tanda 163 — revisión de nueve protocolos NM (2026-12-25)

Se cotejaron las cuatro secciones de nueve plantillas: ²²³Ra (DailyMed XOFIGO y ACR); mapeo MAA y terapia/imagen ⁹⁰Y (EANM SOP, EANM liver radioembolization guideline, AAPM MPPG 14.a); ganglio centinela y linfedema (SNMMI AUC); gammagrafía ósea trifásica (SNMMI Bone Scintigraphy 4.0); vaciamiento líquido y dual (ACR–ACNM–SNMMI–SPR GI Practice Parameter y SNMMI GI Transit AUC). Se corrigen umbrales hematológicos y advertencia de combinación para ²²³Ra; similitud catéter/flujo MAA-terapia y límites de predicción; medición de actividad neta; exigencia de imágenes cuantitativas para dosimetría absoluta; descripción de drenaje linfático; tiempos por fase ósea; y referencias separadas para fases líquida/sólida. Nueve UUID marcados REVISADA_Y_CORREGIDA_T163. Total 43/425; 382 pendientes; NM 35/37 completadas, 2 pendientes. Validación final independiente y aprobación clínica: 0/425.


## Tanda 164 — gammagrafía tiroidea con ¹²³I y ⁹⁹ᵐTc-pertecnetato (2026-12-25)

Se revisaron individualmente las cuatro secciones de ambas plantillas y se completaron sus resúmenes defaults. Se mantiene sections[].default_text vacío.

- **Gammagrafía tiroidea con ¹²³I** (f1a0c00a-0001-4000-8000-000000000004): se especifican administración oral, ventanas de imagen 2–6 h y/o 24 h, documentación de medicación/exposición a yodo, verificación de embarazo/lactancia, y separación entre imagen cualitativa y RAIU cuantitativa. Si se mide RAIU se documentan tiempos (habitualmente 4–6 h y 24 h), instrumento/geometría, phantom, fondo, cálculo y rango local. Se evita equiparar intensidad visual a RAIU y se limita la evaluación de organificación a protocolos apropiados.
- **Gammagrafía tiroidea con ⁹⁹ᵐTc-pertecnetato** (f1a0c00a-0001-4000-8000-000000000005): se precisan administración IV y adquisición 5–30 min (habitualmente 15–20 min), cobertura cervical/entrada torácica, medición opcional de TcTU y referencias locales. Se refuerza que el pertecnetato no se organifica, no equivale a RAIU con radioyodo y puede discordar con el radioyodo en enfermedad nodular.

**Fuentes externas contrastadas:**
1. ACR–ACNM–SNMMI–SPR, Practice Parameter for the Performance of Scintigraphy and Uptake Measurements for Benign and Malignant Thyroid Disease: radiofármacos, actividades, interferencias, posiciones, ventanas ¹²³I y ⁹⁹ᵐTc, y medición de captación. https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=60&ReleaseId=2
2. EANM/SNMMI, Practice Guideline for Radio-Iodine Uptake (RAIU) and Thyroid Scintigraphy: mecanismos distintos de captación/organificación, adquisición, interpretación, cuantificación y referencias locales. https://snmmi.org/common/Uploaded%20files/Web/Clinical%20Practice/Procedure%20Standards/2019/EANM%20SNMMI%20Radio%20Iodine%20Uptake%20%28RAIU%29%20and%20Scintigraphy.pdf
3. EANM Technologist's Guide, capítulo 10: adquisición tiroidea con pertecnetato y radioyodo, ventanas y consideraciones técnicas. https://eanm.org/wp-content/uploads/2024/06/EANM20_TechGuide_digital.pdf

Se añade regresión T164 para separación de trazadores, tiempos, RAIU/TcTU, organificación y defaults. Ledger actualizado para ambos UUID. Estado global: **45/425** con segunda pasada semántica completa; **380/425** pendientes. NM **37/37** completadas. Validación final independiente y aprobación clínica para liberación: **0/425**. La revisión documental no sustituye validación institucional.


## Tanda 165 — radiografía abdominal supina, erecta, serie, pediátrica y KUB (2026-12-25)

Se revisaron las cuatro secciones de cinco plantillas CR, conservando la diferencia entre proyección única supina, proyección con haz horizontal, serie seleccionada, protocolo pediátrico y KUB de seguimiento.

- **Abdomen supino** (f8887bce-2bc5-4740-8de2-f27a5fe3f3c1): cobertura anatómica, calidad, distribución del gas y límite para excluir neumoperitoneo/niveles en proyección única.
- **Abdomen erecto** (c53f9af5-ed3c-4626-905c-3b9ac578335a): posición real, hemidiafragmas, alternativa de decúbito lateral izquierdo con haz horizontal y limitación de una imagen negativa.
- **Serie abdominal** (c6c08c83-2228-43af-b54c-0cad7e610c35): registro exclusivo de las vistas realmente adquiridas; integración supino/haz horizontal y advertencia contra excluir obstrucción temprana, asa cerrada o perforación pequeña.
- **Abdomen pediátrico obstructivo** (c2d30e06-9b96-4c7c-acd8-a713a63277b1): edad gestacional/posnatal, técnica pediátrica optimizada, neumatosis/gas portal/aire libre y comunicación urgente de complicaciones; ecografía complementaria según sospecha.
- **KUB** (390db0cd-8f88-47ee-964b-d3bc664e7da0): enfoque de seguimiento de cálculos previamente demostrados como radiopacos, comparación basal y límites por composición, tamaño, localización, flebolitos y superposición. No se presenta como prueba que excluya litiasis ni como sustituto de la modalidad inicial apropiada.

**Fuentes externas contrastadas:**
1. ACR–SAR–SPR, Practice Parameter for the Performance of Abdominal Radiography: indicaciones, vistas, dosis mínima y evaluación de obstrucción, neumatosis y neumoperitoneo. https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=163&ReleaseId=2
2. ACR Appropriateness Criteria, Suspected Small-Bowel Obstruction: valor y limitaciones de la radiografía frente a TC. https://acsearch.acr.org/docs/69476/Narrative/
3. ACR Appropriateness Criteria, Abdominal Pain–Child (2026): radiografía en obstrucción pediátrica, NEC y rol complementario de ecografía. https://acsearch.acr.org/list/TopicNarrativePdf?topicId=351
4. ACR Appropriateness Criteria, Acute Onset Flank Pain—Suspicion of Stone Disease: KUB en seguimiento de cálculo conocido y limitaciones para detección inicial. https://acsearch.acr.org/docs/69362/Narrative/
5. EAU, Guidelines on Urolithiasis: composición/radiopacidad de cálculos y papel de KUB/US en seguimiento. https://uroweb.org/guidelines/urolithiasis/chapter/guidelines

Se añade regresión T165 para proteger las vistas y límites propios de cada plantilla. Ledger: cinco UUID marcados REVISADA_Y_CORREGIDA_T165. Estado global: **50/425** con segunda pasada semántica completa; **375/425** pendientes. CR **5/117**; NM **37/37**. Validación final independiente y aprobación clínica: **0/425**. La revisión documental no sustituye validación institucional.


## Tanda 166 — antebrazo, ATM, cadera, calcáneo y VCUG (2026-12-25)

Se revisaron las cuatro secciones de cinco protocolos CR/fluoroscópicos, conservando su alcance individual.

- **Antebrazo** (97e3ed5a-9211-4376-939c-a148512de33c): se exige incluir codo y muñeca (en la misma o en imágenes dirigidas separadas) para evaluar relaciones radiocapitelar y radiocubital, patrones Monteggia/Galeazzi y posible lesión asociada; se explicitan límites si las articulaciones no se muestran.
- **ATM** (3204ff79-b1ad-4380-b62b-40bf9e1ecfc2): se mantiene como evaluación ósea/traslación según proyección, no como estudio de disco; se reafirma CBCT/TC para detalle óseo/trauma y RM para disco/derrame/tejidos blandos. No se cambian sus secciones porque ya recogían estas limitaciones; se armonizan defaults.
- **Cadera** (6d0e31f3-fb2c-4efe-ae68-12391af43b8b): se conserva cross-table lateral en trauma y se añade conducta si persiste sospecha tras imagen negativa, evitando frog-leg cuando se sospecha fractura/luxación.
- **Calcáneo** (4f2be252-9874-4db8-b383-bd3453e5ee6e): se precisa que ángulos normales no excluyen fractura y cuándo escalar a TC para extensión intraarticular, conminución o discordancia clínico-radiográfica.
- **VCUG** (ca505a56-2d59-4ce7-94b2-029638d9df97): se amplía técnica para cateterización aséptica, vaciamiento inicial, contraste por gravedad, llenado progresivo, fluoroscopia intermitente de baja dosis, imágenes de llenado, fase miccional con uretra completa y fosas renales/vejiga postmicción; se documentan momento y grado máximo del reflujo, residuo y límites si no se logra micción. Se mantiene explícitamente separado de cistografía retrógrada para fuga vesical.

**Fuentes externas contrastadas:** ACR Acute Elbow and Forearm Pain (https://acsearch.acr.org/docs/3195154/Narrative/); AO Surgery Reference forearm radiographic examination (https://surgeryreference.aofoundation.org/orthopedic-trauma/adult-trauma/forearm-shaft/further-reading/clinical-and-radiographic-examination); AAOMR/AAOP TMJ imaging recommendations (https://pmc.ncbi.nlm.nih.gov/articles/PMC12539345/); ACR Acute Hip Pain 2024 (https://acsearch.acr.org/list/TopicNarrativePdf?topicId=189); Merck Manual and AO calcaneal fracture references (https://www.merckmanuals.com/professional/injuries-poisoning/fractures/calcaneal-fractures; https://surgeryreference.aofoundation.org/orthopedic-trauma/adult-trauma/calcaneous/simple-undisplaced-body-fractures/definition); ACR–SPR Practice Parameter for Fluoroscopic and Sonographic VCUG in Children (https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=43&ReleaseId=2).

Se añade regresión T166 para cobertura, límites de modalidad y secuencia VCUG. Ledger: los cinco UUID marcados REVISADA_Y_CORREGIDA_T166; se actualizaron descripciones, técnica, interpretación o recomendaciones en cada plantilla. Estado global: **55/425** con segunda pasada semántica completa; **370/425** pendientes. CR **10/117**; NM **37/37**. Validación final independiente y aprobación clínica: **0/425**. La revisión documental no sustituye validación institucional.


## Tanda 167 — clavícula, codo, enemas de contraste y columna completa (2026-12-25)

Se revisaron las cuatro secciones de cinco plantillas CR/fluoroscópicas y se mantuvieron separados el enema de contraste único y el de doble contraste.

- **Clavícula** (a83bd84f-ce0e-46e1-86c9-54a17ddbc38c): proyecciones AP y cefálica 15–30°, serendipity cuando corresponda, posición y cobertura; TC para desplazamiento posterior medial/lesión esternoclavicular compleja y no como rutina en fractura diafisaria simple.
- **Codo** (deee4639-7a1f-49cc-97fe-f8cf9e3ca139): líneas humeral anterior y radiocapitelar, centros de osificación pediátricos, almohadillas grasas/derrame como posible lesión oculta y opciones de repetición 10–14 días o TC según ACR.
- **Enema de contraste único** (e9a123ef-5120-406b-bb9b-d587d5fb6481): bario de baja densidad 15–25% p/v o yodado hidrosoluble; este último en sospecha de fuga/perforación, posoperatorio temprano, obstrucción/volvulus y segmentos residuales. Preparación omitida/limitada en obstrucción/volvulus; documentar opacificación y segmentos no vistos.
- **Enema de doble contraste** (391952be-6cd5-41cf-ba9a-2328f75770ee): bario ≥80% p/v y aire, recubrimiento/distensión y calidad por segmentos. Se explicitan contraindicaciones (colitis aguda/megacolon tóxico, perforación no aclarada, obstrucción maligna aguda y contexto de intervención endoscópica reciente), y se separa del estudio de fuga/ostomía.
- **Columna completa/escoliosis** (50db81bc-5a0b-4bc2-ad0d-0d93ad4cd9f1): PA de pie para reducir dosis, lateral inicial/según indicación, campo desde unión craneocervical a fémures proximales, postura, verificación de stitching, Cobb, balance y madurez solo si evaluables; controles justificados y comparables.

**Fuentes externas contrastadas:** AO Surgery Reference, *Clavicle fractures—clinical and radiological examination* (https://surgeryreference.aofoundation.org/orthopedic-trauma/adult-trauma/clavicle-fractures/further-reading/clinical-and-radiological-examination); Royal Children's Hospital, *Clavicle fractures* (https://www.rch.org.au/clinicalguide/guideline_index/fractures/clavicle_fractures_emergency_department/); ACR Appropriateness Criteria, *Acute Elbow and Forearm Pain* (https://acsearch.acr.org/ACPortal/TopicNarrative?topicId=335); ACR, *Practice Parameter for the Performance of Contrast Enema Examination in Adults* (https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=9); ACR–SPR–SSR, *Practice Parameter for the Performance of Radiography for Scoliosis in Children* (https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=44); Scoliosis Research Society, patient positioning guidance (https://www.srs.org/Education/Glossary).

Se añade regresión T167 para proteger técnica, indicaciones, contraindicaciones y límites por modalidad. Ledger: cinco UUID REVISADA_Y_CORREGIDA_T167. Estado global: **60/425** con segunda pasada semántica completa; **365/425** pendientes. CR **15/117**; NM **37/37**. Validación final independiente y aprobación clínica: **0/425**. La revisión documental no sustituye validación institucional.


## Tanda 168 — columna cervical, torácica y lumbar estática/dinámica (2026-12-25)

Se revisaron las cuatro secciones de cinco plantillas, manteniendo separadas las radiografías estáticas y las dinámicas.

- **Cervical estática** (a33d93bb-071f-4b6d-8eff-664c4a616cee): cobertura C1–C7/T1 y limitaciones; TC sin contraste como imagen inicial preferida en trauma adulto cuando NEXUS/CCR indican imagen; RM ante lesión neural/ligamentaria.
- **Cervical flexión-extensión** (de7e5593-4f8a-44be-bea3-e7235f9ff63d): no forzar movimiento, no realizar en sospecha de lesión aguda inestable; no es estudio rutinario del dolor cervical agudo y una excursión limitada no excluye lesión.
- **Torácica** (a181ce5d-6d27-41c5-8ed7-b95aba359fbf): selección según trauma de baja energía/osteoporosis, mielopatía, cáncer o infección; radiografía no indicada de rutina en dolor agudo no complicado; RM/TC según fractura, médula y banderas rojas.
- **Lumbar estática** (8abc3ff0-6958-4866-bcde-fccdd2f7c825): no indicar imagen rutinaria en dolor lumbar agudo no complicado; describir numeración, transición, fractura/listesis y límites de la radiografía para canal/raíces; RM urgente según cauda equina, infección o tumor.
- **Lumbar flexión-extensión** (d97107fd-91f2-4e13-9d90-ba9108ae9570): uso seleccionado, documentar esfuerzo y posición, mediciones reproducibles, no usar un umbral único universal ni recomendar cirugía automáticamente; reconocer que puede subestimar movilidad.

**Fuentes externas contrastadas:** ACR *Acute Spinal Trauma* (2024) https://acsearch.acr.org/docs/69359/Narrative/; ACR *Cervical Pain or Cervical Radiculopathy* https://acsearch.acr.org/docs/69426/Narrative/; ACR *Thoracic Back Pain* (2024) https://acsearch.acr.org/docs/3195158/Narrative; ACR *Low Back Pain* https://acsearch.acr.org/docs/69483/narrative/; NASS *Diagnosis and Treatment of Degenerative Lumbar Spondylolisthesis* https://www.spine.org/Portals/0/assets/downloads/researchclinicalcare/guidelines/spondylolisthesis.pdf; AAPM&R *Lumbar Spondylolisthesis* https://now.aapmr.org/lumbar-spondylolisthesis/; review *Management of symptomatic degenerative low-grade lumbar spondylolisthesis* https://pmc.ncbi.nlm.nih.gov/articles/PMC6335606/.

Se añade regresión T168 para proteger límites por indicación y modalidad. Ledger: cinco UUID REVISADA_Y_CORREGIDA_T168. Estado global: **65/425** con segunda pasada semántica completa; **360/425** pendientes. CR **20/117**; NM **37/37**. Validación final independiente y aprobación clínica: **0/425**. La revisión documental no sustituye validación institucional.


## Tanda 169 — columna lumbosacra, costillas, cráneo y cefalometrías (2026-12-25)

Se realizó segunda pasada semántica individual de las cuatro secciones de cinco plantillas CR. Se preservaron separadas las proyecciones cefalométricas lateral y PA y se ajustaron las recomendaciones para evitar sobreutilización de radiografía/TC.

- **Columna lumbosacra** (ee08946c-9d41-4c1e-a3ce-ffc64ddb46d8): se precisan cobertura real L4-S1/sacro proximal, numeración y vértebras transicionales. La numeración absoluta requiere contar desde C2 en imagen de columna completa cuando sea clínicamente importante; no se usan marcadores vasculares/renales aislados. Se explicita que la radiografía no es rutinaria en dolor lumbar agudo no complicado y que TC/RM dependen de trauma, fractura, cauda equina, tumor o infección.
- **Costillas** (b47e3489-0a69-4e42-8573-ea5677b91db5): se enfatiza que en trauma menor confinado la radiografía de tórax suele ser el estudio inicial; vistas costales pueden no cambiar manejo. La prioridad son neumotórax/hemotórax y otras lesiones intratorácicas visibles; una radiografía negativa no excluye fractura no desplazada. No se recomienda TC solo para contar fracturas aisladas.
- **Cráneo** (9afcc4d7-bf5c-43de-8301-e0bf47b0444b): la plantilla queda explícitamente restringida a indicaciones óseas focales seleccionadas. La radiografía no evalúa hemorragia ni parénquima y no es apropiada para decidir ni excluir lesión en trauma craneal; se remite a reglas clínicas y TC sin contraste cuando corresponda.
- **Cefalometría lateral** (a8d26dd9-61cb-4d75-8252-dca508094df5): se vincula a preguntas ortodóncicas concretas, como discrepancia sagital Clase II/III; se exige registrar calibración/posición y no reportar mediciones no trazadas. Se elimina cualquier inferencia de predicción de crecimiento futuro o repetición sin cambio clínico relevante.
- **Cefalometría PA** (64e71b27-0f8a-4c4b-bf8b-396440500975): se mantiene independiente de la lateral, limitada a asimetría/discrepancia transversal. Para asimetría facial, CBCT de baja dosis se considera cuando está justificada; PA puede ser alternativa si CBCT no está disponible. No se infiere relación sagital mediante SNA/SNB/ANB en PA.

**Fuentes externas contrastadas:** ACR *Low Back Pain* (https://acsearch.acr.org/docs/69483/narrative/); ACR *Rib Fractures* (https://acsearch.acr.org/docs/69450/Narrative/); ACR *Head Trauma* (https://acsearch.acr.org/docs/69481/Narrative); Benavides et al., ADA/AAOMR *Patient selection for dental radiography and cone-beam computed tomography: Clinical recommendations* (https://pmc.ncbi.nlm.nih.gov/articles/PMC13580382/); *Lumbosacral Transitional Vertebrae: Classification, Imaging Findings, and Clinical Relevance* (https://pmc.ncbi.nlm.nih.gov/articles/PMC7964015/).

Se añade prueba de regresión T169 para indicaciones, límites por modalidad, independencia de proyecciones cefalométricas, cuatro secciones, placeholders y sincronización de defaults. Ledger: cinco UUID marcados REVISADA_Y_CORREGIDA_T169. Estado global: **70/425** con segunda pasada semántica completa; **355/425** pendientes. CR **25/117**; NM **37/37**. Validación final independiente y aprobación clínica: **0/425**. La revisión documental no sustituye validación institucional.


## Tanda 170 — unión craneocervical, dedos y densitometría (2026-12-25)

Segunda pasada semántica individual de cuatro secciones en cinco plantillas CR:

- **Unión craneocervical** (c7bd9950-bda5-427f-ad91-cef39ef77c74): se acota la radiografía a preguntas óseas/alineación seleccionadas; no descarta lesión ligamentaria, medular ni patología de fosa posterior. No se fuerza flexión-extensión en trauma agudo. ACR recomienda TC cervical sin contraste en adultos con trauma y criterios NEXUS/CCR positivos; RM si sospecha lesión medular/ligamentaria.
- **Dedo(s)** (a182cdbf-0fc0-41f1-a5d0-ccb0fdfbb4be): se precisa identificación individual de dedo/lado, cobertura articular y descripción por falange. En trauma, radiografía de la región es el estudio inicial; ante imágenes negativas/equívocas y sospecha persistente, repetición en 10–14 días, TC o RM según contexto. Se explicita que la radiografía no excluye lesión tendinosa.
- **DXA central columna/cadera** (7477c241-938f-4ccc-a60b-dfbd0161036f): se ajustan criterios ISCD: T-score para mujeres posmenopáusicas y hombres ≥50; Z-score para mujeres premenopáusicas y hombres <50; osteoporosis densitométrica en grupos aplicables con T-score ≤−2,5 en columna PA L1-L4, cuello femoral o cadera total. Se precisan exclusiones vertebrales, ROI válidas, sitio más bajo y LSC/cross-calibration.
- **DXA con VFA/TBS** (52590944-9bc6-40a6-b499-b77085428f12): VFA solo cuando indicada y realizada, con evaluación visual/grado y vértebras no evaluables; la morfometría aislada no basta para diagnosticar fractura. TBS en adultos ≥40 años, dentro del rango BMI del fabricante, L1-L4 sin exclusiones; no reportar con artefacto estructural severo, no usarlo solo para tratamiento ni monitorizar cambios rutinarios.
- **QUS calcáneo** (f5833a4e-0039-466f-b9e6-8ca63e95fd91): se explicita que el calcáneo es el único sitio validado para uso clínico QUS en osteoporosis; los parámetros y umbrales son específicos del equipo. La DXA central de columna/cadera es preferida para decisiones terapéuticas; QUS no sustituye DXA ni sirve para seguimiento terapéutico.

**Fuentes externas:** ACR *Acute Spinal Trauma* (https://acsearch.acr.org/docs/69359/Narrative/); ACR *Acute Hand and Wrist Trauma* (https://acsearch.acr.org/docs/69418/Narrative); ISCD *Official Adult Positions 2023* (https://iscd.org/official-positions-2023/); ISCD *US Adult DXA Sample Report 2025* (https://iscd.org/wp-content/uploads/2025/03/US-ADULT-DXA-SAMPLE-REPORT-2025.pdf).

Se añade prueba de regresión T170 para límites por modalidad, criterios DXA/VFA/TBS/QUS, cuatro secciones, placeholders y sincronización de defaults. Ledger: cinco UUID REVISADA_Y_CORREGIDA_T170. Estado global esperado tras reconciliación: **75/425** con segunda pasada semántica completa; **350/425** pendientes. CR **30/117**; NM **37/37**. Validación final independiente y aprobación clínica: **0/425**.

## Tanda 171 — discografía, escápula, articulación esternoclavicular, esternón y tránsito gastroduodenal (2026-12-25)

Segunda pasada semántica individual de las cuatro secciones de cinco plantillas CR. Se ajustan indicaciones, límites de modalidad, parámetros técnicos y recomendaciones para no transformar hallazgos o procedimientos en decisiones terapéuticas automáticas.

- **Discografía Provocativa Lumbar** (11296449-734d-4be5-b33a-fa5492fa8fba): se documentan presión de apertura/gradiente, velocidad, volumen, respuesta concordante y discos control. La morfología Dallas modificada se menciona solo cuando existe TC posdiscografía. Se refuerzan selección estricta, falsos positivos, riesgo de discitis y ausencia de causalidad automática.
- **Radiografía de escápula** (51aab183-e30f-4e92-aedc-76bbac45ab32): se describen cuerpo, espina, acromion, coracoides, cuello y glenoides; se exige declarar límites de cobertura. TC para caracterizar patrón complejo/desplazamiento/extensión glenoidea y RM si la pregunta es de partes blandas.
- **Articulación esternoclavicular** (fffd6534-e808-4224-97a6-2cbfa3e0bfc5): se elimina la implicación de que la radiografía focal es estudio inicial rutinario de luxación aguda. El consenso multidisciplinario 2025 favorece TC frente a radiografía dirigida para sospecha de luxación; TC define desplazamiento posterior y mediastino, con contraste si se sospecha lesión vascular.
- **Esternón** (8072a324-1d28-4e55-a099-a5f87b2fbfaf): se explicita que radiografía negativa no excluye fractura ni lesión intratorácica; TC según trauma, sospecha persistente y evaluación de hematoma retroesternal/lesiones asociadas.
- **Tránsito gastroduodenal** (d24cb619-87f6-4480-993a-ef5ad16509f8): se separan segmentos realmente evaluados, recubrimiento y distensión; se documenta riesgo de aspiración y elección de contraste. Ante fuga/perforación se considera contraste hidrosoluble inicial; ante riesgo de aspiración se prefieren agentes no iónicos isoosmolares/de baja osmolaridad. Si estudio negativo/inconcluso con sospecha persistente, bario adicional puede aportar información según protocolo.

**Fuentes externas contrastadas:** ACR *Practice Parameter for the Performance of Esophagrams and Upper Gastrointestinal Examinations in Adults* (https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=46); ACR *Acute Shoulder Pain: 2024 Update* (https://www.sciencedirect.com/science/article/pii/S1546144025001218); consenso multidisciplinario *Optimizing Radiography Utilization* (https://pubs.rsna.org/doi/pdf/10.1148/radiol.252309); StatPearls *Lumbar Provocative Discography* (https://www.ncbi.nlm.nih.gov/books/NBK572119/); NASS *Diagnosis & Treatment of Low Back Pain* (https://www.spine.org/portals/0/assets/downloads/researchclinicalcare/guidelines/lowbackpain.pdf); *Provocative discography: Current status* (https://pmc.ncbi.nlm.nih.gov/articles/PMC3097593/).

Se añade prueba de regresión T171 para indicaciones, límites de modalidad, parámetros de discografía, selección de contraste, cuatro secciones, placeholders y sincronización de defaults. Ledger: cinco UUID marcados REVISADA_Y_CORREGIDA_T171. Estado global reconciliado: **80/425** con segunda pasada semántica completa; **345/425** pendientes. CR **35/117**; NM **37/37**. Validación final independiente y aprobación clínica: **0/425**. La revisión documental no sustituye validación institucional.

## Tanda 172 — esofagogramas, escaneograma, mastoides y fémur (2026-12-25)

Segunda pasada semántica de las cuatro secciones de cinco plantillas CR, con correcciones en técnica, límites de modalidad y recomendaciones:

- **Esofagograma de Contraste Único** (3948e695-fc22-4144-966f-b59887220691): se especifican evaluación de todo el esófago y unión GE, motilidad en prono/RAO según condición y riesgo, selección de contraste ante fuga/aspiración y distinción con MBS. Se indica detener/considerar terminar ante aspiración importante.
- **Esofagograma Bifásico (Doble Contraste)** (eeed4092-ac2f-4927-b951-33daf66dbb1b): se separan fase de columna/motilidad y fase de recubrimiento mucoso; se documenta cooperación, distensión y segmentos no recubiertos. Se evita efervescente ante sospecha de fuga o contexto posoperatorio/traumático reciente sin decisión específica.
- **Radiografía de Extremidad para Longitud (Escaneograma)** (a201d5f4-bf87-4ab1-ad4e-a75e99519675): se diferencia teleorradiografía AP de pie (longitud y alineación mecánica) de scanogram segmentario (longitud sin evaluación completa del eje). Se registran puntos anatómicos, método, calibración, contracturas y deformidad.
- **Radiografía de Mastoides (Proyecciones Dirigidas)** (2c6e5d2c-a0ed-45fe-99b7-fe5ae6a61ca9): se explicita que radiografía simple no es apropiada para excluir enfermedad complicada, colesteatoma o erosión. TC temporal sin contraste para hueso; RM con difusión para colesteatoma/partes blandas y extensión.
- **Radiografía de Fémur (AP y Lateral)** (bfc2a448-d60b-466f-b526-6bc94946f525): se exige cobertura de cadera y rodilla o declarar límites; se precisan proyecciones ortogonales, extensión y selección de TC/RM ante sospecha persistente de fractura oculta o patrón complejo.

**Fuentes externas contrastadas:** ACR *Practice Parameter for the Performance of Esophagrams and Upper Gastrointestinal Examinations in Adults* (https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=46); ACR *Appropriateness Criteria: Dysphagia* (https://acsearch.acr.org/docs/69471/Narrative); POSNA *Leg Length Discrepancy* (https://posna.org/physician-education/study-guide/leg-length-discrepancy-(lld)); revisión sistemática de métodos diagnósticos de LLD (https://pmc.ncbi.nlm.nih.gov/articles/PMC8687568/); ACR *Inflammatory Ear Disease 2024* (https://acsearch.org/list/TopicNarrativePdf?topicId=338); ACR–SPR–SSR *Practice Parameter for Radiography of the Extremities* (https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=12); ACR *Major Blunt Trauma: Update 2025* (https://www.jacr.org/article/S1546-1440(26)00057-8/pdf).

Se añade prueba de regresión T172 para distinción de protocolos esofágicos, medición LLD, límites de radiografía mastoidea, cobertura femoral y sincronización de las cuatro secciones/defaults. Ledger: cinco UUID marcados REVISADA_Y_CORREGIDA_T172. Estado global esperado tras reconciliación: **85/425** con segunda pasada semántica completa; **340/425** pendientes. CR **40/117**; NM **37/37**. Validación final independiente y aprobación clínica: **0/425**. La revisión documental no sustituye validación institucional.

## Tanda 173 — fistulografía/sinografía, sialografía, HSG y radiografías de hombro (2026-12-25)

Segunda pasada semántica individual de las cuatro secciones de cinco plantillas CR:

- **Fistulografía / Sinografía** (06c3d27d-87a5-45ad-a4e9-ac47e37c0f70): se diferencia comunicación demostrada frente a trayecto ciego, se refuerzan canulación/inyección suave y límites por edema, detritos o sepsis. Se distingue el uso en fístula enterocutánea del papel de RM/TC en enfermedad perianal compleja.
- **Sialografía** (27ad66c1-05cb-4697-98a7-6f28286da1ce): se acota a enfermedad ductal crónica seleccionada, con canulación e inyección lenta; se explicita contraindicación en sialadenitis aguda y se evitan inferencias de Sjögren o malignidad. Se destacan US como evaluación inicial y MR-sialografía/TC según pregunta.
- **Histerosalpingografía** (2bd7920e-6fa6-41a0-875e-12eeae8a3793): se precisa ventana folicular temprana (habitualmente días 7–11), exclusión de embarazo, infección pélvica/sangrado activo, inyección a baja presión e interrupción ante intravasación. Se aclara que falta de derrame no siempre distingue obstrucción proximal de espasmo.
- **Radiografía acromioclavicular** (b02eeb2d-7d3f-4b7c-ad83-6aaf43389064): se especifica Zanca con angulación cefálica 10–15°, vistas axiales/Alexander para desplazamiento posterior/horizontal y uso no rutinario de estrés/carga; Rockwood solo si las vistas permiten clasificar.
- **Radiografía de hombro** (fba69f10-3f15-4a06-820d-fe12433d3819): se exigen dos proyecciones ortogonales adecuadas; Y/axilar/Velpeau según tolerancia para valorar alineación, sin forzar abducción. Se ajusta la selección de TC/RM/US ante fractura oculta o lesión de partes blandas.

**Fuentes externas contrastadas:** ACR *Appropriateness Criteria: Gastrointestinal Fistulas* (https://www.sciencedirect.com/science/article/pii/S1546144026005661); ACR *Appropriateness Criteria: Anorectal Disease* (https://acsearch.acr.org/docs/3102384/Narrative/); RadiologyInfo *Fistulogram/Sinogram* (https://www.radiologyinfo.org/en/info/fistulogram-sinogram); ESR *Core Knowledge: Head and Neck Imaging* (https://www.myesr.org/app/uploads/2025/05/ESR_Modern_eBook_10.pdf); revisión *Pictorial essay: Salivary gland imaging* (https://pmc.ncbi.nlm.nih.gov/articles/PMC3698896/); ACR *Practice Parameter for Hysterosalpingography* (https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=139); ACR *Acute Shoulder Pain: 2024 Update* (https://acsearch.acr.org/docs/69433/narrative/); revisión de lesión AC (https://pmc.ncbi.nlm.nih.gov/articles/PMC9940602/).

Se añade prueba de regresión T173 para límites de fístula/seno, contraindicación de sialografía, seguridad/interpretación HSG y proyecciones de hombro/AC, cuatro secciones y sincronización de defaults. Ledger: cinco UUID marcados REVISADA_Y_CORREGIDA_T173. Estado global esperado: **90/425** con segunda pasada semántica completa; **335/425** pendientes. CR **45/117**; NM **37/37**. Validación final independiente y aprobación clínica: **0/425**. La revisión documental no sustituye validación institucional.

## Tanda 174 — húmero, biopsia percutánea, drenaje, TIPS y vertebroplastia (2026-12-25)

Segunda pasada semántica de las cuatro secciones de cinco plantillas CR:

- **Radiografía de brazo/húmero** (cce02fb9-1044-40f5-97e3-52ecfeb0aa98): se especifican vistas AP y lateral ortogonales, cobertura de hombro y codo en ambas cuando sea posible y documentación explícita de articulaciones excluidas. TC/RM se condicionan a la pregunta clínica.
- **Biopsia percutánea genérica** (3df016d0-2f95-467b-96e7-73f30cf54f79): se amplía planificación del trayecto, valoración individual del riesgo hemorrágico/antitrombótico, trazabilidad y medio de transporte de muestras, control específico de complicaciones y concordancia radiológico-patológica. Se evita imponer un umbral de INR/plaquetas único a biopsias de órganos y vías distintas.
- **Drenaje percutáneo** (a8c9523a-1dc2-46f5-8786-a520052a4c25): se documentan ventana segura, tipo y posición del catéter, muestras, abscesograma solo cuando se realiza y cuidados/retirada según respuesta y protocolo; se evita un umbral universal de débito o plazo de retirada.
- **Creación de TIPS** (55956787-9dea-43f5-b29f-2cf33663a1af): se detallan sitios de medición del gradiente (porta principal y VCI a nivel de salida del shunt), mediciones tras dilatación/embolización y factores de confusión por anestesia/hemodinámica. Se documenta una diferencia relevante entre guías: EASL 2025 propone Doppler a 4–6 semanas y luego cada 6 meses; las recomendaciones norteamericanas 2022 indican que la imagen prealta no es rutinaria para la mayoría con stent cubierto. Se deja el calendario individualizado, sin tratar velocidad Doppler aislada como indicación automática de revisión.
- **Vertebroplastia** (14bfec3a-c0c6-4265-b878-571b09ca8784): se añaden correlación preprocedimiento, estabilidad/retropulsión, monitorización fluoroscópica del cemento y registro de fugas extraóseas, con interrupción ante fuga relevante. El éxito se vincula a dolor/función y no solo a altura vertebral.

**Fuentes externas contrastadas:** ACR *Appropriateness Criteria: Acute Shoulder Pain* (https://acsearch.acr.org/docs/69433/narrative/); NHS upper-extremity plain-film protocol (https://imaging.heartofengland.nhs.uk/wp-content/uploads/2020/05/984-primary-care-plain-image-protocols-USE.pdf); CIRSE *Guidelines on Percutaneous Needle Biopsy* (https://www.ssvir.ch/app/uploads/2018/09/Percutaneous-Needle-Biopsy.pdf); CIRSE *Clinical Practice Manual* (https://pmc.ncbi.nlm.nih.gov/articles/PMC8382634/); SIR consensus periprocedural bleeding-risk recommendations (https://geiselmed.dartmouth.edu/radiology/wp-content/uploads/sites/47/2021/07/SIR-Consensus-Guidelines-Periprocedural-Management-of-Thrombotic-and-Bleeding-Risk-Part-II-Recommendations.pdf); ACR–SIR–SPR *Practice Parameter for Image-Guided Drainage/Aspiration* (https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=2&ReleaseId=2); SIR *Quality Improvement Standards for Image-Guided Percutaneous Drainage* (https://www.sciencedirect.com/science/article/abs/pii/S1051044319310139); EASL *Clinical Practice Guidelines on TIPS* (https://www.journal-of-hepatology.eu/article/S0168-8278%2825%2900066-2/fulltext); North American TIPS recommendations (https://pmc.ncbi.nlm.nih.gov/articles/PMC8760361/); Baveno VII (https://pmc.ncbi.nlm.nih.gov/articles/PMC11090185/); ACR–ASNR–ASSR–SIR–SNIS *Practice Parameter for Vertebral Augmentation* (https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=161); RadiologyInfo *Vertebroplasty & Kyphoplasty* (https://www.radiologyinfo.org/en/info/vertebro).

Se añade test de regresión T174 para cobertura de húmero, variabilidad de riesgo en biopsia, registro de drenaje, gradiente/vigilancia TIPS y fuga de cemento; también valida las cuatro secciones y la sincronización de defaults. Ledger: cinco UUID marcados REVISADA_Y_CORREGIDA_T174. Estado global tras reconciliación: **95/425** con segunda pasada semántica completa; **330/425** pendientes. CR **50/117**; NM **37/37**. Validación final independiente y aprobación clínica: **0/425**. La revisión documental no sustituye validación institucional.


## Tanda 175 — tránsito intestinal, mandíbula, mano, muñeca y mielografía cervical (2026-12-25)

Segunda pasada semántica de las cuatro secciones de cinco plantillas CR:

- **Tránsito del intestino delgado** (6c457c6c-d2ec-44d6-9cbf-a6224573e839): se especifican scout cuando indicado, administración oral, imágenes seriadas con hora individual, adaptación de intervalos a tránsito/condición, fluoroscopia intermitente, rotación/compresión e inclusión del íleon terminal. Se exige registrar llegada al colon y tiempo real; el desafío de contraste por obstrucción queda diferenciado y sin umbral temporal universal. Se limita el papel del tránsito convencional frente a enterografía para enfermedad mural/extramural.
- **Radiografía de mandíbula** (fdb6d6da-f951-4a1c-a931-9ffb0de3de5a): se documentan solo proyecciones realmente adquiridas y cobertura. Se evalúan todos los segmentos mandibulares, desplazamiento, conminución y relación dentoalveolar sin inferir normalidad de ATM/dientes no evaluados. Se deja claro que TC maxilofacial sin contraste suele ser más completa en trauma complejo, condilar o con maloclusión; panorámica/radiografía tienen un papel más limitado en trauma aislado.
- **Radiografía de mano** (42744721-14fd-4c0b-bb54-d1f8246eaa91): se precisan los huesos y articulaciones de mano, sin atribuir cobertura diagnóstica de carpo o muñeca. Se incorpora derivación a serie específica de muñeca y opciones ante sospecha persistente de fractura oculta (RM, TC o control radiográfico 10–14 días según escenario).
- **Radiografía de muñeca** (3f3c1ff2-3ae4-4825-99ff-831c71d2ea94): se explicitan alineación carpiana, arcos de Gilula, intervalo escafolunar y articulación radiocubital distal, con vistas de escafoides solo cuando realizadas. Se evita excluir fractura oculta/lesión ligamentaria por radiografía negativa y se describen alternativas de RM/TC/control.
- **Mielografía cervical** (ecc301a3-d6b9-451b-b0f0-46c83411ea1d): se amplía la revisión preprocedimiento de RM/TC y riesgos anatómicos, la documentación de acceso lumbar con ascenso frente a punción C1–C2, uso exclusivo de contraste yodado no iónico aprobado para vía intratecal y separación de fluoroscopia/TC-mielografía. Se incluyen antecedentes de convulsión/reacción, medicación y coagulación; la gestión de antitrombóticos queda individualizada con el prescriptor y guías vigentes, sin intervalos universales. Se añade registro de vigilancia y eventos adversos.

**Fuentes externas contrastadas:** ACR–SPR *Practice Parameter for the Performance of a Contrast Small Bowel Examination* (https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=15&ReleaseId=2); ACR *Crohn Disease* (https://acsearch.acr.org/docs/69470/Narrative/); ACR *Suspected Small-Bowel Obstruction* (https://acsearch.acr.org/docs/69476/Narrative/); ACR *Imaging of Facial Trauma Following Primary Survey* (https://acsearch.acr.org/docs/3179912/Narrative/); AAOMR/AAOP *Recommendations for Imaging of the Temporomandibular Joint* (https://pmc.ncbi.nlm.nih.gov/articles/PMC12539345/); ACR *Acute Hand and Wrist Trauma* (https://acsearch.acr.org/docs/69418/Narrative/); ACR–ASNR–SPR *Practice Parameter for the Performance of Myelography and Cisternography* (https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=64&ReleaseId=2); RadiologyInfo *Myelography* (https://www.radiologyinfo.org/en/info/myelography).

Se añade prueba de regresión T175 para los límites de tránsito intestinal, modalidad de imagen mandibular, separación mano/muñeca, fractura oculta, vía/seguridad de mielografía y sincronización de defaults. Ledger: cinco UUID marcados REVISADA_Y_CORREGIDA_T175. Estado global esperado: **100/425** con segunda pasada semántica completa; **325/425** pendientes. CR **55/117**; NM **37/37**. Validación final independiente y aprobación clínica: **0/425**. La revisión documental no sustituye validación institucional.


## Tanda 176 — pelvis, pie, rodilla, rótula y sacro/cóccix (2026-12-25)

Segunda pasada semántica de las cuatro secciones de cinco plantillas CR:

- **Radiografía de pelvis AP** (26fda4b0-73b4-45be-a0f7-ab87847abe5c): se especifica cobertura real del anillo y de ambas caderas, con descripción separada. La AP aislada no excluye fractura oculta. ACR Acute Hip Pain 2024 respalda radiografía inicial y RM/TC sin contraste cuando persiste sospecha tras radiografías negativas; en trauma pélvico de alta energía se explicita necesidad de TC para caracterización.
- **Radiografía de pie** (fe22a51e-7ad6-4e52-a79f-55f0b8df9410): se detalla el complejo de Lisfranc, alineación tarsometatarsiana, intervalo 1.º–2.º metatarsianos y limitación de vistas sin carga. ACR considera radiografía en carga apropiada cuando está indicada y es tolerable; con sospecha de Lisfranc/tendón/fractura oculta y radiografías normales o equívocas, TC o RM sin contraste son apropiadas. Se evita forzar apoyo.
- **Radiografía de rodilla** (8f2c1810-1204-47c2-a6c6-44ee74b31515): se distingue AP/lateral de vistas de carga, Rosenberg y túnel; la axial patelofemoral queda separada en la plantilla de rótula. Se limita la inferencia de meniscos/ligamentos/cartílago con radiografía y se vincula RM/TC a la pregunta clínica. ACR Chronic Knee Pain 2026 respalda radiografía como imagen inicial y RM/TC selectiva para maltracking y lesiones sospechadas.
- **Radiografía de rótula/patela** (49b9074c-ab38-4b96-ae88-4c2a2e711aaa): se documentan lateral verdadera, axial y flexión realmente lograda, con prohibición de forzar flexión en trauma agudo/dolor intenso. Se separa TC para caracterización ósea de RM para cartílago, lesión osteocondral y estabilizadores. La revisión reciente de imagen patelar describe AP, lateral y axial, incluyendo Merchant/Laurin.
- **Radiografía de sacro y cóccix** (be64a7d7-ffb2-4f56-96e3-657be8d880e1): se evita sobreinterpretar articulaciones sacroilíacas no incluidas y se explicita que la radiografía focal no descarta fractura sacra oculta, infección o neoplasia. El consenso RSNA/SABR indica TC en trauma de alta energía, RM para sospecha de fractura sacra de baja energía/microtrauma y neoplasia/infección, y reserva evaluación dinámica para coccigodinia persistente seleccionada; radiografía en dolor agudo de baja energía suele no cambiar el manejo inicial.

**Fuentes externas contrastadas:** ACR *Acute Hip Pain* 2024 (https://acsearch.acr.org/docs/3082587/Narrative/); ACR *Acute Trauma to the Foot* (https://acsearch.acr.org/docs/70546/Narrative/); ACR *Chronic Knee Pain* 2026 (https://acsearch.acr.org/docs/69432/Narrative/); Zandee van Rilland et al., consenso multidisciplinario *Optimizing Radiography Utilization* (Radiology/RSNA, DOI 10.1148/radiol.252309); *Optimizing patellar imaging: What every radiologist should know* (https://www.sciencedirect.com/science/article/pii/S0899707125000683).

Se añade prueba de regresión T176 para indicaciones y límites de pelvis, Lisfranc/carga, separación rodilla-rótula, proyecciones patelofemorales y límites de radiografía sacrococcígea. Ledger: cinco UUID marcados REVISADA_Y_CORREGIDA_T176. Estado global esperado: **105/425** con segunda pasada semántica completa; **320/425** pendientes. CR **60/117**; NM **37/37**. Validación independiente final y aprobación clínica: **0/425**. Esta revisión documental no sustituye validación institucional.


## Tanda 177 — senos paranasales, tibia-peroné, tobillo, KUB y tórax AP portátil (2026-12-25)

Segunda pasada semántica de las cuatro secciones de cinco plantillas CR:

- **Senos paranasales** (05ba1048-5658-45e2-8b16-df131477edbd): se limita la plantilla a situaciones excepcionales; ACR considera la radiografía no apropiada en rinosinusitis aguda no complicada y enfermedad crónica. Se evita atribuir etiología viral/bacteriana a opacificación o nivel hidroaéreo; TC/RM se elige según complicación, masa o planificación.
- **Tibia-peroné** (4bfd7516-2234-44c0-b59b-5cf63b2eb780): se exige visualización de toda la longitud ósea y rodilla/tobillo, con imágenes adicionales si no caben en una exposición. Se explicita búsqueda de fractura proximal de peroné ante lesión sindesmótica/mortaja (Maisonneuve) y que articulaciones fuera del campo no se consideran normales.
- **Tobillo** (5ca1e76b-86a2-40a0-b1b8-ab856a4dd474): se precisa adquisición real AP/mortaja/lateral, rotación y carga tolerada; criterios de Ottawa solo en población/escenario validados. Se delimitan medidas de mortaja/sindesmosis, se prohíbe inferir integridad ligamentaria y se orienta TC/RM/vistas de estrés y pierna completa según sospecha.
- **KUB** (ae073379-7025-4faa-8b12-c95ff93033bc): se documentan cobertura y visibilidad real de riñones/trayectos/vejiga, radiopacidad, tamaño y comparación basal. Se advierte que KUB negativa no excluye litiasis; se reserva sobre todo para seguimiento de cálculo conocido radiopaco y se diferencia de la imagen inicial de cólico renal.
- **Tórax AP portátil** (9e0714ba-02d0-41e6-a860-31f881e089d9): se amplía control técnico (posición, rotación, inspiración, penetración, colimación y artefactos), magnificación AP y limitaciones supinas de pleura/volumen pulmonar. Se especifica trayecto/extremo de dispositivos y cautela ante neumotórax/derrame pequeños.

**Fuentes externas contrastadas:** ACR *Sinonasal Disease* (https://acsearch.acr.org/docs/69502/Narrative/); AAO-HNS *Clinical Practice Guideline: Adult Sinusitis Update* (https://aao-hnsfjournals.onlinelibrary.wiley.com/doi/10.1002/ohn.1344); ACR *Acute Trauma to the Ankle* (https://acsearch.acr.org/docs/69436/Narrative/); Ottawa Ankle Rules / International Ankle Consortium (https://bjsm.bmj.com/content/52/20/1304); revisión de lesión sindesmótica y fractura de Maisonneuve (https://pmc.ncbi.nlm.nih.gov/articles/PMC5644422/); ACR *Acute Onset Flank Pain—Suspicion of Stone Disease* (https://acsearch.acr.org/docs/69362/narrative/); EAU *Urolithiasis Guidelines* (https://uroweb.org/guidelines/urolithiasis/chapter/guidelines); ACR–SPR–STR *Portable Chest Radiography Practice Parameter* (https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=149&ReleaseId=2); ERS *Lung imaging methods: indications, strengths and limitations* (https://pmc.ncbi.nlm.nih.gov/articles/PMC11444493/); RSNA *Portable Chest Radiography: Must-Know Findings and Mimics* (https://pubs.rsna.org/doi/10.1148/rg.220132).

Se añade test de regresión T177 para indicación restringida de senos, cobertura de tibia-peroné/Maisonneuve, vistas y límites de tobillo, sensibilidad/uso de KUB y limitaciones de tórax AP portátil; se valida estructura y sincronización de defaults. Ledger: cinco UUID marcados REVISADA_Y_CORREGIDA_T177. Estado global: **110/425** con segunda pasada semántica completa; **315/425** pendientes. CR **65/117**; NM **37/37**. Validación final independiente y aprobación clínica: **0/425**. La revisión documental no sustituye validación institucional.


## Tanda 178 — tórax PA/lateral, apical lordótica, decúbito lateral, inspiración/espiración y telecardiograma PA (2026-12-25)

Segunda pasada semántica de las cuatro secciones de cinco plantillas CR:

- **Tórax PA y lateral** (2b560cb1-85b7-4580-b894-191384164a6b): se detallan criterios de calidad y anatomía visible en ambas proyecciones; la relación cardiotorácica solo se interpreta en PA erecta bien inspirada y sin rotación. Se evita inferir movilidad diafragmática en imagen estática.
- **Tórax apical lordótica** (ea6ea632-1406-486a-ae9d-b292b58cc07c): se acota a evaluación complementaria de vértices, con clavículas proyectadas por encima de ápices. No sustituye PA/lateral ni se utiliza para valorar bases, mediastino o tamaño cardíaco; TC si persiste opacidad sospechosa.
- **Tórax decúbito lateral** (ec099914-9c89-447a-bb51-4f499929b29c): se corrige la lateralidad funcional: lado afectado abajo para demostrar líquido libre y arriba para buscar neumotórax. Se exige marcador/posición/tiempo y se reconoce que una vista negativa no excluye derrame pequeño/loculado ni neumotórax pequeño; ecografía pleural preferida para cuantificar derrame.
- **Tórax inspiratorio/espiratorio** (bb1b5ed7-d103-4ee8-a995-f0cf0e1c4710): se restringe a sospecha seleccionada de cuerpo extraño/obstrucción y atrapamiento aéreo; se comparan volúmenes y lucidez, y se advierte que la radiografía normal no excluye aspiración de cuerpo extraño radiolúcido. No se usa espiración para excluir neumotórax.
- **Telecardiograma PA** (df77c044-5298-45ed-9732-81caec94c448): se registra PA erecta a distancia larga conforme al protocolo del equipo; se limita índice cardiotorácico a técnica adecuada y se prohíbe inferir función cardíaca. La vista lateral no se presupone.

**Fuentes externas contrastadas:** ACR *Acute Respiratory Illness in Immunocompetent Patients* (https://acsearch.acr.org/docs/69446/narrative/); Royal College of Radiologists *Adapted Anatomical Image Criteria for PA Chest Radiography* (https://www.rcr.ac.uk/career-development/audit-quality-improvement/auditlive-radiology-templates/adapted-anatomical-image-criteria-for-pa-chest-radiography/); RSNA *Imaging the Chest* (https://pmc.ncbi.nlm.nih.gov/articles/PMC8139021/); NCBI *Chest Roentgenography for Pulmonary Evaluation* (https://www.ncbi.nlm.nih.gov/books/NBK370/); RCH *Foreign body inhalation* (https://www.rch.org.au/clinicalguide/guideline_index/Foreign_body_inhaled.aspx); ICS/NCCP *Pleural Effusion Guidelines* (https://pmc.ncbi.nlm.nih.gov/articles/PMC11093145/); AAFP *Pleural Effusion: Diagnostic Approach in Adults* (https://www.aafp.org/afp/2023/1100/pleural-effusion).

Se añade test de regresión T178 para criterios de PA/lateral, alcance de vista apical, orientación de decúbito, limitaciones de vistas inspiratoria/espiratoria y telecardiograma PA; se valida estructura y sincronización de defaults. Ledger: cinco UUID marcados REVISADA_Y_CORREGIDA_T178. Estado global: **115/425** con segunda pasada semántica completa; **310/425** pendientes. CR **70/117**; NM **37/37**. Validación final independiente y aprobación clínica: **0/425**. La revisión documental no sustituye validación institucional.


## Tanda 179 — uretrografía retrógrada, IVU, DICC, faloarteriografía y angiografía cerebral DSA (2026-12-25)

Segunda pasada semántica de las cuatro secciones de cinco plantillas CR:

- **Uretrografía retrógrada** (0bb8b701-3cc2-430c-adc8-7a610597c40c): cotejada con EAU/AUA urotrauma. Se detalla proyección oblicua y angulación del haz, volumen adulto orientativo bajo protocolo, contraindicación de instrumentación uretral ciega antes de estudio cuando hay sospecha traumática, estabilidad hemodinámica y límites para diferenciar lesión parcial/completa. Se separa de VCUG y se aclara evaluación endoscópica femenina.
- **Urografía intravenosa** (44a5107c-974f-4abb-8f2e-9c8a3e0ef6c7): cotejada con ACR–SAR Excretory Urography y ACR Hematuria. Se declara reemplazo casi completo por TC-urografía/uro-RM; se preservan usos excepcionales (obstrucción, anatomía, seguimiento selectivo) y se impide usar IVU como primera línea rutinaria en hematuria o trauma renal. Se incorporan riesgos/precauciones de contraste y límites para masas parenquimatosas y función renal cuantitativa.
- **DICC combinado** (de928483-be4b-4be0-a667-39589f5b3306): cotejado con EAU 2026 y AUA ED. Se separan variables funcionales y anatomía venosa, se registra respuesta farmacológica y calibración, se declara uso infrecuente y se evita diagnosticar fuga venosa por un valor aislado o recomendar ligadura venosa (no recomendada por resultados duraderos pobres).
- **Faloarteriografía selectiva** (2e8635f3-37d3-4166-ab8d-a64e3cf4e83e): cotejada con EAU ED/AUA ED. Se limita a casos seleccionados considerados para revascularización, habitualmente pacientes jóvenes con trauma pélvico/perineal e insuficiencia arterial confirmada; no se permite inferir disfunción veno-oclusiva.
- **Angiografía cerebral DSA** (6855cd08-4a75-41f1-a7c8-ded0cf9c2164): cotejada con estándares SNIS 2026. Se amplía documentación de indicación, acceso, vasos realmente cateterizados, fases, sistema biplano cuando disponible, DSA/3D, contraste, radiación, operador acreditado, lavado del catéter, variantes, territorios no estudiados y comunicación de hallazgos/complicaciones; no asumir estudio completo si parcial.

**Fuentes externas contrastadas:** EAU *Urological Trauma* (https://uroweb.org/guidelines/urological-trauma/chapter/urogenital-trauma-guidelines); AUA *Urotrauma Guideline* (https://www.auajournals.org/doi/abs/10.1016/j.juro.2014.05.004); ACR–SAR *Practice Parameter for Excretory Urography* (https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=105&ReleaseId=2); ACR *Hematuria* (https://acsearch.acr.org/docs/69490/narrative); EAU *Management of Erectile Dysfunction* (https://uroweb.org/guidelines/S3xua1-and-reproductive-health/chapter/management-of-erectile-dysfunction); AUA *Erectile Dysfunction Guideline* (https://www.auanet.org/Documents/Guidelines/PDF/ED%20Website%20Final.pdf); SNIS *Diagnostic cerebral angiography: Standards and Guidelines Committee report* (https://jnis.bmj.com/content/early/2026/04/30/jnis-2026-024980).

Se añade test de regresión T179 para RUG/VCUG y trauma uretral, obsolescencia relativa/uso selectivo de IVU, uso infrecuente y límites del DICC, indicación restringida de faloarteriografía y documentación de DSA cerebral. Ledger: cinco UUID marcados REVISADA_Y_CORREGIDA_T179. Estado global: **120/425** con segunda pasada semántica completa; **305/425** pendientes. CR **75/117**; NM **37/37**. Validación final independiente y aprobación clínica: **0/425**. La revisión documental no sustituye validación institucional.


## Tanda 180 — angiografía carotídea, arteriografía espinal/pulmonar, dacriocistografía y órbitas (2026-12-25)

Segunda pasada semántica de las cuatro secciones de cinco plantillas CR:

- **Angiografía selectiva de carótidas** (547ab5f3-0ed2-4ce9-9042-d946199d6c5b): cotejada con el parámetro ACR–ASNR–SIR–SNIS. Se exige consignar vasos selectivamente cateterizados, lateralidad, segmentos cervicales/intracraneales, fases y territorios no estudiados. Se incorpora cuantificación NASCET cuando aplicable y cautela con near-occlusion. Se aclara que CTA/MRA/US suelen preceder a la angiografía invasiva y que esta no es cribado inicial rutinario.
- **Arteriografía espinal/medular** (acf53a02-3acf-4186-a457-a3be38a69fdf): se refuerza el registro bilateral y craneocaudal de pedículos relevantes (cervicales, intercostales, lumbares y pélvicos/sacros según indicación), inyecciones selectivas, calidad y fases arterial/venosa. La literatura documenta falsos negativos por niveles omitidos, inyecciones no selectivas o interpretación incompleta; la fase venosa aparentemente normal no basta para excluir malformación ni terminar automáticamente el estudio. Se mantiene la individualización de cobertura y el control de dosis/contraste.
- **Arteriografía pulmonar por catéter** (028937ff-6ec8-464c-b18f-309450c1673b): se delimita a caracterización anatómica seleccionada, especialmente CTEPH y planificación de endarterectomía/BPA. Se separan presiones y gasto medidos por cateterismo derecho de hallazgos angiográficos. Para TEP agudo inicial se orienta a CTPA o V/Q según contexto; V/Q es prueba de cribado de CTEPH y la angiografía invasiva se integra en centros expertos.
- **Dacriocistografía** (35c73634-6bdb-4203-b87f-a0635e08601b): se diferencian fluoroscopia/DS y CT-DCG; la inyección intraluminal define anatomía, pero no representa por sí sola la función fisiológica de la bomba lagrimal. Se documentan canulación, volumen, reflujo, nivel de obstrucción y tiempo observado sin umbral universal; se añaden precauciones para inflamación aguda y elección de CT/RM ante masa/anatomía compleja.
- **Radiografía de órbitas** (3afb4410-b56b-46f2-be18-1ef847c58486): se limita a cribado seleccionado de material metálico radiopaco previo a RM cuando el protocolo lo contempla. CT de órbitas sin contraste es preferida en trauma; la placa simple puede omitir madera/plástico y no caracteriza tejidos blandos. Un resultado negativo no elimina el riesgo si persiste historia de alto riesgo de fragmento ferromagnético.

**Fuentes externas contrastadas:** ACR–ASNR–SIR–SNIS *Practice Parameter for Diagnostic Cervicocerebral Catheter Angiography in Adults* (https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=167&ReleaseId=2); ACR/ASNR *Cervicocerebral Catheter Angiography Practice Parameter* (https://www.asnr.org/wp-content/uploads/2019/06/CervicoCerebralCathAngio.pdf); IAC *Carotid Stenting Standards* (https://intersocietal.org/wp-content/uploads/2023/07/IACCarotidStentingStandards2022B.pdf); *Spinal Angiogram: A Treacherous Criterion Standard* (https://pmc.ncbi.nlm.nih.gov/articles/PMC7655303/); *Analysis of 30 Spinal Angiograms Falsely Reported as Normal* (https://pmc.ncbi.nlm.nih.gov/articles/PMC7963703/); ISHLT CTEPH consensus (https://www.ishlt.org/docs/default-source/standards-guidelines/2021_consensusdocument_ishlt_ctephmanagement.pdf); Canadian Thoracic Society CTEPH guideline (https://cts-sct.ca/wp-content/uploads/2020/11/Diagnosis-of-chronic-thromboembolic-pulmonary-hypertension_A-CTS-clinical-practice-guideline-update.pdf); *Dacryocystography: From theory to current practice* (https://pubmed.ncbi.nlm.nih.gov/30954539/); ICRI Head and Neck Imaging Guidelines (https://icri.iria.org.in/wp-content/uploads/2022/03/ICRI_HEAD_AND_NECK_IMAGING_GUIDELINES_2020.pdf); AAO *Management of Intraorbital Foreign Bodies* (https://www.aao.org/eyenet/article/management-of-intraorbital-foreign-bodies); NCBI *Imaging of Ocular Trauma* (https://www.ncbi.nlm.nih.gov/sites/books/NBK572102/).

Se añade prueba de regresión T180 para NASCET/near-occlusion y cobertura carotídea, cobertura/fases de DSA espinal, CTEPH frente a TEP agudo, límites de dacriocistografía y uso restringido de radiografía orbitaria. Ledger: cinco UUID marcados REVISADA_Y_CORREGIDA_T180. Estado global: **125/425** con segunda pasada semántica completa; **300/425** pendientes. CR **80/117**; DX **5/5**, NM **37/37**, PT **3/3**. Validación independiente final y aprobación clínica: **0/425**. La revisión documental no sustituye validación institucional.


## Tanda 181 — artrografía de hombro, cadera, rodilla, tobillo y muñeca (2026-12-25)

Segunda pasada semántica de las cuatro secciones de cinco plantillas CR:

- **Artrografía de hombro** (c5a1f9e2-6b37-4d18-9a42-0e71b6c3d801): la SSR respalda uso selectivo de artro-RM para inestabilidad, labrum recurrente/posoperatorio y casos discordantes; RM convencional es alternativa. Se elimina la impresión de que toda inyección implica artro-RM/TC, se documentan contraste, guía, abordaje y distensión reales, se limita ABER/manipulación provocativa y se advierte que artrografía convencional no excluye desgarro parcial del manguito.
- **Artrografía de cadera** (c5a1f9e2-6b37-4d18-9a42-0e71b6c3d802): radiografía inicial y selección de artro-RM frente a RM convencional según sospecha labral/FAI, campo magnético y contexto. Se limita la utilidad con artrosis moderada-avanzada y se impide inferir CAM/pincer sin imágenes y mediciones apropiadas.
- **Artrografía de rodilla** (c5a1f9e2-6b37-4d18-9a42-0e71b6c3d803): se restringe el uso rutinario; posible utilidad en menisco posoperatorio o lesión condral indeterminada cuando la RM convencional no distingue cambios quirúrgicos de re-rotura y el resultado puede cambiar el manejo.
- **Artrografía de tobillo** (c5a1f9e2-6b37-4d18-9a42-0e71b6c3d804): ACR favorece RM/TC sin contraste para la mayoría de escenarios de dolor crónico/lesión osteocondral. Se limita artro-RM, se delimita la articulación realmente opacificada y se evita equiparar fuga por trayecto de aguja con comunicación ligamentaria patológica.
- **Artrografía de muñeca** (c5a1f9e2-6b37-4d18-9a42-0e71b6c3d805): se especifican los compartimentos radiocarpiano, mediocarpiano y radiocubital distal, las inyecciones múltiples y la correlación fluoroscopia-RM. La indicación se restringe a sospecha de lesión intrínseca/CFCT/cartílago; la SSR diferencia el valor de artro-RM según 3 T frente a 1,5 T o menos. Una comunicación intercompartimental aislada no prueba por sí sola una rotura clínicamente relevante.

**Fuentes externas contrastadas:** SSR, *Guidelines for utilization and performance of direct MR arthrography* (https://pmc.ncbi.nlm.nih.gov/articles/PMC10730654/; https://pubmed.ncbi.nlm.nih.gov/37566148/); ACR *Chronic Shoulder Pain* (https://acsearch.acr.org/docs/3101482/narrative/); ACR *Chronic Hip Pain* (https://acsearch.acr.org/docs/69425/Narrative/); ACR *Chronic Knee Pain* 2026 (https://acsearch.acr.org/docs/69432/Narrative/); ACR *Chronic Ankle Pain* 2026 (https://acsearch.acr.org/docs/69422/Narrative/); ACR *Chronic Hand and Wrist Pain* (https://acsearch.acr.org/docs/69427/Narrative/); RSNA/ACR/ASRT RadiologyInfo *Direct Arthrography* (https://www.radiologyinfo.org/en/info/arthrog).

Se añade test de regresión T181 para indicación selectiva por articulación, separación de inyección y modalidad posterior, límites técnicos, compartimentos y defaults sincronizados. Ledger: cinco UUID marcados REVISADA_Y_CORREGIDA_T181. Estado global esperado: **130/425** con segunda pasada semántica completa; **295/425** pendientes. CR **85/117**; DX **5/5**, NM **37/37**, PT **3/3**. Validación independiente final y aprobación clínica: **0/425**. Esta revisión documental no sustituye validación institucional.


## Tanda 182 — angiografía arterial, flebografía y CPRE (2026-12-25)

Segunda pasada semántica de las cuatro secciones de cinco plantillas CR:

- **Angiografía diagnóstica de miembro superior** (d1a7b9c3-2e4f-4a60-8b12-5c7d9e0f1a23): cotejada con estándares CIRSE 2026 de isquemia arterial del miembro superior y guías de trauma vascular. Se documentan vasos realmente estudiados hasta mano, inflow, runoff, variantes, espasmo y límites de opacificación. La angiografía se reserva para escenarios donde cambia manejo o forma parte de intervención; no debe retrasar reperfusión en extremidad amenazada.
- **Angiografía de miembro inferior/runoff** (d2b8c0d4-3f50-4b71-9c23-6d8e0f1a2b34): cotejada con ACC/AHA PAD 2024, ACR isquemia aguda y CIRSE 2026. Se documentan inflow, segmentos femoropoplíteos e infrapoplíteos, vasos del pie realmente visibles, sincronización del bolus y runoff. No se recomienda cartografía invasiva si no se contempla revascularización; en isquemia aguda la imagen no debe demorar tratamiento urgente.
- **Flebografía de miembro superior** (e3c9d1e5-4a61-4c82-ad34-7e9f1a2b3c45): ACR establece dúplex como prueba inicial para TVP periférica, CTV/MRV para eje central y venografía por catéter cuando se planifica intervención o persiste discordancia. Se añade cautela con compresión posicional durante abducción, que puede existir en personas asintomáticas.
- **Flebografía de miembro inferior** (f4dae2f6-5b72-4d93-be45-8f0a2b3c4d56): ACR considera el dúplex la prueba inicial y la venografía por catéter no apropiada como estudio inicial rutinario de TVP. Se diferencia obstrucción anatómica de reflujo; este último requiere protocolo dinámico apropiado.
- **CPRE** (7a4e1c92-5d63-4f80-9a21-3c6e8f0b2d45): cotejada con ASGE 2023 y ESGE. Se separan canulación, colangiograma, pancreatograma, intervenciones y drenaje final; se documentan intentos, conductos realmente opacificados y stents. Se añaden medidas de prevención de pancreatitis pos-CPRE como salvaguardas contextuales, no órdenes automáticas, y se recuerda que EUS/MRCP pueden resolver preguntas diagnósticas sin asumir riesgo de CPRE.

**Fuentes externas contrastadas:** ACC/AHA 2024 PAD guideline (https://www.jacc.org/doi/full/10.1016/j.jacc.2024.02.013); ACR *Sudden Onset of Cold, Painful Leg* (https://acsearch.acr.org/docs/3083061/Narrative/); CIRSE *Acute Lower Limb Ischaemia* 2026 (https://link.springer.com/article/10.1007/s00270-026-04622-0); CIRSE *Acute Arterial Upper Limb Ischaemia* 2026 (https://pmc.ncbi.nlm.nih.gov/articles/PMC13841713/); ACR *Suspected Upper Extremity Deep Vein Thrombosis* (https://pubmed.ncbi.nlm.nih.gov/32370975/); ACR *Thoracic Venous Occlusions / SVC Syndrome* (https://acsearch.acr.org/docs/3196043/Narrative); ACR *Suspected Lower Extremity Deep Vein Thrombosis* (https://acsearch.acr.org/docs/69416/Narrative/); ASGE *Post-ERCP Pancreatitis Prevention Strategies* 2023 (https://www.asge.org/docs/default-source/guidelines/asge-guideline-on-post-ercp-pancreatitis-prevention-strategies-summary-2023-february-gie-471d67691d27683997ebff000074820c.pdf); ESGE *Papillary Cannulation and Sphincterotomy Techniques at ERCP* (https://www.esge.com/assets/downloads/pdfs/guidelines/2016_s_0042_108641.pdf); ESGE *ERCP-related Adverse Events* (https://www.esge.com/ercp-related-adverse-events-esge-guideline).

Se añade prueba de regresión T182 para indicación selectiva, cobertura anatómica, límites de interpretación venosa, salvaguardas de CPRE y defaults sincronizados. Ledger: cinco UUID marcados REVISADA_Y_CORREGIDA_T182. Estado global esperado: **135/425** con segunda pasada semántica completa; **290/425** pendientes. CR **90/117**; DX **5/5**, NM **37/37**, PT **3/3**. Validación independiente final y aprobación clínica: **0/425**. La revisión documental no sustituye validación institucional.


## Revisión complementaria de salvaguardas y triage de CI (2026-12-25)

Se contrastó la recomendación sobre infección de injerto vascular con la guía EANM 2022 y las guías ESVS 2026: CTA como primera línea; WBC autólogos con SPECT/CT pueden preferirse durante los primeros cuatro meses posquirúrgicos cuando estén disponibles; FDG-PET/CT es útil posteriormente, interpretando con cautela la captación por inflamación estéril. La guía EANM permite WBC en cualquier momento posquirúrgico y describe el protocolo de imágenes tempranas/tardías; ESVS 2026 incorpora preferencia condicional por WBC SPECT/CT en los primeros cuatro meses. Fuentes: EANM 2022 (https://pmc.ncbi.nlm.nih.gov/articles/PMC9308572/; https://link.springer.com/article/10.1007/s00259-022-05769-x) y ESVS 2026 (https://www.sciencedirect.com/science/article/pii/S1078588426005149).

Se reforzó en la plantilla PET/CT FDG para infección la secuencia CTA inicial, imagen nuclear si CTA negativa/equívoca y sospecha persistente, preferencia por WBC SPECT/CT temprano si disponible y cautela con FDG en fase posoperatoria temprana. No se afirma que FDG esté contraindicado antes de cuatro meses ni que WBC sea obligatoriamente superior en todo contexto.

Se añadió al renograma dinámico la documentación de imagen postmicción y posición erecta/upright cuando adquiridas, de acuerdo con el estándar SNMMI/EANM de renografía diurética, que explica cómo postura erguida y vaciamiento vesical facilitan drenaje asistido por gravedad (https://pmc.ncbi.nlm.nih.gov/articles/PMC6020824/).

Se añadió a la plantilla de amiloidosis ATTR la advertencia explícita de que la captación planar aislada nunca es diagnóstica y debe confirmarse captación miocárdica por SPECT. Contraste con el addendum de consenso multimodal 2025 y guías ASH 2026 (https://snmmi.org/common/Uploaded%20files/Web/Clinical%20Practice/Procedure%20Standards/2025/Addendum%20to%20ASNC%20consensus%20for%20multimodality%20imaging%20in%20cardiac%20amyloidosis%20part%201%20of%202.pdf; https://ashpublications.org/bloodadvances/article/2026/14/5113/566264/American-Society-of-Hematology-2026-guidelines-on).

Además se corrigieron inconsistencias de campo/plantilla (HSG, cefalometría, rodilla, esofagograma, radiografía AC/apical), y se restauró la limitación de inferencia genética en RM cardíaca de miocardiopatías. Se repararon defaults truncados de PRRT y se sincronizaron con los placeholders de esa plantilla. Se añadieron/ajustaron pruebas semánticas en vez de eliminar salvaguardas.


## Tanda 183 — PTC, colangiografía intraoperatoria, enteroclisis y cavografías (2026-12-25)

Cinco plantillas CR sometidas a segunda pasada semántica:

- **PTC diagnóstica**: StatPearls 2025 y guía de calidad JVIR/SIR respaldan que es una prueba invasiva seleccionada para delinear obstrucción/fuga y que debe distinguirse de PTBD terapéutico. Se registran coagulación, plaquetas, anticoagulantes, ascitis/infección, guía ecográfica, segmentos opacificados y paso de contraste; no se infiere drenaje por opacificación.
- **Colangiografía intraoperatoria**: WSES 2020 requiere informar anatomía, variantes y hallazgos de IOC cuando se realiza; su uso selectivo es útil ante anatomía incierta, dificultad o sospecha de lesión/coledocolitiasis, pero el uso rutinario no garantiza reducción de lesión biliar.
- **Enteroclisis fluoroscópica**: ACR diferencia su papel en sospecha de obstrucción intermitente/de bajo grado de la enterografía. CT/MR enterografía han reemplazado la mayoría de las indicaciones inflamatorias/murales; la intubación e infusión hacen la prueba invasiva y poco tolerada, por lo que se limita a escenarios seleccionados.
- **Cavografía VCS**: ACR 2025 considera CT/CTV o MRV/MRA apropiadas como imagen inicial para sospecha de obstrucción VCS; venografía por catéter no es estudio inicial rutinario. Se reserva para diagnóstico no invasivo insuficiente o intervención, documentando colaterales y dispositivo.
- **Cavografía VCI**: se especifican cobertura, variantes, trombo y filtro (posición, inclinación, integridad, penetración y trombo). La cavografía se vincula a procedimientos seleccionados y recuperación de filtro, no a un estudio invasivo inicial indiscriminado.

Fuentes: StatPearls PTC 2025 (https://www.ncbi.nlm.nih.gov/books/NBK493190/); JVIR/SIR QI Guidelines: Cholangiography, Biliary Drainage, Cholecystostomy (https://www.jvir.org/article/S1051044310000916/pdf); WSES Bile Duct Injury 2020 (https://link.springer.com/article/10.1186/s13017-021-00369-w); ACR CT Enterography Practice Parameter (https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=75&ReleaseId=2); ACR Suspected Small-Bowel Obstruction (https://acsearch.acr.org/docs/69476/Narrative/); ACR Thoracic Venous Occlusions—SVC Syndrome 2025 (https://acsearch.acr.org/docs/3196043/Narrative); ACR IVC Filters (https://acsearch.acr.org/docs/69342/narrative/); ACR Venography Practice Parameter (https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=1).

Se añadieron pruebas T183 para los cuatro bloques de informe, defaults sincronizados y límites de indicación. Estado del ledger tras T183: **140/425** revisadas en segunda pasada semántica, **285/425** pendientes; validación independiente y aprobación institucional: **0/425**.


## Tanda 184 — angiografía renal/mesentérica/celíaca, cistografía y nefrostomía (2026-12-25)

- **Arteriografía renal selectiva**: ACR/SIR Practice Parameter considera la angiografía diagnóstica tras evaluación no invasiva cuando la sospecha persiste o se planifica intervención; se documentan arterias accesorias, morfología, gradiente si medido y diferencia entre estenosis anatómica y repercusión funcional. No se recomienda stent automático por estenosis aislada.
- **Arteriografía mesentérica**: WSES 2022 recomienda CTA inmediata ante sospecha de isquemia mesentérica aguda y señala que CTA sustituyó a angiografía formal como estudio diagnóstico inicial. CIRSE 2025 apoya revascularización endovascular en pacientes seleccionados sin necrosis/peritonitis. La plantilla distingue diagnóstico de intervención y no excluye sangrado intermitente tras angiografía negativa.
- **Arteriografía celíaca/hepatoesplénica**: se documentan variantes del tronco celíaco, arterias hepáticas reemplazadas/accesorias, ramas realmente selectivas, fases, colaterales y territorios no opacificados; la recomendación no prescribe embolización automática.
- **Cistografía retrógrada**: AUA/EAU y ACR requieren llenado retrógrado activo suficiente (AUA ≥300 mL o tolerancia), imágenes de máxima distensión y, cuando proceda, postdrenaje. El contraste IV excretado pasivamente no excluye lesión. Se diferencian patrones intraperitoneal/extraperitoneal y VCUG.
- **Nefrostomía percutánea inicial**: CIRSE 2025 respalda drenaje percutáneo para obstrucción alta, especialmente sistema infectado/pyonephrosis y cuando acceso retrógrado falla/no es adecuado. Se documentan evaluación hemorrágica, infección, guía ecográfica/fluoroscópica, cáliz, trayecto, catéter y débito; no se impone calendario universal de retirada.

Fuentes: ACR/SIR renal artery angiography (https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=184&ReleaseId=2); ACR renovascular hypertension (https://acsearch.acr.org/docs/69374/Narrative/); WSES acute mesenteric ischemia 2022 (https://link.springer.com/article/10.1186/s13017-022-00443-x); CIRSE mesenteric ischemia 2025 (https://link.springer.com/article/10.1007/s00270-025-04080-0); AUA Urotrauma (https://www.auanet.org/documents/Guidelines/PDF/clinical-guidance/Urotrauma.PDF); EAU Urological Trauma (https://uroweb.org/guidelines/urological-trauma/chapter/urogenital-trauma-guidelines); ACR Adult Cystography/Urethrography (https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=78&ReleaseId=2); CIRSE Nephrostomy/Ureteric Stent 2025 (https://link.springer.com/article/10.1007/s00270-025-04328-9).

Se incorporó regresión T184 para separación de protocolos, volumen/llenado activo, indicación selectiva y defaults sincronizados. Estado tras T184: **145/425** segunda pasada semántica; **280/425** pendientes. Validación independiente/aprobación institucional: **0/425**.



## Tanda 185 — procedimientos intervencionistas y de soporte (2026-12-25)

Se revisaron las cinco plantillas de drenaje pleural, colecistostomía, cifoplastia con balón, recambio de nefrostomía y revisión de TIPS. Se completaron las cuatro secciones de cada una, sin texto por defecto en las secciones y con `defaults` sincronizados con `placeholder`.

- Drenaje pleural: BTS 2023; ecografía en derrame, calibre individualizado, fijación, control radiográfico y prevención de edema de reexpansión. El tope de 1,5 L para aspiración no se traslada al drenaje continuo.
- Colecistostomía: consenso de 2026 para ruta, seguimiento, colangiografía y madurez del trayecto; se explicita la incertidumbre y no se impone plazo universal.
- Cifoplastia: parámetro conjunto ACR/ASNR/ASSR/SIR/SNIS para indicaciones, contraindicaciones y vigilancia de fuga de cemento.
- Recambio de nefrostomía: CIRSE 2025 para intercambio sobre guía, infección, signos de urgencia e intervalos orientativos.
- TIPS: EASL 2025 y consenso norteamericano para selección de revisión, venografía/manometría y gradientes específicos por indicación.

Fuentes: BTS 2023 (https://thorax.bmj.com/content/78/Suppl_3/s43); JAMA Netw Open 2026 (https://jamanetwork.com/journals/jamanetworkopen/fullarticle/2849946); ACR–ASNR–ASSR–SIR–SNIS Vertebral Augmentation (https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=161); CIRSE 2025 (https://link.springer.com/article/10.1007/s00270-025-04328-9); EASL 2025 (https://easlcampus.eu/sites/default/files/2025-04/EASL_CPG_on_TIPS.pdf); North American TIPS Recommendations (https://www.cghjournal.org/article/S1542-3565%2821%2900749-7/fulltext).

Estado: **150/425** segunda pasada semántica; **275/425** pendientes; validación independiente/aprobación institucional **0/425**.
