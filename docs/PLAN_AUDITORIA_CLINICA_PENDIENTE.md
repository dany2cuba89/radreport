# Inventario de auditoría clínica del catálogo RadReport

Rama de continuación: `feat/hardcoded-radiology-catalog`  
PR #2: https://github.com/dany2cuba89/radreport/pull/2 (fusionado en `main`; merge `7e827754d2ad5752c25a6f3ceed674f8b003ff98`).  
PR de seguimiento #3: https://github.com/dany2cuba89/radreport/pull/3 (abierto como borrador; no fusionar hasta resolver CI).
Última actualización: Tanda 185 (2026-12-25). Segunda pasada semántica: **150/425**; pendientes: **275/425**. CR: **105/117** completadas; **12/117** pendientes. La continuación se mantiene en la rama auxiliar original; la rama `-followup` solo conserva el respaldo documental y no es línea activa.

## Estado global verificado desde los ocho JSON

- Plantillas oficiales distribuidas: **425**, todas activas.
- Distribución: CR 117; CT 64; DX 5; MG 10; MR 83; NM 37; PT 3; US 106.
- Registros inactivos/históricos en los ocho JSON: **0**.
- UUID únicos: **425**; duplicados: **0**.
- UUID con entrada histórica en la auditoría documental: **425/425**. Esto acredita trazabilidad, no conformidad clínica.
- Plantillas con segunda pasada semántica completa registrada en el ledger: **150/425** (PT: 3; DX: 5; NM: 37; CR: 105).
- Pendientes de segunda pasada semántica: **275/425**.
- Validación final independiente completada: **0/425**.
- Plantillas aprobadas para liberación clínica: **0/425**.

El catálogo distribuido contiene únicamente las 425 plantillas activas. Las 157 definiciones retiradas se eliminaron físicamente de los JSON; sus menciones en `AUDITORIA_CLINICA_EXTERNA.md` quedan solo como trazabilidad.

### Definición obligatoria de estados (no usar «revisada» sin calificativo)

- `REGISTRADA_EN_AUDITORIA`: el UUID tiene una entrada histórica en el documento. Acredita trazabilidad, no que se haya comprobado exhaustivamente cada sección ni que la plantilla esté correcta.
- `PENDIENTE_SEGUNDA_PASADA`: debe releerse la plantilla completa y cotejar sus cuatro secciones con fuentes clínicas vigentes.
- `REVISADA_Y_CORREGIDA_TNNN`: segunda pasada realizada sobre Técnica, Hallazgos, Impresión y Recomendaciones; fuentes identificadas; discrepancias corregidas o justificadas; pruebas de regresión añadidas cuando procede. No significa aprobación clínica final.
- `REVISADA_SIN_CAMBIOS_TNNN`: las cuatro secciones se cotejaron con fuentes vigentes y no se encontró discrepancia que exigiera editar el contenido; se registra la justificación y la prueba aplicable. Tampoco equivale a aprobación final.
- `PENDIENTE_VALIDACION_FINAL`: falta revisión independiente posterior a los cambios, verificación de pruebas y comprobación de que no haya contradicciones entre secciones, modalidad, indicación y recomendaciones.
- `VALIDADA_PARA_LIBERACION`: solo se asigna tras completar la segunda pasada, revisión independiente, pruebas y aprobación clínica/institucional definida por el proyecto. No se asigna por inferencia ni por tener citas.
- `NO_APROBADA_PARA_LIBERACION`: estado de liberación actual mientras no exista la validación final; no equivale por sí solo a declarar que el contenido sea incorrecto o inseguro.

El CSV `docs/REGISTRO_ESTADO_AUDITORIA_CLINICA.csv` es la fuente operativa por UUID. Debe actualizarse en cada tanda; los conteos de este plan deben coincidir con él. No marcar una plantilla como terminada solo por tener UUID, documentación, citas o pruebas estructurales.

## Corregido / revisado

- Tanda 157: segunda pasada semántica de tres plantillas NM: gammagrafía para divertículo de Meckel, sangrado digestivo con eritrocitos autólogos marcados y vaciamiento gástrico sólido estandarizado adulto. Se refuerzan la interpretación temporal y falsos positivos/falsos negativos de Meckel; indicación, calidad de marcaje, criterios diagnósticos conjuntos y límites de reimagen del sangrado digestivo según SNMMI/ACNM 2025; y medición directa a 4 h, comida validada y confusores farmacológicos/metabólicos (incluidos agonistas GLP-1) según AGA 2025 para vaciamiento gástrico. Se añade prueba de regresión y se actualiza ledger: NM 12/37; total 20/425; 405 pendientes.
- Tanda 156: segunda pasada semántica de tres protocolos de gammagrafía pulmonar NM: V/Q planar/SPECT, V/Q SPECT/CT y perfusión-only urgente. Se actualizan criterios de informe según guía SNMMI/EANM/ACNM/ANZSNM 2026: Technegas preferido cuando disponible, documentación de embarazo/lactancia y reducción de dosis, criterios EANM SPECT frente a PIOPED II/PISA-PED planar, y uso selectivo de perfusión-only con radiografía correlativa. Se explicita que un único defecto mismatch subsegmentario no alcanza por sí solo el umbral diagnóstico EANM. Se añaden pruebas y se actualiza ledger: NM 9/37; total 17/425; 408 pendientes.
- Tanda 155: segunda pasada semántica de seis protocolos de cardiología nuclear NM: perfusión SPECT/CT de 1 y 2 días, ERNA/MUGA general, seguimiento cardio-oncológico, gammagrafía ATTR y viabilidad miocárdica. Se actualizan las dos plantillas de perfusión con salvaguardas de preparación/seguridad y documentación alineadas con la guía ASNC 2026; se actualiza ATTR según ASH 2026 para no usar gammagrafía en diagnóstico de AL, no retrasar biopsia ante discrasia monoclonal y ofrecer asesoramiento genético tras confirmar ATTR. MUGA y viabilidad se cotejan sin cambios. Se añaden pruebas y se actualiza ledger: NM 6/37; total 14/425; 411 pendientes.
- Tanda 154: segunda pasada semántica de las cinco plantillas dentales DX frente a ADA/AAOMR 2026 y AAPD 2026. Se corrige la recomendación de ortopantomografía para exigir selección individual tras historia, examen e imágenes previas, sin cribado rutinario ni repetición por calendario y con ALARA/ALADA. Las otras cuatro plantillas se cotejan sin cambios: periapical diagnóstica, control endodóntico, dentición mixta y bitewing mantienen límites de CBCT y seguimiento individualizado. Se amplían pruebas. DX 5 con segunda pasada; total 8/425; 417 pendientes.
- Tanda 153: segunda pasada semántica de las tres plantillas PET/PT. Se refuerza FDG oncológica: actividad neta (residual/extravasación), normalización SUVbw/SUL, comparabilidad seriada y uso restringido de PERCIST/Deauville. En FDG infección se precisa CTA inicial ante injerto vascular y preferencia por WBC SPECT/CT en primeros 4 meses, con cautela FDG. En SSTR PET se documentan ventanas de captación específicas 68Ga/64Cu, mayor tiempo por cama para 64Cu, proceso uncinado pancreático/falsos positivos, uso matizado de Krenning y no intercambiabilidad de SUV entre trazadores. Fuentes EANM/SNMMI, ACR–ACNM–SNMMI y EANM/ESVS 2026. Se añaden pruebas. PT 3 con segunda pasada; 422 pendientes.
- Tanda 152: reconciliación automática del inventario contra la auditoría documental; se detectan y revisan individualmente ocho UUID que faltaban (7 MR cardíacas de Tandas 148–151 y 1 NM de leucocitos marcados). Se corrige ARVC para criterios Padua/nomogramas y exclusión de LGE de unión septal; se matiza T2* por campo 1,5/3 T según SCMR 2025; se ajustan ventanas HMPAO abdominales según EANM. Cobertura documental: 425/425; pendientes de revisión individual por UUID: 0. Sin cambio de conteo.
- Tanda 151: se añade RM cardíaca específica para sospecha de sarcoidosis, con función VI/VD, adelgazamiento septal/aneurismas, patrón y distribución de LGE, mapping/edema si adquirido y guardarraíles: LGE no patognomónico, sin umbral universal, CMR normal no excluye con probabilidad clínica moderada/alta y FDG-PET complementaria para actividad. Cotejo AHA 2024, SCMR 2022, ACC 2024 y Delphi 2025. MR 83; total 425.
- Tanda 150: se incorporan plantillas separadas para cuantificación de hierro miocárdico (T2* multi-eco GRE, ROI septal, campo/TE/ajuste, sin extrapolar umbrales de 1,5 T a 3 T) y sospecha de amiloidosis (PSIR/LGE, nulling, T1 nativo, ECV con hematocrito, probabilidad por imagen y límite AL vs ATTR). Cotejo SCMR 2022/2025, consenso SCMR/EACVI mapping y consenso multimodal ASNC/AHA/SCMR/SNMMI. MR 82; total 424.
- Tanda 149: se añaden plantillas separadas para circulación Fontan y tetralogía de Fallot reparada, sin eliminar la plantilla congénita general. Fontan documenta vía cavopulmonar, fenestración, colaterales, flujo por vasos y límites de inferencia de presión; Fallot reparada cuantifica VD, insuficiencia pulmonar, tracto de salida, ramas pulmonares y lesiones residuales. Fuente: guía SCMR de reporte de cardiopatía congénita 2024 y plantillas SCMR de lesiones congénitas. MR 80; total 422.
- Tanda 148: se separan dos fenotipos que no deben quedar absorbidos por la plantilla genérica: MCH (espesor máximo por segmento, SAM/LVOT, aparato papilar, aneurisma apical, LGE) y miocardiopatía arritmogénica (volúmenes/FE VD, anomalías regionales y afectación VI; grasa aislada no diagnóstica). Se refuerza cardiopatía congénita con parámetros de contraste de fase, VENC, corrección de fondo/aliasing, flujos y límites de Qp/Qs. Fuentes: SCMR 2022/2024, ESC 2023 y SCMR FLIICR 2026. Dos nuevas plantillas activas; MR 78, total 420.
- Tanda 147: revisión externa de RM cardíaca de cardiopatía isquémica/viabilidad y perfusión de estrés frente a SCMR 2022, protocolos SCMR 2020, parámetro ACR y plantilla SCMR Stress Perfusion 2025. Se refuerza LGE por segmentos AHA y transmuralidad, cronología del evento/revascularización y reserva contráctil solo si adquirida; para estrés se documentan hemodinámica/ECG durante todas las fases, fármaco/respuesta/reversión, persistencia y extensión del defecto por 17 segmentos, comparación con reposo/LGE solo si adquiridos y diferenciación de artefactos. Prueba de regresión ampliada. Sin cambio de conteo.
- Tanda 146: revisión externa de RM cardíaca de miocarditis frente a ACC 2024, SCMR y criterios Lake Louise revisados. Se exige documentar hematocrito/tiempo/método si se calcula ECV; referencias locales validadas por campo/equipo/secuencia y control de calidad de mapas; se explicitan pericarditis/derrame y disfunción ventricular como criterios de apoyo; un solo dominio T1 o T2 se describe con menor especificidad, sin afirmar que cumple el criterio combinado. Prueba de regresión añadida. Sin cambio de conteo.
- Tanda 145: auditoría semántica externa de las tres plantillas de RM prostática. Se confirma separación de mpMRI diagnóstica PI-RADS v2.1, mapeo prebiopsia y vigilancia activa PRECISE v2. Se refuerza el informe diagnóstico con sector, serie/imagen, tamaño y extensión extracapsular; la vigilancia activa ahora exige PI-QUAL ≥4 para PRECISE 1–5 (si insuficiente, X), comparación basal + RM inmediatamente previa, medición en T2, mapa visual si disponible y puntuación global máxima por lesión. Pruebas de regresión ampliadas. Sin cambio de conteo.
- Tanda 144: revisión semántica de las tres plantillas PET/PT contra EANM/SNMMI v3.0 para FDG tumoral, EANM/SNMMI v2.0 para infección/inflamación y ACR–ACNM–SNMMI para DOTATATE. Se confirman separadas las indicaciones oncológica e infeccioso-inflamatoria y SSTR como PET, no NM/SPECT. Se añade cautela explícita: SUV de 68Ga-DOTATATE y 64Cu-DOTATATE no son directamente intercambiables; la comparación seriada exige documentar trazador, intervalo, equipo/reconstrucción y método. Prueba de regresión añadida; sin cambio de conteo.
- Tanda 143: revisión de cinco usos de Doppler transcraneal que no deben compartir una plantilla indiferenciada: estudio hemodinámico general, vigilancia de vasoespasmo post-HSA, monitorización de señales microembólicas, prueba de shunt derecha-izquierda con microburbujas y cribado pediátrico de ictus en drepanocitosis. Se comprueba que el TCD de shunt no diagnostica/localiza por sí solo PFO, que la ausencia de MES solo se limita al vaso/ventana/tiempo monitorizados, que el vasoespasmo no equivale a DCI y que TAMMV no se intercambia con TAMX ni con PSV entre técnicas de cribado falciforme. Cotejo AHA/ASA 2023, ASH 2020, ACR Practice Parameter TCD y estándares de neurosonología. Prueba de regresión ampliada; sin cambio de conteo.
- Tanda 140 (comprobación histórica completada): se recuperaron las tres definiciones NM inmediatamente anteriores a la reclasificación. Las dos entradas FDG (oncológica e infección/inflamación) eran duplicaciones de modalidad, no dos indicaciones que debieran fusionarse: ambas siguen como plantillas PT distintas, con cuatro secciones propias y contenido clínico específico. La entrada SSTR-DOTATATE se conserva en PT; su definición anterior coincide en contenido con la canónica al excluir los metadatos de modalidad/territorio. La viabilidad miocárdica perfusión/18F-FDG permanece en NM y separada de ambos PET FDG. Se añadió regresión para proteger estas tres fronteras clínicas y las cuatro secciones. Totales verificados desde los ocho JSON en esa tanda histórica: NM 37, PT 3, 418 activas.
- Tanda 139: se diferencian explícitamente TC craneal sin contraste, postcontraste IV de fase única y adquisición simple+postcontraste. Se renombra la plantilla postcontraste para evitar que se interprete como doble fase. Las dos variantes contrastadas quedan limitadas a indicaciones seleccionadas; no se presentan como estudio rutinario inicial de trauma/ictus. Cotejo con ACR–ASNR–SPR CT Head Practice Parameter y ACR Appropriateness Criteria. Sin cambio de conteo.


- Tanda 138: se consolida la duplicidad de ecografía renal y vesical con/sin medición prostática transabdominal. Una sola plantilla cubre el tracto urinario; la próstata se añade solo si se solicita y se visualiza. Se mantiene separado el estudio prostático transrectal dedicado y la biopsia. Cotejo con AIUM 2026 abdomen/retroperitoneo y AIUM 2025 prostate parameter. -1 plantilla US.


- Tanda 137: se separa ecografía de datación del primer trimestre de ecografía específica de 11–14 semanas para translucencia nucal/anatomía temprana. Se delimitan CRL 45–84 mm, técnica estandarizada de TN, marcadores opcionales solo en algoritmo validado y exclusión de diagnóstico cromosómico por marcadores aislados. Cotejo ISUOG 2023 y ACOG/AIUM. +1 plantilla US.


- Tanda 136: se separa RM rectal de estadificación basal de RM de restadificación post-neoadyuvante. Se actualizan criterios ESGAR 2026: DWI obligatoria en restadificación, respuesta global completa/near-complete/residuo menor/mayor, ycMRF/ycEMVI, no detallar ycT en near-complete, no declarar cCR/pCR por RM aislada y repetir solo según MDT. +1 plantilla MR.


- Tanda 135: se separan cuatro protocolos de RM abdominal que mezclaban árbol biliar, hígado, páncreas y suprarrenales. MRCP queda centrada en vías biliares; RM pancreática en quistes/IPMN/ducto pancreático; RM hepática multifásica con LI-RADS solo en población elegible; RM renal en masas/quistes, sin caracterización suprarrenal. Se limpian defaults heredados y se agregan pruebas de regresión. Fuentes ACR LI-RADS CT/MRI v2018 y Bosniak v2019. Sin cambio en conteo.


- Tanda 134: se consolida la duplicidad entre «Troncos Supraaórticos» y «Carotídeo/Vertebral» en una única plantilla de troncos supraaórticos, conservando el contenido más completo y los criterios IAC 2023 como opción solo si el laboratorio los adopta; en otro caso se usan criterios locales escritos y validados. Se elimina la plantilla duplicada. -1 plantilla US.


- Tanda 133: se elimina la plantilla genérica de ecografía escrotal/testicular porque agrupaba tumor, varicocele, hidrocele, epididimitis y torsión, ya cubiertos por dos protocolos dedicados: Doppler escrotal no urgente y Doppler urgente de escroto agudo. Se conserva la advertencia de no retrasar cirugía ante sospecha de torsión. Cotejo con ACR/AIUM 2025 y ACR Acute Scrotal Pain 2024. -1 plantilla US.


- Tanda 132: revisión de nueve protocolos MRA/MRV (carótidas/vertebrales, intracraneal, senos venosos cerebrales, runoff, renal, mesentérico, venoso central/iliocavo, portal/hepático y aorta). Se confirma separación territorial; se corrigen defaults heredados de MRV cerebral que indicaban anticoagulación y control a 3–6 meses automáticamente, y se aclara el riesgo de falsos positivos TOF por flujo lento/hipoplasia. Fuentes ACR CVT 2024 y ACR renovascular 2026. Prueba de no regresión; sin cambio en conteo.


- Tanda 131: auditoría de cinco protocolos de RM cardíaca (isquemia/viabilidad, perfusión de estrés, miocarditis, miocardiopatías y cardiopatía congénita). Se confirma que son protocolos separados por pregunta clínica; se verifica aplicación de Lake Louise revisado y que Qp/Qs solo se calcule con flujos técnicamente válidos. Sin cambios de plantilla; regresión añadida. Cotejo con SCMR 2020/2021 y criterios Lake Louise 2018.


- Tanda 130: se desagrupa RM de columna posquirúrgica en tres protocolos: fibrosis epidural/hernia recidivante, infección espinal (discitis-osteomielitis/absceso epidural) y sospecha de fuga de LCR con mielografía RM no invasiva. Se elimina el control fijo a 6–8 semanas y el uso opcional de mielografía RM intratecal como si fuera rutinario. Fuentes ACR Suspected Spine Infection, ACR Myelography/Cisternography y consenso SIH 2023. +2 plantillas MR.


- Tanda 129: revisión de tres plantillas de RM prostática. Se separan mpMRI diagnóstica prebiopsia, mapeo de blancos para fusión y vigilancia activa; se limita PI-RADS a caracterización inicial/lesiones y se actualiza PRECISE v2 (3-V/3-NonV/X, comparación basal y previa). Se eliminan recomendaciones de biopsia/seguimiento automático y defaults contradictorios. Fuentes ACR/ESUR PI-RADS v2.1 y PRECISE v2 2024. Prueba de no regresión; sin cambio en conteo.


- Tanda 128: se desagrupan tres plantillas de RM mamaria que mezclaban cribado de alto riesgo, problema diagnóstico bilateral, estadificación y respuesta neoadyuvante. Cada una queda con indicación, campos, BI-RADS y recomendaciones propias; se conserva la plantilla unilateral para problema focal. Cotejo con ACR Breast Cancer Screening 2025, ACR Monitoring Response to Neoadjuvant Therapy y BI-RADS v2025. Prueba de no regresión; sin cambio en conteo.


- Tanda 127: revisión de las diez plantillas MG. Se confirma separación entre tamizaje, diagnóstico, tomosíntesis, CEM, galactografía, biopsia core, BAV, vistas complementarias, postratamiento y mamografía con implantes. No se detecta agrupación de procedimientos distintos; se añade regresión para proteger alcances. Cotejo con ACR BI-RADS v2025 y Practice Parameter CEM. Sin cambios en contenido ni conteo.


- Tanda 126: revisión de ocho protocolos de TC torácica. Se corrige contaminación entre nódulo incidental y cribado: la plantilla de nódulos usa Fleischner solo en población elegible, no Lung-RADS; la de cribado conserva Lung-RADS v2026. La TC convencional de tórax deja de ofrecer HRCT/espiración/prono como variantes; esos protocolos usan la plantilla HRCT dedicada. Fuentes Fleischner 2017, ACR Lung-RADS v2026 y ACR. Prueba de no regresión; sin cambio en conteo.


- Tanda 125: auditoría de siete protocolos de TC craneal: simple, postcontraste, simple+postcontraste, CTP, espectral, CTA arterial y CTV venosa. Se aclara que la plantilla «con contraste» es postcontraste y no presupone fase simple; se elimina espesor fijo de 0,6 mm en CTA cerebral y se individualiza espesor/reconstrucción según territorio/equipo, en línea con ACR. Se confirma que CTP, CTA y CTV permanecen separadas. Prueba de no regresión; sin cambio en conteo.


- Tanda 124: se restringe la TC abdominopélvica sin contraste a urolitiasis y otras indicaciones seleccionadas; deja de listar trauma/hemorragia como usos equivalentes. Se crea protocolo separado de TC abdominopélvica de trauma con contraste IV, fase portovenosa como base en trauma contuso estable y fases arterial/excretora solo según sospecha. Fuentes ACR Major Blunt Trauma 2025/2026. +1 plantilla CT.


- Tanda 123: auditoría de diez plantillas craneofaciales/torácicas. Se separan telerradiografías cefalométricas lateral (sagital/vertical) y PA (transversal/asimetría), evitando mezclar mediciones SNA/SNB/ANB con análisis frontal; la radiografía de senos paranasales queda restringida a indicaciones excepcionales y no como imagen rutinaria de rinosinusitis. Se coteja con NCBI Bookshelf, ACR y AAO-HNS. Prueba de no regresión; sin cambio en conteo.


- Tanda 122: revisión de nueve plantillas CR de miembro inferior (cadera, calcáneo, fémur, pelvis, pie, rodilla/rótula, sacro-cóccix, tibia-peroné y tobillo). Se confirma que las regiones y proyecciones se mantienen diferenciadas y que no hay otra agrupación indebida en esta tanda; prueba de no regresión añadida. Sin cambios en contenido ni conteos.


- Tanda 121: se separa la proyección axial patelofemoral/rótula de la serie estándar de rodilla, creando plantilla específica lateral + axial de rótula. La plantilla de rodilla conserva AP/lateral y túnel intercondíleo opcional; la axial patelofemoral deja de ser una opción dentro de la misma. Cotejo con ACR Practice Parameter for Radiography of the Extremities. +1 plantilla CR.


- Tanda 120: auditoría de diez plantillas de miembro superior. Se corrigen proyecciones mínimas de mano, muñeca y dedos (PA, oblicua y lateral), se limita la serie de codo a AP/lateral con vistas adicionales según indicación, se aclara mínimo de dos vistas de hombro, y se corrige la confusión entre articulaciones AC y SC: Serendipity pertenece a SC, no a AC; se añade como vista selectiva en la plantilla esternoclavicular y se indica TC ante sospecha de luxación. Prueba de no regresión; sin cambio en conteo.


- Tanda 119: se desagrupa el bloque de intervenciones biliares percutáneas en cinco plantillas: PTC diagnóstica, drenaje PTBD, colocación de stent, extracción percutánea de cálculos y colangiografía/recambio de catéter existente. Se separan punción diagnóstica, drenaje terapéutico, prótesis, extracción y mantenimiento del catéter. Cotejo con estándares SIR y ACR para obstrucción biliar. +4 plantillas CR.


- Tanda 118: se desagrupa el esofagograma de contraste único del esofagograma bifásico (fase de contraste único + doble contraste). Se separan indicaciones, agentes, secuencia técnica, evaluación de motilidad y calidad de recubrimiento mucoso; se añaden precauciones ante sospecha de fuga/posoperatorio, acalasia y riesgo de aspiración. Cotejo con ACR Practice Parameter for Esophagrams and Upper GI Examinations y ACR Appropriateness Criteria Dysphagia. +1 plantilla CR.


- Tanda 117: revisión de siete plantillas CR de columna (columna total/escoliosis, cervical estática, cervical dinámica, torácica, lumbar estática, lumbosacra y unión craneocervical); se separa la radiografía lumbar estática AP/lateral de las proyecciones dinámicas de flexión-extensión, creando una plantilla específica de evaluación dinámica. Se retira flexión-extensión de la plantilla lumbar estática y se evita duplicar esta proyección en la cervical estándar, que ya cuenta con plantilla dinámica propia. Cotejo con ACR Appropriateness Criteria y referencias de ACR/NASS; prueba de no regresión. +1 plantilla CR.


- Tanda 116: revisión de seis protocolos CR torácicos (AP portátil, PA/lateral, lordótica apical, decúbito lateral, inspiración/espiración y telecardiograma). Se corrige orientación dependiente/no dependiente en decúbito, se limita la espiración a evaluación de atrapamiento aéreo (utilidad limitada para neumotórax) y se delimita telecardiograma como PA sin lateral. Los otros tres protocolos conservan su alcance diferenciado. Fuentes ACR–SPR–STR 2023; prueba de no regresión.


- Tanda 115: revisión de cinco protocolos CR de abdomen (supino, erecto, serie con haz horizontal, serie pediátrica obstructiva y KUB). Se confirma que representan proyecciones/indicaciones diferenciadas y se mantienen separados. Cotejo con ACR–SAR–SPR Practice Parameter for Abdominal Radiography y ACR Appropriateness Criteria para urolitiasis y obstrucción pediátrica. No se modifica el contenido clínico al no detectar agrupación indebida en esta tanda; se añade prueba de no regresión.


- Tanda 114: revisión clínica de las cinco plantillas DX dentales contra las recomendaciones ADA–AAOMR 2026 y AAPD 2026. Se eliminan parámetros de exposición universales, intervalos fijos de control y recomendaciones terapéuticas automáticas; se especializan periapical diagnóstica, control endodóntico y bitewing para que no mezclen proyecciones distintas. La panorámica general y la de dentición mixta se limitan a lo que puede evaluarse, sin atribuirles mediciones cefalométricas ni diagnósticos que requieren correlación clínica. Se agregan pruebas de regresión. Sin cambio en el número de plantillas.


- Tanda 113: se desagrupa el enema opaco que combinaba contraste único y doble contraste. Se crean protocolos separados: el primero contempla opacificación luminal y selección de contraste hidrosoluble ante fuga/perforación, obstrucción/volvulus o contexto posquirúrgico; el segundo exige recubrimiento mucoso con bario de alta densidad, distensión con aire y control de cobertura/calidad por segmentos. Cotejo con ACR Practice Parameter for the Performance of Contrast Enema in Adults y RadiologyInfo/ACR-RSNA. Prueba de no regresión; +1 plantilla CR.

- Tanda 112: se retira el paraguas de gammagrafía tiroidea y se separan I-123 (organificación/RAIU) y 99mTc-pertecnetato (atrapamiento sin organificación), con vías y tiempos de adquisición propios. Fuentes ACR–ACNM–SNMMI–SPR y EANM/SNMMI 2019; prueba de no regresión.

- Tanda 111: se separan ecografía tiroidea B-mode, mapeo ganglionar cervical II-VI y elastografía complementaria. Se evita confundir revisión cervical breve con estadificación nodal y se excluye elastografía del puntaje ACR TI-RADS. Fuentes AIUM 2023, ACR TI-RADS y parámetro AIUM–ACR–SPR–SRU; prueba de no regresión.

- Tanda 110: se delimitan RM cerebral general y RM dedicada de pares craneales/meninges; se eliminan secuencias vasculares avanzadas no garantizadas, campos heredados con recomendaciones/normalidades y parámetros de contraste universales. Fuentes ACR–ASNR–SPR y ACR Cranial Neuropathy; prueba de no regresión.

- Tanda 109: se inactiva el paraguas de vaciamiento gástrico sólido/líquido y se crean plantillas independientes para comida sólida estandarizada, fase líquida y protocolo dual. Se documentan diferencias de trazadores, adquisición y referencias. Fuentes ACR–ACNM–SNMMI–SPR, SNMMI AUC y consenso ANMS/SNM; prueba de no regresión.

- Tanda 108: se corrige el alcance de la Angio-TC pélvica/ilíaca; deja de sugerir runoff completo cuando la cobertura solo llega a muslos proximales, elimina normalidades no verificadas y evita asignar Rutherford por imagen. Se mantiene separada del protocolo femoropoplíteo y del CTA abdomen/pelvis con runoff. Fuentes ACR 2022 y ACC/AHA 2024; prueba de no regresión.

- Tanda 107: se separa el Doppler transcraneal hemodinámico general de vasoespasmo post-HSA, prueba de shunt derecha-izquierda con microburbujas y cribado de drepanocitosis pediátrica; fuentes AHA/ASA, ASH y sociedad de neurosonología. Se reutiliza la plantilla de shunt ya existente, sin duplicar UUID.

- Arquitectura: catálogo oficial JSON versionado; SQL reservado a plantillas personalizadas.
- Las plantillas oficiales retiradas se eliminaron de los JSON (preproducción); el historial de decisiones permanece únicamente en la documentación de auditoría. Cuatro secciones estables por plantilla.
- Tandas 1–107 documentadas con fuentes, UUID y decisiones en `docs/AUDITORIA_CLINICA_EXTERNA.md`.
- Tanda 106: se inactiva la plantilla genérica CT pelvis para estadificación oncológica/ginecológica/urológica y se limita la plantilla restante a fase postcontraste única y cobertura declarada, con cotejo ACR.
- Tanda 105: se inactiva la esplenoportografía diagnóstica histórica por punción esplénica y se crea una plantilla de portografía transesplénica contemporánea para acceso/intervención portal, con guía externa y campos de hemostasia/cierre.
- Tanda 104: se retira el paraguas de angiografía aorto-ilio-femoro-poplítea y se separa el estudio aortoilíaco del runoff de miembro inferior, con referencias ACC/AHA 2024 y ACR y prueba específica.
- Tanda 103: se retira la plantilla combinada de linfangiografía y se crean protocolos transpedal e intranodal ecoguiado, con accesos, campos y objetivos separados.
- Tanda 102: se separa cavernosometría (presión/flujo) de cavernosografía (opacificación/localización de fuga) y se mantiene el DICC combinado para sesiones que incluyan ambos componentes, con fuentes AUA/EAU/ICS.
- Tanda 101: se separa la angio-TC de aorta torácica nativa (aneurisma/síndrome aórtico agudo) de la angio-TC de trauma con sospecha de lesión aórtica, con fuente ACR Major Blunt Trauma 2025.
- Tanda 100: se separa la angio-TC aórtica abdominal nativa de la vigilancia post-EVAR, que requiere campos específicos para dispositivo, saco y endofugas por fase; fuentes ACR 2026 y prueba de no regresión.
- Tanda 99: se retira del uso activo la plantilla CT genérica de extremidad/articulación y se crean ocho protocolos anatómicos separados (hombro, codo, muñeca, mano, cadera, rodilla, tobillo y pie), con fuentes ACR y pruebas específicas.
- Tanda 98: se separan TC maxilofacial y TC de órbitas, tanto sin contraste para trauma como con contraste para infección/masa; cuatro protocolos dedicados y prueba de no regresión con fuentes ACR.
- Tanda 84A: drenaje de absceso/colección separado de nefrostomía, drenaje pleural y colecistostomía.
- Tanda 84B: ecografía escrotal, peneana, prostática y cervical delimitadas; correcciones de abdomen, riñón/vejiga, rodilla y suprarrenales.
- Tanda 85: radiografías musculoesqueléticas y tórax portátil delimitados.
- Tanda 86: TCD, criterios carotídeos, CBD, elastografía tiroidea e implantes mamarios revisados.
- Tanda 87: radiografía de extremidades, órbitas, sialografía, dacriocistografía y biopsia percutánea; paraguas históricos revisados.
- Tanda 88: 24 UUID US pendientes cotejados; siete plantillas activas afinadas; 11 UUID históricos/inactivos revisados sin reactivación; seis plantillas activas revisadas sin cambios.
- Tanda 89: se desactiva el paraguas activo de partes blandas; masa superficial queda como protocolo focal y se crean cinco plantillas independientes (colección/absceso, hematoma, cuerpo extraño, hernia dinámica y ganglión). Se corrigen defaults heredados en angiografía carotídea.
- Tanda 90: se separan vertebroplastia/cifoplastia, colocación/recambio de nefrostomía, RM convencional/artro-RM de hombro, RM de muñeca/mano y ecografía MSK de muñeca/mano y tobillo/pie; se desactiva radiografía combinada de mano/muñeca.
- Tanda 91: se separan creación/revisión de TIPS, mielografía cervical/torácica/lumbar y RM de tobillo/pie.
- Tanda 92: se corrigen nomenclatura y alcance de DXA central y DXA con VFA/TBS conforme a ISCD 2023; se añade prueba de guardarraíles clínicos.
- Tanda 93: se reemplazan técnica genérica y hallazgos normales preescritos en 11 plantillas CR (columna, costillas, HSG, hombro, pelvis, pie, tobillo y KUB), con pruebas de regresión.
- Tanda 94: se corrigen ocho plantillas vasculares invasivas/TC que precargaban normalidad o mezclaban procedimientos (linfangiografía, angiografías, cavernosografía/cavernosometría, colono-TC, TC de cráneo y macizo facial); se añaden pruebas de regresión.
- Tanda 95: se eliminan órdenes terapéuticas y controles rígidos de 10 plantillas RM y se precisa el uso de DMSA para cicatriz renal (≥6 meses), con guardarraíles de regresión.
- Tanda 96: se corrigen 10 plantillas de mastoides/TC con afirmaciones no demostradas, se separan alcances y se actualiza TC de tamizaje pulmonar a ACR Lung-RADS v2026.
- Tanda 97: se limitan las conclusiones de TC convencional de cráneo a su fase real y se eliminan afirmaciones no sustentadas en TC de columna y RM prostática.
- Tanda 97 (metadatos heredados): se sincronizaron campos JSON `defaults` en CR/DX, pero la inspección del flujo real confirmó que no forman parte de `TemplateResponse` ni del editor de informes. El editor usa `sections[].default_text` para contenido inicial (vacío en el catálogo) y `sections[].placeholder` como guía visible. Se retiraron las pruebas que confundían el metadato legado con el contenido efectivo del informe; no se atribuye a este ajuste un cambio funcional de los informes.

- Tanda 142: se refuerza la jerarquía TTE/CMR/MUGA para vigilancia cardio-oncológica; se añaden regresiones para perfusión 1/2 días, MUGA, ATTR con SPECT/cribado monoclonal y viabilidad perfusión/FDG.
- Tanda 141: revisión de terapias con ¹³¹I, ¹⁷⁷Lu-DOTATATE, ²²³Ra y radioembolización ⁹⁰Y; se mantienen separados rastreo diagnóstico, terapia, mapeo MAA, administración y verificación postratamiento. Se refuerza PRRT con última dosis de análogos de somatostatina y radioprotección de fluidos/excretas.

## Revisión crítica posterior al inventario

Las Tandas 89–91 demuestran que «cero UUID pendientes» no significa que no puedan encontrarse errores nuevos: se detectó y separó un paraguas que seguía activo pese a constar revisado. Se mantiene una revisión semántica de plantillas activas, además del control de cobertura por UUID.

## Pendientes clínicos por UUID

**400 UUID permanecen pendientes de segunda pasada semántica**, según el ledger individual. Los pendientes deben revisarse por sus cuatro secciones y fuentes externas; este estado no sustituye validación final ni revisión por especialistas responsables.

## Estado técnico y pendientes de integración

- El CI anterior falló por un contador obsoleto; posteriormente se corrigió para validar el catálogo activo-only.
- Catálogo actual: 425 definiciones activas, 0 inactivas, ocho modalidades, 425 UUID únicos y cuatro secciones válidas.
- Pendiente: ejecutar y verificar la suite backend completa y el build frontend sobre el HEAD final.
- Pendiente: prueba de integración de carga y selección de las 425 plantillas oficiales en una instancia de aplicación.
- Pendiente: revisión visual/funcional del selector en ejecución.
- No se ha realizado merge ni despliegue.

## Reglas para mantener el inventario

1. Cada UUID debe cotejarse en los ocho JSON antes de crear una plantilla.
2. En preproducción, las plantillas oficiales retiradas se eliminan del catálogo distribuido; no mantenerlas como inactivas. Las decisiones y UUID retirados se conservan solo en la auditoría documental.
3. La revisión se registra por UUID y con fuentes externas pertinentes; no se cuentan menciones genéricas como revisión individual.
4. Recalcular totales y UUID revisados desde los archivos, no a partir de cifras copiadas de una tanda anterior.
5. No declarar tests, build, migración o deploy como ejecutados si no se han corrido y verificado.


### Actualización tras Tanda 158 (2026-12-25)
- Segunda pasada semántica completa: **23/425**; pendientes: **402/425**.
- NM: **15/37** completadas y **22/37** pendientes.
- T158: hemangioma hepático con eritrocitos marcados; gammagrafía ósea de cuerpo entero; gammagrafía ósea regional.
- Se mantienen **0/425** validaciones finales independientes y **0/425** aprobaciones clínicas de liberación.
- Próxima tanda: continuar con las plantillas NM pendientes según orden del catálogo; no marcar una plantilla como revisada sin cotejar sus cuatro secciones con fuentes clínicas identificables.


### Actualización tras Tanda 159 (2026-12-25)
- Segunda pasada semántica completa: **25/425**; pendientes: **400/425**.
- NM: **23/37** completadas y **14/37** pendientes.
- T159: renograma dinámico renal y gammagrafía cortical 99mTc-DMSA. Se separan explícitamente los objetivos de perfusión/función/drenaje, se documentan MAG3 frente a DTPA, hidratación, protocolos diuréticos y adquisición postmicción, y se evita diagnosticar obstrucción con T½ aislado. Para DMSA se precisan imágenes a 2–4 h, SPECT selectivo, cálculo de función diferencial según anatomía y distinción de pielonefritis aguda frente a cicatriz (mínimo 6 meses para secuela).
- Fuentes: SNMMI/EANM diuretic renal scintigraphy (2018), ACR–ACNM–SPR renal scintigraphy practice parameter (revisión publicada 2025) y SNMMI/EANM pediatric DMSA guideline update (2022).
- Se corrigió la afirmación histórica «Pendientes clínicos por UUID: Ninguno»: el ledger mantiene 400 UUID pendientes de segunda pasada. No se confunden esos pendientes con validación final.
- Validación final independiente y aprobación clínica para liberación permanecen en **0/425**.


### Actualización tras Tanda 160 (2026-12-25)
- Segunda pasada semántica completa: **28/425**; pendientes: **397/425**.
- NM: **20/37** completadas y **17/37** pendientes.
- T160: SPECT de perfusión cerebral HMPAO/ECD, DaT-SPECT con ¹²³I-ioflupano y gammagrafía paratiroidea con sestamibi. Se diferenciaron las ventanas temporales HMPAO/ECD, los contextos basal/ictal/interictal y reserva cerebrovascular; se precisaron fármacos interferentes, adquisición y límites de cuantificación DaT; se reforzó localización cervical/mediastínica, fases, doble trazador y límites de la gammagrafía paratiroidea.
- Fuentes: ACR–ACNM–SNMMI–SPR brain perfusion SPECT practice parameter; EANM/SNMMI dopaminergic imaging guideline; EMA DaTSCAN product information; ACR–ACNM–SNMMI–SPR parathyroid scintigraphy practice parameter y EANM parathyroid imaging guideline.
- Validación final independiente y aprobación clínica para liberación permanecen en **0/425**. No se declara CI aprobado ni ejecución de tests.

### Actualización tras Tanda 161 (2026-12-25)
- Segunda pasada semántica completa: **31/425**; pendientes: **394/425**.
- NM: **23/37** completadas y **14/37** pendientes.
- T161: leucocitos autólogos marcados, gammagrafía hepatoesplénica con sulfuro coloidal y ¹²³I-MIBG. Se armonizan ventanas ¹¹¹In/HMPAO y umbrales de leucocitos, adquisición reticuloendotelial y límites de defectos focales, preparación/fármacos interferentes y adquisición MIBG.
- Validación final independiente y aprobación clínica para liberación permanecen en **0/425**. La prueba T161 se añadió, pero no se declara ejecutada.


### Actualización tras Tanda 162 (2026-12-25)
- Segunda pasada semántica completa: **34/425**; pendientes: **391/425**.
- NM: **26/37** completadas y **11/37** pendientes.
- T162: rastreo corporal diagnóstico con ¹²³I/¹³¹I, administración terapéutica de ¹³¹I y terapia ¹⁷⁷Lu-DOTATATE. Se separan indicaciones y documentos de rastreo diagnóstico, terapia y rastreo posterapéutico; se incorporan selección por riesgo/respuesta, preparación TSH/yodo, verificación de embarazo/lactancia, dosimetría/actividad neta y radioprotección; para PRRT se precisan selección SSTR, controles analíticos, protección renal con lisina/arginina, secuencia de infusión y seguimiento hematológico/renal/hepático.
- Fuentes: ATA 2025 DTC Management Guidelines (https://pmc.ncbi.nlm.nih.gov/articles/PMC13090833/); ATA 2025 Recommendations 35–38 y 49 (https://journals.sagepub.com/doi/10.1177/10507256251363120); NANETS/SNMMI Procedure Standard for ¹⁷⁷Lu-DOTATATE (https://pmc.ncbi.nlm.nih.gov/articles/PMC12079155/); FDA DailyMed LUTATHERA prescribing information (https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=72d1a024-00b7-418a-b36e-b2cb48f2ab55); EMA LUTATHERA product information (https://www.ema.europa.eu/en/documents/product-information/lutathera-epar-product-information_en.pdf).
- Validación final independiente y aprobación clínica para liberación permanecen en **0/425**. La prueba T162 se añade, pero no se declara ejecutada. CI se comprobará sobre el nuevo HEAD.


### Tanda 163 (2026-12-25)
- Segunda pasada semántica: **110/425**; pendientes **315/425**. NM **35/37**; pendientes NM **2/37**.
- Nueve plantillas revisadas: ²²³Ra; mapeo ⁹⁹ᵐTc-MAA; administración ⁹⁰Y; imagen/dosimetría postratamiento ⁹⁰Y; ganglio centinela; linfedema; gammagrafía ósea trifásica; vaciamiento líquido; vaciamiento dual sólido/líquido. Se precisan seguridad hematológica/medicación de ²²³Ra, posición de catéter y discrepancia MAA/terapia, actividad neta y dosimetría cuantitativa, drenaje linfático, fases óseas y referencias propias de fases gástricas.
- Fuentes: FDA DailyMed XOFIGO (https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=a398400e-bd31-41a9-9696-4f7c06569ede); ACR Radium-223 (https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=47&ReleaseId=2); EANM radioembolization SOP (https://pmc.ncbi.nlm.nih.gov/articles/PMC8589932/); EANM liver radioembolization guideline (https://pmc.ncbi.nlm.nih.gov/articles/PMC8940802/); AAPM MPPG 14.a (https://pmc.ncbi.nlm.nih.gov/articles/PMC10860558/); SNMMI lymphoscintigraphy AUC (https://sites.snmmi.org/common/Uploaded%20files/Web/Clinical%20Practice/Appropriate%20Use%20Criteria/Appropriate%20Use%20Criteria%20for%20Lymphoscintigraphy%201.11.23.pdf); SNMMI Bone Scintigraphy 4.0 (https://snmmi.org/common/Uploaded%20files/Web/Clinical%20Practice/Procedure%20Standards/2023/Bone%20Scintigraphy_UPDATED2024.pdf); ACR GI Practice Parameter (https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=80&ReleaseId=2); SNMMI GI Transit AUC (https://sites.snmmi.org/common/Uploaded%20files/AUC%20Factsheets/GI_Transit_Booklet.pdf).
- Validación independiente y aprobación clínica permanecen en **0/425**. Prueba T163 añadida, no declarada ejecutada.


### Actualización tras Tanda 164 (2026-12-25)
- Segunda pasada semántica completa: **45/425**; pendientes: **380/425**.
- NM: **37/37** completadas; pendientes NM **0/37**.
- T164: gammagrafía tiroidea con ¹²³I y gammagrafía tiroidea con ⁹⁹ᵐTc-pertecnetato. Se revisaron técnica, hallazgos, impresión y recomendaciones de ambas plantillas; se diferenciaron administración oral/IV, ventanas de adquisición, medición RAIU frente a captación de pertecnetato, preparación/exposición a yodo, limitaciones de organificación y correlación ecográfica. Se completaron los resúmenes defaults sin precargar hallazgos.
- Fuentes: ACR–ACNM–SNMMI–SPR Practice Parameter for Thyroid Scintigraphy and Uptake Measurements (https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=60&ReleaseId=2); EANM/SNMMI Practice Guideline for RAIU and Thyroid Scintigraphy (https://snmmi.org/common/Uploaded%20files/Web/Clinical%20Practice/Procedure%20Standards/2019/EANM%20SNMMI%20Radio%20Iodine%20Uptake%20%28RAIU%29%20and%20Scintigraphy.pdf); EANM Technologist's Guide, capítulo 10 (https://eanm.org/wp-content/uploads/2024/06/EANM20_TechGuide_digital.pdf).
- Los dos UUID se marcan REVISADA_Y_CORREGIDA_T164. Validación final independiente y aprobación clínica para liberación permanecen en **0/425**; la prueba de regresión se añadió, pero no se declara ejecutada.


### Actualización tras Tanda 165 (2026-12-25)
- Segunda pasada semántica completa: **50/425**; pendientes: **375/425**.
- CR: **5/117** completadas; 112 pendientes. T165 comprende abdomen supino, erecto, serie abdominal, abdomen pediátrico obstructivo y KUB para seguimiento de cálculos radiopacos.
- Se precisan cobertura y limitaciones de cada proyección, indicación selectiva de vistas con haz horizontal, límites para excluir neumoperitoneo/obstrucción, optimización pediátrica, signos de complicación intestinal y uso de KUB preferentemente para seguimiento de cálculos previamente demostrados como radiopacos.
- Fuentes: ACR–SAR–SPR Practice Parameter for Abdominal Radiography (https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=163&ReleaseId=2); ACR Appropriateness Criteria Suspected Small-Bowel Obstruction (https://acsearch.acr.org/docs/69476/Narrative/); ACR Appropriateness Criteria Abdominal Pain–Child (https://acsearch.acr.org/list/TopicNarrativePdf?topicId=351); ACR Acute Onset Flank Pain–Urolithiasis (https://acsearch.acr.org/docs/69362/Narrative/); EAU Urolithiasis Guidelines (https://uroweb.org/guidelines/urolithiasis/chapter/guidelines).
- Los cinco UUID se marcan REVISADA_Y_CORREGIDA_T165. Validación final independiente y aprobación clínica permanecen en **0/425**; la prueba T165 se añade, no se declara ejecutada.


### Actualización tras Tanda 166 (2026-12-25)
- Segunda pasada semántica completa: **55/425**; pendientes: **370/425**.
- CR: **10/117** completadas; 107 pendientes. T166: antebrazo, ATM, cadera, calcáneo y cistouretrografía miccional (VCUG). Se corrige cobertura obligatoria de codo/muñeca en antebrazo, se preserva la limitación ósea de radiografía ATM, se refuerzan proyecciones seguras de cadera y límites de ángulos calcáneos, y se detalla llenado/fluoroscopia intermitente/fase miccional/postmiccional de VCUG.
- Fuentes: ACR Acute Elbow and Forearm Pain (https://acsearch.acr.org/docs/3195154/Narrative/); AO Surgery Reference, forearm radiographic examination (https://surgeryreference.aofoundation.org/orthopedic-trauma/adult-trauma/forearm-shaft/further-reading/clinical-and-radiographic-examination); AAOMR/AAOP TMJ imaging recommendations (https://pmc.ncbi.nlm.nih.gov/articles/PMC12539345/); ACR Acute Hip Pain 2024 (https://acsearch.acr.org/list/TopicNarrativePdf?topicId=189); Merck Manual/AO calcaneal fracture imaging (https://www.merckmanuals.com/professional/injuries-poisoning/fractures/calcaneal-fractures; https://surgeryreference.aofoundation.org/orthopedic-trauma/adult-trauma/calcaneous/simple-undisplaced-body-fractures/definition); ACR–SPR VCUG Practice Parameter (https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=43&ReleaseId=2).
- Los cinco UUID quedan marcados T166. Validación final independiente y aprobación clínica permanecen en **0/425**; la prueba se añade, no se declara ejecutada.


### Actualización tras Tanda 167 (2026-12-25)
- Segunda pasada semántica completa: **60/425**; pendientes: **365/425**.
- CR: **15/117** completadas; 102 pendientes. T167: clavícula, codo, enema de contraste único, enema de doble contraste y columna completa para escoliosis.
- Se precisan proyecciones cefálicas/serendipity y escalamiento a TC en clavícula medial; alineación y derrame traumático en codo; selección de contraste y omisión de preparación en obstrucción/volvulus para enema único; densidad baritada, distensión y contraindicaciones del doble contraste; campo, postura, PA de baja dosis, mediciones y periodicidad de controles en escoliosis.
- Fuentes: AO clavicle imaging (https://surgeryreference.aofoundation.org/orthopedic-trauma/adult-trauma/clavicle-fractures/further-reading/clinical-and-radiological-examination); RCH clavicle fracture guideline (https://www.rch.org.au/clinicalguide/guideline_index/fractures/clavicle_fractures_emergency_department/); ACR Acute Elbow and Forearm Pain (https://acsearch.acr.org/ACPortal/TopicNarrative?topicId=335); ACR Practice Parameter for Contrast Enema Examination in Adults (https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=9); ACR–SPR–SSR Practice Parameter for Radiography for Scoliosis in Children (https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=44); Scoliosis Research Society positioning guidance (https://www.srs.org/Education/Glossary).
- Cinco UUID marcados REVISADA_Y_CORREGIDA_T167. Validación final independiente y aprobación clínica permanecen en **0/425**; la prueba T167 se añade, no se declara ejecutada.


### Actualización tras Tanda 168 (2026-12-25)
- Segunda pasada semántica completa: **65/425**; pendientes: **360/425**.
- CR: **20/117** completadas; 97 pendientes. T168: columna cervical estática, cervical flexión-extensión, torácica estática, lumbar estática y lumbar flexión-extensión.
- Se refuerza que radiografía cervical no es la prueba inicial para trauma cervical adulto de alto riesgo (TC sin contraste); flexión-extensión cervical no es rutinaria ni excluye lesión ligamentaria aguda. En columna torácica/lumbar se incorporan criterios de selección de imagen y banderas rojas; se evita recomendar radiografía en dolor agudo no complicado. En lumbar dinámica se explicita que no hay umbral universal único y que la excursión limitada no descarta movilidad.
- Fuentes: ACR Acute Spinal Trauma 2024 (https://acsearch.acr.org/docs/69359/Narrative/); ACR Cervical Pain or Cervical Radiculopathy (https://acsearch.acr.org/docs/69426/Narrative/); ACR Thoracic Back Pain 2024 (https://acsearch.acr.org/docs/3195158/Narrative); ACR Low Back Pain (https://acsearch.acr.org/docs/69483/narrative/); NASS Degenerative Lumbar Spondylolisthesis Guideline (https://www.spine.org/Portals/0/assets/downloads/researchclinicalcare/guidelines/spondylolisthesis.pdf); AAPM&R Lumbar Spondylolisthesis (https://now.aapmr.org/lumbar-spondylolisthesis/); PMC review on dynamic lumbar imaging (https://pmc.ncbi.nlm.nih.gov/articles/PMC6335606/).
- Cinco UUID marcados REVISADA_Y_CORREGIDA_T168. Validación final independiente y aprobación clínica permanecen en **0/425**; la prueba T168 se añade, no se declara ejecutada.


### Actualización tras Tanda 169 (2026-12-25)
- Segunda pasada semántica completa: **70/425**; pendientes: **355/425**.
- CR: **25/117** completadas; **92/117** pendientes. T169 comprende columna lumbosacra, costillas, cráneo y cefalometrías lateral y PA.
- Columna lumbosacra: se refuerza el reconocimiento de vértebras transicionales y la numeración contando desde C2 cuando se necesita asignación inequívoca; se limita la radiografía en dolor lumbar agudo no complicado y se especifica selección de TC/RM por pregunta clínica.
- Costillas: se prioriza la radiografía de tórax en trauma menor confinado; vistas costales tienen valor limitado y TC no se recomienda para contar fracturas aisladas de rutina. Se diferencia sospecha patológica y trauma de mayor gravedad.
- Cráneo: se restringe a preguntas óseas seleccionadas y se prohíbe tratarla como prueba para excluir lesión intracraneal; TC sin contraste cuando el algoritmo clínico de trauma indica imagen.
- Cefalometría lateral y PA: se mantienen como plantillas distintas; la lateral se reserva para discrepancias sagitales seleccionadas, sin predicción de crecimiento. La PA se reserva para asimetría/transversal; CBCT de baja dosis es preferida cuando la pregunta tridimensional lo justifica y la PA es alternativa cuando CBCT no está disponible.
- Fuentes: ACR Low Back Pain (https://acsearch.acr.org/docs/69483/narrative/); ACR Rib Fractures (https://acsearch.acr.org/docs/69450/Narrative/); ACR Head Trauma (https://acsearch.acr.org/docs/69481/Narrative); ADA/AAOMR, *Patient selection for dental radiography and cone-beam computed tomography: Clinical recommendations* (https://pmc.ncbi.nlm.nih.gov/articles/PMC13580382/); revisión sobre numeración de vértebras transicionales lumbosacras (https://pmc.ncbi.nlm.nih.gov/articles/PMC7964015/).
- Los cinco UUID se marcan REVISADA_Y_CORREGIDA_T169. Validación final independiente y aprobación clínica permanecen en **0/425**. Se añade prueba de regresión T169, aún no declarada ejecutada.


### Actualización tras Tanda 170 (2026-12-25)
- Segunda pasada semántica completa: **75/425**; pendientes: **350/425**.
- CR: **30/117** completadas; **87/117** pendientes.
- Unión craneocervical: se limita a preguntas óseas/alineación seleccionadas; no se utiliza como cribado de trauma cervical ni para descartar lesión ligamentaria/neural. En trauma con criterios clínicos positivos, TC sin contraste es la modalidad inicial preferida; RM para lesión medular/ligamentaria.
- Dedo(s): se exige identificar cada dedo y articulaciones incluidas; radiografía es inicial en trauma, y si es negativa/equívoca con sospecha persistente se contempla repetición a 10–14 días o TC/RM según lesión.
- DXA central: se corrigen reglas de T-score/Z-score, sitios diagnósticos, exclusión vertebral y comparación por LSC; se impide usar ROI no válida o recomendar tratamiento automáticamente.
- DXA+VFA/TBS: se documentan indicaciones y evaluación visual de VFA, edad/rango válido de TBS, artefactos y prohibición de usar TBS aisladamente o monitorizar su cambio rutinariamente.
- QUS calcáneo: se aclara que el calcáneo es el sitio QUS clínicamente validado; QUS no equivale a DXA central ni la sustituye para decisiones terapéuticas.
- Fuentes: ACR Acute Spinal Trauma 2024 (https://acsearch.acr.org/docs/69359/Narrative/); ACR Acute Hand and Wrist Trauma (https://acsearch.acr.org/docs/69418/Narrative); ISCD Official Adult Positions 2023 (https://iscd.org/official-positions-2023/); ISCD Adult DXA Sample Report 2025 (https://iscd.org/wp-content/uploads/2025/03/US-ADULT-DXA-SAMPLE-REPORT-2025.pdf).
- Los cinco UUID se marcan REVISADA_Y_CORREGIDA_T170. Validación final independiente y aprobación clínica permanecen en **0/425**. Se añade prueba de regresión T170, aún no declarada ejecutada.

### Actualización tras Tanda 171 (2026-12-25)
- Segunda pasada semántica completa: **80/425**; pendientes: **345/425**.
- CR: **35/117** completadas; **82/117** pendientes.
- Discografía: se limita a selección invasiva cuando el resultado pueda cambiar manejo; se exige documentar presión, volumen, velocidad, respuesta concordante y discos control; se explicitan falsos positivos, discitis y límites causales.
- Escápula: se precisan estructuras y extensión glenoidea; TC para fracturas complejas/desplazadas o planificación, y RM cuando la pregunta sea de partes blandas.
- Articulación esternoclavicular: se evita presentar radiografía focal como estudio inicial rutinario de luxación; TC para confirmar/describir desplazamiento y relación mediastínica, con contraste si sospecha vascular.
- Esternón: se explicitan limitaciones de radiografía negativa y papel de TC en trauma significativo/lesión retroesternal o intratorácica.
- Tránsito gastroduodenal: se refuerzan recubrimiento/distensión y documentación de segmentos evaluados; selección de contraste según fuga/perforación y riesgo de aspiración; no inferir histología.
- Fuentes: ACR Practice Parameter for Esophagrams and Upper GI Examinations (https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=46); ACR Acute Shoulder Pain 2024 (https://www.sciencedirect.com/science/article/pii/S1546144025001218); consenso multidisciplinario sobre uso de radiografía (https://pubs.rsna.org/doi/pdf/10.1148/radiol.252309); StatPearls Lumbar Provocative Discography (https://www.ncbi.nlm.nih.gov/books/NBK572119/); NASS Diagnosis & Treatment of Low Back Pain (https://www.spine.org/portals/0/assets/downloads/researchclinicalcare/guidelines/lowbackpain.pdf); revisión sobre discografía provocativa (https://pmc.ncbi.nlm.nih.gov/articles/PMC3097593/).
- Cinco UUID marcados REVISADA_Y_CORREGIDA_T171. Validación final independiente y aprobación clínica permanecen en **0/425**; la prueba T171 se añade, no se declara ejecutada.

### Actualización tras Tanda 172 (2026-12-25)
- Segunda pasada semántica completa: **85/425**; pendientes: **340/425**.
- CR: **40/117** completadas; **77/117** pendientes.
- Esofagograma de contraste único: se refuerza evaluación fluoroscópica del esófago completo, unión GE y motilidad; selección de contraste por fuga/aspiración y distinción frente a videofluoroscopia de deglución modificada.
- Esofagograma bifásico: se separan fase de contraste único y fase mucosa de doble contraste; se documentan cooperación, recubrimiento y distensión; se evita efervescente ante fuga sospechada o contexto reciente de cirugía/trauma sin protocolo específico.
- Escaneograma: se diferencia teleorradiografía AP de pie (longitud y eje mecánico) de scanogram segmentario (medición de longitud, no eje completo); se documentan contracturas, rotación, calibración y límites de medición.
- Mastoides: se deja explícito que la radiografía simple no excluye colesteatoma, erosión ni complicaciones; TC para hueso y RM/DWI para partes blandas/extensión.
- Fémur: se exige cobertura de cadera y rodilla o declarar exclusiones; se condiciona TC/RM a sospecha de fractura oculta/extensión.
- Fuentes: ACR Practice Parameter for Esophagrams and Upper GI Examinations (https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=46); ACR Dysphagia (https://acsearch.acr.org/docs/69471/Narrative); POSNA Leg Length Discrepancy (https://posna.org/physician-education/study-guide/leg-length-discrepancy-(lld)); revisión sistemática de LLD (https://pmc.ncbi.nlm.nih.gov/articles/PMC8687568/); ACR Inflammatory Ear Disease 2024 (https://acsearch.org/list/TopicNarrativePdf?topicId=338); ACR–SPR–SSR Radiography of the Extremities (https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=12); ACR Major Blunt Trauma 2025 (https://www.jacr.org/article/S1546-1440(26)00057-8/pdf).
- Cinco UUID marcados REVISADA_Y_CORREGIDA_T172. Validación final independiente y aprobación clínica permanecen en **0/425**; el test T172 se añade, no se declara ejecutado.


### Actualización tras Tanda 173 (2026-12-25)
- Segunda pasada semántica completa: **90/425**; pendientes: **335/425**.
- CR: **45/117** completadas; **72/117** pendientes.
- Fistulografía/sinografía: se diferencia trayecto con comunicación frente a seno ciego; se limita la inyección y se explicitan sepsis, obstrucción del trayecto y papel diferencial de TC/RM según localización.
- Sialografía: uso seleccionado para enfermedad ductal crónica; contraindicada en sialadenitis aguda; US suele ser primera evaluación y RM/TC complementan según pregunta.
- HSG: ventana folicular temprana, exclusión de embarazo e infección, baja presión, interrupción ante intravasación y cautela con obstrucción proximal por posible espasmo.
- Articulación AC: Zanca 10–15° cefálica; axilar/Alexander para desplazamiento posterior/horizontal; vistas de estrés no rutinarias.
- Hombro: dos vistas ortogonales, Y/axilar/Velpeau según tolerancia; TC/RM/US según fractura oculta o lesión de partes blandas.
- Fuentes: ACR Gastrointestinal Fistulas 2026 (https://www.sciencedirect.com/science/article/pii/S1546144026005661); ACR Anorectal Disease (https://acsearch.acr.org/docs/3102384/Narrative/); RadiologyInfo Fistulogram/Sinogram (https://www.radiologyinfo.org/en/info/fistulogram-sinogram); ESR Core Knowledge Head and Neck Imaging (https://www.myesr.org/app/uploads/2025/05/ESR_Modern_eBook_10.pdf); ACR Practice Parameter for Hysterosalpingography (https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=139); ACR Acute Shoulder Pain 2024 (https://acsearch.acr.org/docs/69433/narrative/); revisión de lesión AC (https://pmc.ncbi.nlm.nih.gov/articles/PMC9940602/).
- Cinco UUID marcados REVISADA_Y_CORREGIDA_T173. Validación final independiente y aprobación clínica permanecen en **0/425**; el test T173 se añade, no se declara ejecutado.


### Actualización tras Tanda 174 (2026-12-25)
- Segunda pasada semántica completa: **95/425**; pendientes: **330/425**.
- CR: **50/117** completadas; **67/117** pendientes.
- Húmero: dos proyecciones ortogonales y cobertura de hombro/codo en ambas cuando sea posible; articulaciones fuera de campo se declaran, no se presumen normales.
- Biopsia percutánea genérica: trayecto seguro, revisión individual del riesgo hemorrágico/antitrombótico, trazabilidad y transporte de muestras; no se fijan umbrales universales de coagulación.
- Drenaje: posición/calibre del catéter, muestras, complicaciones y cuidados; retirada basada en evolución y protocolo, no en un umbral único de débito.
- TIPS: registro de gradiente en sitios anatómicos definidos y tras intervenciones; anestesia/hemodinámica pueden alterar la medición. EASL 2025 recomienda Doppler 4–6 semanas y cada 6 meses; guía norteamericana 2022 no recomienda imagen prealta rutinaria en la mayoría con stent cubierto. Vigilancia individualizada.
- Vertebroplastia: selección/imagen previa, control fluoroscópico de distribución y fugas de cemento, evaluación de éxito clínico mediante dolor y función.
- Fuentes: ACR Acute Shoulder Pain (https://acsearch.acr.org/docs/69433/narrative/); CIRSE Percutaneous Needle Biopsy Guidelines (https://www.ssvir.ch/app/uploads/2018/09/Percutaneous-Needle-Biopsy.pdf); ACR–SIR–SPR Image-Guided Drainage Practice Parameter (https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=2&ReleaseId=2); SIR drainage QI Standards (https://www.sciencedirect.com/science/article/abs/pii/S1051044319310139); EASL TIPS CPG 2025 (https://www.journal-of-hepatology.eu/article/S0168-8278%2825%2900066-2/fulltext); North American TIPS recommendations (https://pmc.ncbi.nlm.nih.gov/articles/PMC8760361/); Baveno VII (https://pmc.ncbi.nlm.nih.gov/articles/PMC11090185/); ACR–SIR vertebral augmentation parameter (https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=161).
- Cinco UUID marcados REVISADA_Y_CORREGIDA_T174. Validación final independiente y aprobación clínica permanecen en **0/425**; el test T174 se añade, no se declara ejecutado.


### Actualización tras Tanda 175 (2026-12-25)
- Segunda pasada semántica completa: **100/425**; pendientes: **325/425**.
- CR: **55/117** completadas; **62/117** pendientes.
- Tránsito de intestino delgado: se documentan imágenes seriadas con hora, tránsito hasta colon, íleon terminal, compresión/rotación y limitaciones; se separa del desafío de contraste para obstrucción y se limita su papel frente a enterografía seccional.
- Mandíbula: se explicita la superioridad de TC maxilofacial en trauma complejo/condilar y el papel limitado de radiografía/panorámica en trauma aislado.
- Mano y muñeca: se separan los territorios evaluados, se especifican las limitaciones de cobertura y las alternativas ante fractura oculta; se completan los objetos `defaults` que faltaban en ambas plantillas, sincronizados con sus cuatro placeholders.
- Mielografía cervical: se amplía la revisión de imagen previa y riesgos del acceso, registro de ruta lumbar frente a C1–C2, contraste intratecal aprobado, valoración individual de anticoagulación/convulsiones y documentación de fluoroscopia frente a TC-mielografía.
- Fuentes: ACR–SPR *Practice Parameter for the Performance of a Contrast Small Bowel Examination* (https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=15&ReleaseId=2); ACR *Crohn Disease* (https://acsearch.acr.org/docs/69470/Narrative/); ACR *Suspected Small-Bowel Obstruction* (https://acsearch.acr.org/docs/69476/Narrative/); ACR *Imaging of Facial Trauma Following Primary Survey* (https://acsearch.acr.org/docs/3179912/Narrative/); ACR *Acute Hand and Wrist Trauma* (https://acsearch.acr.org/docs/69418/Narrative/); ACR–ASNR–SPR *Practice Parameter for Myelography and Cisternography* (https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=64&ReleaseId=2); RadiologyInfo *Myelography* (https://www.radiologyinfo.org/en/info/myelography).
- Cinco UUID marcados REVISADA_Y_CORREGIDA_T175. Validación final independiente y aprobación clínica permanecen en **0/425**; el test T175 se añade, no se declara ejecutado.


### Actualización tras Tanda 176 (2026-12-25)
- Segunda pasada semántica completa: **105/425**; pendientes: **320/425**.
- CR: **60/117** completadas; **57/117** pendientes.
- Pelvis AP: se separan anillo pélvico y caderas, se consignan cobertura/limitaciones y se evita excluir fracturas ocultas; RM/TC según escenario, TC en trauma pélvico de alta energía.
- Pie: se describen alineación de Lisfranc y condiciones de carga; TC/RM ante sospecha persistente de lesión de Lisfranc, tendón o fractura oculta, sin forzar apoyo.
- Rodilla: se delimita serie AP/lateral, carga y túnel intercondíleo; la axial patelofemoral se deriva a plantilla separada. Se incorporan rutas de imagen complementaria según lesión sospechada.
- Rótula: se especifica lateral verdadera y axial según tolerancia, sin forzar flexión en trauma; se diferencia TC para hueso y RM para cartílago/estabilizadores.
- Sacro/cóccix: se aclara el papel limitado de radiografía, TC en trauma de alta energía, RM en sospecha de fractura por insuficiencia, infección o neoplasia, y vistas dinámicas solo en coccigodinia persistente seleccionada.
- Fuentes: ACR Acute Hip Pain 2024 (https://acsearch.acr.org/docs/3082587/Narrative/); ACR Acute Trauma to the Foot (https://acsearch.acr.org/docs/70546/Narrative/); ACR Chronic Knee Pain 2026 (https://acsearch.acr.org/docs/69432/Narrative/); consenso multidisciplinario RSNA/SABR *Optimizing Radiography Utilization* (https://pubs.rsna.org/doi/10.1148/radiol.252309); revisión de imagen patelofemoral (https://www.sciencedirect.com/science/article/pii/S0899707125000683).
- Cinco UUID marcados REVISADA_Y_CORREGIDA_T176. Validación independiente final y aprobación clínica permanecen en **0/425**; test T176 añadido, no declarado ejecutado.


### Actualización tras Tanda 177 (2026-12-25)
- Segunda pasada semántica completa: **110/425**; pendientes: **315/425**.
- CR: **65/117** completadas; **52/117** pendientes.
- Senos paranasales: ACR y AAO-HNS desaconsejan imagen rutinaria en rinosinusitis aguda no complicada; radiografía simple no distingue etiología viral/bacteriana. Se restringe a indicación excepcional y se orienta TC/RM según complicación, masa o planificación quirúrgica.
- Tibia-peroné: se exige cobertura de ambos huesos en toda su longitud y articulaciones adyacentes, o vistas adicionales; se incorpora sospecha de Maisonneuve ante lesión distal/sindesmótica y revisión del peroné proximal.
- Tobillo: se documentan AP/mortaja/lateral, carga real y aplicación clínica apropiada de Ottawa; se precisan límites de radiografía para ligamentos, fractura oculta y sindesmosis, y extensión de imagen para descartar Maisonneuve.
- KUB: se explicita sensibilidad limitada y dependencia de radiopacidad; se reserva su valor principal para comparación/seguimiento de cálculos radiopacos conocidos. Se diferencia de la evaluación inicial de cólico renal, donde TC sin contraste o ecografía según contexto son preferibles.
- Tórax AP portátil: se documentan posición, rotación, inspiración, penetración y dispositivos; se advierte magnificación cardiomediastínica y menor sensibilidad para derrames/neumotórax pequeños en supino.
- Cinco UUID marcados REVISADA_Y_CORREGIDA_T177; cuatro secciones y defaults completos/sincronizados. Validación final independiente y aprobación clínica permanecen en **0/425**; el test T177 se añade, no se declara ejecutado.


### Actualización tras Tanda 178 (2026-12-25)
- Segunda pasada semántica completa: **115/425**; pendientes: **310/425**.
- CR: **70/117** completadas; **47/117** pendientes.
- Tórax PA/lateral: se separan proyecciones y calidad, y se restringe la medición cardiotorácica a PA adecuada, erecta, inspirada y sin rotación.
- Tórax apical lordótica: se define como vista complementaria para vértices superpuestos, no para valoración global; se documentan clavículas por encima de ápices y límites basales/mediastínicos.
- Tórax decúbito: se especifica lado dependiente para derrame y lado sospechoso arriba para neumotórax; se declara limitación para derrame pequeño/loculado y se prioriza ecografía para cuantificación.
- Tórax inspiración/espiración: se restringe a sospecha seleccionada de atrapamiento/obstrucción; se documenta comparación de volúmenes y se explicita que radiografía normal no excluye cuerpo extraño.
- Telecardiograma PA: se documenta distancia larga según protocolo (aprox. 180 cm/72 in), criterios técnicos para medición cardiotorácica y límites para inferir función; lateral permanece como estudio separado.
- Cinco UUID marcados REVISADA_Y_CORREGIDA_T178; cuatro secciones y defaults completos/sincronizados. Validación final independiente y aprobación clínica permanecen en **0/425**; test T178 añadido, no declarado ejecutado.


### Actualización tras Tanda 179 (2026-12-25)
- Segunda pasada semántica completa: **120/425**; pendientes: **305/425**.
- CR: **90/117** completadas; **27/117** pendientes.
- Uretrografía retrógrada: se especifica técnica masculina, oblicua aproximada de 30°, volumen adulto típico según protocolo, contraste no forzado y RUG antes de instrumentación ciega; se distingue de VCUG y de evaluación endoscópica femenina.
- Urografía intravenosa: se documenta que ha sido casi completamente sustituida por TC-urografía en adultos y uro-RM en niños; se limita a escenarios seleccionados y se explicitan indicaciones/limitaciones y seguridad del contraste.
- DICC: se separan cavernosometría funcional y cavernosografía anatómica; se reconoce su uso infrecuente, se evita umbral universal y se desaconseja inferir fuga o indicar tratamiento por parámetro aislado.
- Faloarteriografía: se restringe a pacientes seleccionados considerados para revascularización, típicamente jóvenes con insuficiencia arterial postraumática; no evalúa fuga venosa.
- DSA cerebral: se exige documentar vasos realmente cateterizados, fases, adquisiciones, parámetros de radiación, variantes, territorios no estudiados y comunicación de hallazgos críticos.
- Cinco UUID marcados REVISADA_Y_CORREGIDA_T179; cuatro secciones y defaults completos/sincronizados. Validación final independiente y aprobación clínica permanecen en **0/425**; test T179 añadido, no declarado ejecutado.


### Actualización tras Tanda 180 (2026-12-25)
- Segunda pasada semántica completa: **125/425**; pendientes: **300/425**.
- CR: **80/117** completadas; **37/117** pendientes. DX 5/5, NM 37/37 y PT 3/3 permanecen completas; CT 0/64, MG 0/10, MR 0/83 y US 0/106 siguen pendientes.
- Angiografía carotídea: se limita a indicaciones seleccionadas tras imagen no invasiva; se exige cateterización y territorios reales, cuantificación NASCET cuando aplicable y distinción de near-occlusion.
- Arteriografía espinal: se refuerza documentación de cobertura bilateral/craneocaudal por pedículo, selectividad, fases arterial/venosa y calidad; una fase venosa normal o un estudio parcial no excluyen por sí solos una fístula.
- Arteriografía pulmonar: se reserva para caracterización/planificación de CTEPH y escenarios intervencionistas; se separan hallazgos angiográficos de hemodinámica medida por cateterismo derecho y se distingue de la evaluación inicial de TEP agudo.
- Dacriocistografía: se distinguen técnicas convencional/DS/CT, anatomía luminal y drenaje fisiológico; no se impone umbral universal de tránsito y se incorporan precauciones ante dacriocistitis aguda.
- Órbitas: radiografía se limita a cribado seleccionado de material metálico antes de RM; CT sin contraste es preferida en trauma y una placa negativa no excluye materiales radiolúcidos ni autoriza automáticamente RM ante historia de alto riesgo.
- Fuentes: ACR–ASNR–SIR–SNIS *Practice Parameter for Diagnostic Cervicocerebral Catheter Angiography in Adults* (https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=167&ReleaseId=2); ACR–ASNR–SIR–SNIS *Practice Parameter for Diagnostic Cervicocerebral Catheter Angiography* (https://www.asnr.org/wp-content/uploads/2019/06/CervicoCerebralCathAngio.pdf); IAC *Carotid Stenting Standards* (https://intersocietal.org/wp-content/uploads/2023/07/IACCarotidStentingStandards2022B.pdf); *Spinal Angiogram: A Treacherous Criterion Standard* (https://pmc.ncbi.nlm.nih.gov/articles/PMC7655303/); *Analysis of 30 Spinal Angiograms Falsely Reported as Normal* (https://pmc.ncbi.nlm.nih.gov/articles/PMC7963703/); ISHLT CTEPH consensus (https://www.ishlt.org/docs/default-source/standards-guidelines/2021_consensusdocument_ishlt_ctephmanagement.pdf); Canadian Thoracic Society CTEPH guideline (https://cts-sct.ca/wp-content/uploads/2020/11/Diagnosis-of-chronic-thromboembolic-pulmonary-hypertension_A-CTS-clinical-practice-guideline-update.pdf); *Dacryocystography: From theory to current practice* (https://pubmed.ncbi.nlm.nih.gov/30954539/); ICRI Head and Neck Imaging Guidelines, CT dacryocystography (https://icri.iria.org.in/wp-content/uploads/2022/03/ICRI_HEAD_AND_NECK_IMAGING_GUIDELINES_2020.pdf); AAO *Management of Intraorbital Foreign Bodies* (https://www.aao.org/eyenet/article/management-of-intraorbital-foreign-bodies); *Imaging of Ocular Trauma* (https://www.ncbi.nlm.nih.gov/sites/books/NBK572102/).
- Cinco UUID marcados REVISADA_Y_CORREGIDA_T180; cuatro secciones y defaults completos/sincronizados. Validación final independiente y aprobación clínica permanecen en **0/425**; el test T180 se añade, no se declara ejecutado. La revisión documental no sustituye validación institucional.


### Actualización tras Tanda 181 (2026-12-25)
- Segunda pasada semántica completa: **130/425**; pendientes: **295/425**.
- CR: **85/117** completadas; **32/117** pendientes. DX 5/5, NM 37/37 y PT 3/3 completas; CT 0/64, MG 0/10, MR 0/83 y US 0/106 pendientes.
- Hombro: artrografía directa selectiva para labrum/inestabilidad y escenarios posoperatorios; no se considera prueba rutinaria. Se separa la inyección de artro-RM/TC, se documentan estructuras realmente evaluadas y se advierte que la artrografía convencional no excluye desgarro parcial del manguito.
- Cadera: radiografía como imagen inicial; artro-RM selectiva ante sospecha labral/FAI según contexto, sin asumir que sea superior a RM convencional en todos los casos. Se limita su valor con artrosis moderada-avanzada y se evita diagnosticar CAM/pincer sin imágenes/mediciones apropiadas.
- Rodilla: no se propone artro-RM como estudio inicial o rutinario; se reserva para escenarios seleccionados, especialmente cambios posquirúrgicos meniscales o lesión condral indeterminada si cambia la conducta.
- Tobillo: se evita el uso rutinario; RM/TC sin contraste son preferidas para la mayoría de lesiones osteocondrales, artrosis e impingement. Se exige diferenciar extravasación por trayecto de aguja de comunicación patológica y limitar interpretación a articulación opacificada.
- Muñeca: se documentan compartimentos radiocarpiano, mediocarpiano y radiocubital distal realmente inyectados. La indicación se restringe a sospecha de lesión de ligamentos intrínsecos/CFCT/cartílago; la elección entre RM convencional y artro-RM considera campo magnético (3 T frente a 1,5 T o inferior). Una comunicación intercompartimental aislada no equivale automáticamente a rotura clínicamente significativa.
- Fuentes: SSR, *Guidelines for utilization and performance of direct MR arthrography* (https://pmc.ncbi.nlm.nih.gov/articles/PMC10730654/; https://pubmed.ncbi.nlm.nih.gov/37566148/); ACR *Chronic Shoulder Pain* (https://acsearch.acr.org/docs/3101482/narrative/); ACR *Chronic Hip Pain* (https://acsearch.acr.org/docs/69425/Narrative/); ACR *Chronic Knee Pain* 2026 (https://acsearch.acr.org/docs/69432/Narrative/); ACR *Chronic Ankle Pain* 2026 (https://acsearch.acr.org/docs/69422/Narrative/); ACR *Chronic Hand and Wrist Pain* (https://acsearch.acr.org/docs/69427/Narrative/); RSNA/ACR/ASRT RadiologyInfo *Direct Arthrography* (https://www.radiologyinfo.org/en/info/arthrog).
- Cinco UUID marcados REVISADA_Y_CORREGIDA_T181; estructura y defaults sincronizados. Validación independiente final y aprobación clínica permanecen en **0/425**. El test T181 se añade, no se declara ejecutado; la revisión documental no sustituye validación institucional.


### Actualización tras Tanda 182 (2026-12-25)
- Segunda pasada semántica completa: **135/425**; pendientes: **290/425**.
- CR: **90/117** completadas; **27/117** pendientes. DX 5/5, NM 37/37 y PT 3/3 completas; CT 0/64, MG 0/10, MR 0/83 y US 0/106 pendientes.
- Angiografía de miembro superior: se acota a indicaciones en las que la anatomía vaya a modificar manejo o se planee intervención; se documentan vasos realmente cateterizados hasta mano, runoff, variantes, espasmo y territorios no evaluados. No retrasar reperfusión urgente por imagen no decisiva.
- Angiografía de miembro inferior: se refuerza documentación de inflow, niveles y runoff distal, sincronización del bolus y limitaciones; no realizar cartografía invasiva de PAD cuando no se contempla revascularización.
- Flebografía de miembro superior: dúplex como prueba inicial periférica; CTV/MRV para eje central; catéter para discordancia o intervención. La compresión con abducción puede verse en asintomáticos y no diagnostica por sí sola síndrome de salida torácica.
- Flebografía de miembro inferior: dúplex como estudio inicial de TVP; venografía invasiva selectiva para obstrucción/planificación; reflujo solo si el protocolo dinámico lo evalúa.
- CPRE: se separan canulación, colangiograma, pancreatograma, terapéutica y drenaje final. Se documentan conductos realmente opacificados, intentos, intervenciones y stents. Se incorporan salvaguardas frente a pancreatitis pos-CPRE sin convertir medidas preventivas en órdenes automáticas.
- Fuentes: ACC/AHA 2024 PAD guideline (https://www.jacc.org/doi/full/10.1016/j.jacc.2024.02.013); ACR *Sudden Onset of Cold, Painful Leg* 2023 (https://acsearch.acr.org/docs/3083061/Narrative/); CIRSE *Acute Lower Limb Ischaemia* 2026 (https://link.springer.com/article/10.1007/s00270-026-04622-0); CIRSE *Acute Arterial Upper Limb Ischaemia* 2026 (https://pmc.ncbi.nlm.nih.gov/articles/PMC13841713/); ACR *Suspected Upper Extremity Deep Vein Thrombosis* (https://pubmed.ncbi.nlm.nih.gov/32370975/); ACR *Thoracic Venous Occlusions / SVC Syndrome* (https://acsearch.acr.org/docs/3196043/Narrative); ACR *Suspected Lower Extremity Deep Vein Thrombosis* (https://acsearch.acr.org/docs/69416/Narrative/); ASGE *Post-ERCP Pancreatitis Prevention Strategies* 2023 (https://www.asge.org/docs/default-source/guidelines/asge-guideline-on-post-ercp-pancreatitis-prevention-strategies-summary-2023-february-gie-471d67691d27683997ebff000074820c.pdf); ESGE *Papillary Cannulation and Sphincterotomy Techniques at ERCP* (https://www.esge.com/assets/downloads/pdfs/guidelines/2016_s_0042_108641.pdf); ESGE *ERCP-related Adverse Events* (https://www.esge.com/ercp-related-adverse-events-esge-guideline).
- Cinco UUID marcados REVISADA_Y_CORREGIDA_T182; estructura y defaults sincronizados. Validación independiente final y aprobación clínica permanecen en **0/425**. Test T182 añadido; no se declara ejecutado hasta CI.


### Triage de CI posterior al merge de PR #2 (2026-12-25)

El CI de `main` sobre el merge `7e827754d2ad5752c25a6f3ceed674f8b003ff98` ejecutó 334 pruebas: **299 aprobadas, 35 fallidas y 44 omitidas**. La revisión de los logs muestra que el conjunto no equivale a 35 defectos clínicos independientes:

- **Aserciones desalineadas con el texto/campo actual:** frases equivalentes, diferencias de género/número, abreviaturas en español (RM frente a MRI), nomenclatura Unicode de radiotrazadores, y expectativas en `placeholder` cuando la limitación está en `description`.
- **Errores en las propias aserciones:** typo `nasect` en vez de `NASCET`; pruebas que buscaban expresiones exactas no presentes aunque la salvaguarda semántica sí existía.
- **Contenido que sí se reforzó:** HSG ahora explicita en la impresión que una obstrucción proximal puede ser transitoria por espasmo; la radiografía cefalométrica lateral excluye inferencia PA; rodilla separa la proyección axial patelofemoral; esofagograma monocontraste advierte contra agente efervescente ante fuga/perforación; renograma incluye documentación postmicción/erecta cuando adquirida; PET de infección incorpora el algoritmo de injerto vascular; RM de miocardiopatías explicita que no establece etiología genética.
- **Defaults truncados:** se detectó PRRT con valores `defaults` cortados a mitad de frase. Se reconstruyeron a partir de los cuatro placeholders vigentes y se sincronizaron. También se sincronizaron defaults de las plantillas modificadas en esta corrección.
- **Pruebas ajustadas por semántica:** se cambiaron comprobaciones rígidas para aceptar equivalentes clínicos correctos sin retirar la salvaguarda que se pretende probar.

La rama original `feat/hardcoded-radiology-catalog` sigue siendo la única rama activa de continuación. Los runs intermedios se cancelaron por commits consecutivos; no se interpretan como fallos de pruebas. La ejecución más reciente debe completarse antes de declarar CI verde. No se ha realizado validación clínica independiente ni aprobación institucional.


### Actualización tras Tanda 183 (2026-12-25)
- Segunda pasada semántica: **140/425**; pendientes: **285/425**.
- CR: **95/117** completadas; **22/117** pendientes. DX 5/5, NM 37/37 y PT 3/3 completas; CT 0/64, MG 0/10, MR 0/83 y US 0/106 pendientes.
- PTC diagnóstica: se refuerza selección tras evaluación no invasiva/endoscópica, riesgo hemorrágico e infeccioso, segmentos realmente opacificados y distinción frente a drenaje terapéutico.
- Colangiografía intraoperatoria: se documentan anatomía, variantes, segmentos no opacificados, defectos, fuga y paso duodenal; uso selectivo, sin prometer prevención de lesión biliar por uso rutinario.
- Enteroclisis fluoroscópica: se delimita su uso invasivo y selectivo, la posición de sonda y distensión; CT/MR enterografía son preferibles en muchas preguntas actuales y se evita en pacientes agudos/inestables o intolerantes.
- Cavografía VCS: CT/CTV o MRV/MRA como imagen inicial habitual; catéter para casos seleccionados o intervención. Documentación de braquiocefálicas, VCS, colaterales, dispositivos y gradiente solo si medido.
- Cavografía VCI: documentación de cobertura, variantes, trombo y filtro (posición, inclinación, integridad, penetración y trombo asociado); TC/RM preprocedimiento y cavografía en contexto de intervención/recuperación.
- Fuentes: PTC StatPearls actualizado 2025 (https://www.ncbi.nlm.nih.gov/books/NBK493190/), SIR/JVIR Quality Improvement Guidelines (https://www.jvir.org/article/S1051044310000916/pdf), WSES 2020 bile duct injury guideline (https://link.springer.com/article/10.1186/s13017-021-00369-w), ACR CT/MR Enterography parameter (https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=75&ReleaseId=2), ACR suspected low-grade SBO (https://acsearch.acr.org/docs/69476/Narrative/), ACR Thoracic Venous Occlusions—SVC Syndrome 2025 (https://acsearch.acr.org/docs/3196043/Narrative), ACR IVC filter management (https://acsearch.acr.org/docs/69342/narrative/), ACR Venography practice parameter (https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=1).
- Cinco UUID marcados REVISADA_Y_CORREGIDA_T183; defaults sincronizados; prueba T183 añadida. Validación independiente final y aprobación clínica siguen en **0/425**.


### Actualización tras Tanda 184 (2026-12-25)
- Segunda pasada semántica: **145/425**; pendientes: **280/425**.
- CR: **100/117** completadas; **17/117** pendientes. DX 5/5, NM 37/37 y PT 3/3 completas; CT 0/64, MG 0/10, MR 0/83 y US 0/106 pendientes.
- Arteriografía renal: se delimita a evaluación seleccionada tras pruebas no invasivas equívocas o planificación de intervención; se separa anatomía de repercusión hemodinámica y se evita recomendación automática de stent.
- Arteriografía mesentérica: CTA sin demora como estudio inicial de isquemia mesentérica aguda; DSA para intervención/escenarios seleccionados. Se documentan fases, vasos y territorio; una angiografía negativa no excluye sangrado intermitente.
- Arteriografía celíaca/hepatoesplénica: se documentan variantes hepáticas, ramas realmente cateterizadas, fases, colaterales y territorios no opacificados.
- Cistografía retrógrada: llenado activo, volumen registrado, imágenes de máxima distensión y postdrenaje; prohibido sustituir por contraste IV excretado pasivamente; distinción intraperitoneal/extraperitoneal y de VCUG.
- Nefrostomía inicial: preevaluación hemorrágica/infecciosa, acceso ecoguiado y cáliz objetivo, trayecto seguro, posición/calibre, muestra y drenaje; urgencia de descompresión en obstrucción infectada, sin fecha universal de retirada.
- Fuentes: ACR/SIR renal artery angiography parameter (https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=184&ReleaseId=2); ACR renovascular hypertension criteria (https://acsearch.acr.org/docs/69374/Narrative/); WSES acute mesenteric ischemia 2022 (https://link.springer.com/article/10.1186/s13017-022-00443-x); CIRSE acute/chronic arterial mesenteric ischemia 2025 (https://link.springer.com/article/10.1007/s00270-025-04080-0); AUA Urotrauma Guideline (https://www.auanet.org/documents/Guidelines/PDF/clinical-guidance/Urotrauma.PDF); EAU Urological Trauma (https://uroweb.org/guidelines/urological-trauma/chapter/urogenital-trauma-guidelines); ACR cystography/urethrography practice parameter (https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=78&ReleaseId=2); CIRSE nephrostomy and ureteric stent 2025 (https://link.springer.com/article/10.1007/s00270-025-04328-9).
- Cinco UUID marcados REVISADA_Y_CORREGIDA_T184; defaults sincronizados y prueba T184 añadida. Validación independiente final y aprobación clínica siguen en **0/425**.


## Tanda 185 — drenaje pleural, colecistostomía, cifoplastia, recambio de nefrostomía y revisión de TIPS (2026-12-25)

- **Drenaje pleural percutáneo**: BTS 2023 exige ecografía para procedimientos sobre derrame (salvo emergencia), diferencia aspiración de drenaje continuo, orienta calibres por indicación, fijación del tubo, control radiográfico y vigilancia de dolor/tos por riesgo de edema de reexpansión. Se explicita que el límite orientativo de 1,5 L por intento de aspiración no debe extrapolarse automáticamente a drenaje continuo.
- **Colecistostomía percutánea**: se diferencia de colecistectomía y drenaje biliar. Se documentan ruta transhepática/transperitoneal, anatomía y complicaciones. El consenso JAMA Network Open 2026 favorece mantener el drenaje generalmente 4–6 semanas, colangiografía antes de retirada y 6 semanas o más para trayecto transperitoneal; se marca como consenso contextual, no plazo universal.
- **Cifoplastia con balón**: ACR–ASNR–ASSR–SIR–SNIS incluye indicaciones y contraindicaciones absolutas/relativas; se registran presión/volumen del balón y control fluoroscópico de cemento, con detención ante fuga.
- **Recambio de nefrostomía**: CIRSE 2025 describe intercambio sobre guía, precauciones para evitar hipertensión intrarrenal en pyonefrosis, signos de urgencia y frecuencias orientativas (6–8 semanas iniciales, 8–12 si no hay incrustación; 4–6 en embarazo).
- **Revisión de TIPS**: EASL 2025 y recomendaciones norteamericanas distinguen indicación por Doppler/clínica de revisión rutinaria, exigen venografía y manometría y evitan un umbral único para todas las indicaciones; PPG <12 mmHg se reserva como objetivo de sangrado variceal, y gradientes <8 mmHg se asocian con encefalopatía.

Fuentes: BTS Clinical Statement on Pleural Procedures 2023 (https://thorax.bmj.com/content/78/Suppl_3/s43); JAMA Network Open, Management of Percutaneous Cholecystostomy Drains: A Consensus Statement, 2026 (https://jamanetwork.com/journals/jamanetworkopen/fullarticle/2849946); ACR–ASNR–ASSR–SIR–SNIS Practice Parameter for Vertebral Augmentation (https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=161); CIRSE Standards of Practice on Nephrostomy and Ureteric Stent Placement and Exchange 2025 (https://link.springer.com/article/10.1007/s00270-025-04328-9); EASL Clinical Practice Guidelines on TIPS 2025 (https://easlcampus.eu/sites/default/files/2025-04/EASL_CPG_on_TIPS.pdf); North American Practice-Based Recommendations for TIPS (https://www.cghjournal.org/article/S1542-3565%2821%2900749-7/fulltext).

Se incorporó regresión T185 para las cinco plantillas, separación de protocolos y sincronización de defaults. Estado tras T185: **150/425** segunda pasada semántica; **275/425** pendientes. Validación independiente/aprobación institucional: **0/425**.


## Auditoría de duplicados — 2026-12-25

Se añadió `docs/AUDITORIA_DUPLICADOS_PLANTILLAS.md` con la primera comparación automatizada de los ocho JSON: 425 registros activos, 425 UUID únicos, cero nombres exactamente duplicados tras normalización y cero UUID repetidos. La comparación detectó defaults heredados idénticos en grupos de protocolos MR distintos (cerebro, neuroeje, mano/muñeca, pie/tobillo y mama). Las secciones específicas diferencian esos estudios; por tanto, no se fusionan ni eliminan por compartir defaults. Se añadió regresión de unicidad de nombres normalizados en `test_template_catalog_data.py`. La búsqueda de duplicados semánticos sigue pendiente de revisión clínica individual; no se declara cerrada.



### Actualización tras Tanda 186 (2026-12-25)
- Segunda pasada semántica: **156/425**; pendientes: **269/425**.
- CR: **111/117** completadas; **6/117** pendientes. DX 5/5, NM 37/37 y PT 3/3 completas; CT 0/64, MG 0/10, MR 0/83 y US 0/106 pendientes.
- Mielografía torácica y lumbar: cotejo ACR–ASNR–SPR. Se refuerza revisión de imagen previa, contraste intratecal no iónico aprobado, distribución/cobertura real, distinción entre fluoroscopia y TC-mielografía y no uso rutinario de gadolinio intratecal. Se mantienen separadas por región diana.
- Cavernosometría y cavernosografía: cotejo AUA/EAU. Se enfatiza uso infrecuente/seleccionado, utilidad limitada, distinción entre medición funcional y localización anatómica, y que una vena opacificada aislada no demuestra fuga patológica. Sin tratamiento venoso automático.
- Linfangiografía transpedal e intranodal: cotejo de revisiones de imagen/intervención linfática. La vía intranodal ecoguiada suele preferirse para mapeo central por rapidez; la transpedal conserva un papel selectivo en fugas periféricas/infrainguinales. Se mantienen separadas por acceso y objetivo.
- Fuentes: ACR–ASNR–SPR *Practice Parameter for Myelography and Cisternography* (https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=64); AUA *Erectile Dysfunction Guideline* (https://www.auanet.org/Documents/Guidelines/PDF/ED%20Website%20Final.pdf); EAU *Management of Erectile Dysfunction* (https://uroweb.org/guidelines/sexual-and-reproductive-health/chapter/management-of-erectile-dysfunction); *Lymphatic Imaging: Current Noninvasive and Invasive Techniques* (https://pmc.ncbi.nlm.nih.gov/articles/PMC7394578/); RSNA *Imaging and Interventions for Lymphatic and Lymphatic-related Disorders* (https://pubs.rsna.org/doi/10.1148/radiol.220231); *Outcomes of Intranodal and Modified Intranodal Lymphangiography* (https://pmc.ncbi.nlm.nih.gov/articles/PMC11706833/).
- Se actualizaron seis plantillas y se sincronizaron sus cuatro defaults con los placeholders. Se añadió regresión T186. Validación independiente final y aprobación institucional siguen en **0/425**; CI aún no ejecutado.



### Actualización tras Tanda 187 (2026-12-25)
- Segunda pasada semántica: **162/425**; pendientes: **263/425**.
- CR: **117/117** completadas; **0/117** pendientes. DX 5/5, NM 37/37 y PT 3/3 completas; CT 0/64, MG 0/10, MR 0/83 y US 0/106 pendientes.
- Arteriografía aortoilíaca: cotejo ACC/AHA 2024 PAD; se limita la angiografía invasiva a escenarios donde pueda cambiar la estrategia de revascularización y se exige diferenciar inflow de runoff, sin inferir territorios distales ni gradiente no medido.
- Portografía transesplénica: cotejo de revisiones de acceso portal; se acota a casos seleccionados cuando el acceso transhepático/transyugular sea difícil/no factible y se refuerza cierre/embolización del trayecto y vigilancia hemorrágica.
- PTBD, stent biliar, extracción percutánea de cálculos y colangiografía/recambio: cotejo CIRSE, SIR, ASGE, ACR y SAGES. Se separan drenaje, prótesis, extracción y estudio a través de catéter preexistente; se explicitan alternativas endoscópicas, control de infección, tracto maduro, ramas no drenadas y límites de permeabilidad.
- Fuentes: ACC/AHA 2024 PAD guideline (https://www.jacc.org/doi/full/10.1016/j.jacc.2024.02.013); review of transsplenic access (https://pmc.ncbi.nlm.nih.gov/articles/PMC9671679/); portal vein thrombosis imaging/intervention review (https://pmc.ncbi.nlm.nih.gov/articles/PMC9689990/); CIRSE *Standards of Practice on Percutaneous Transhepatic Cholangiography, Biliary Drainage and Stenting* (https://pubmed.ncbi.nlm.nih.gov/34327586/); SIR *Quality Improvement Standards for Percutaneous Cholecystostomy and Percutaneous Transhepatic Biliary Interventions* (https://www.jvir.org/article/S1051044320305923/pdf); ACR *Radiologic Management of Biliary Obstruction* (https://acsearch.acr.org/docs/69344/Narrative/); SAGES *Management of Choledocholithiasis* (https://www.sages.org/publications/guidelines/clinical-spotlight-review-management-of-choledocholithiasis/); ASGE *Management of Cholangitis* (https://www.asge.org/home/resources/publications/guidelines/asge-guideline-on-the-management-of-cholangitis).
- Se actualizaron seis plantillas y se sincronizaron sus defaults con los placeholders. Se añadió regresión T187. Validación independiente final y aprobación institucional siguen en **0/425**; CI aún no ejecutado.



### Limpieza de defaults duplicados — Tanda 188 (2026-12-25)
- El análisis automatizado global detectó **82/425** plantillas con `defaults` heredados que no coincidían con sus cuatro `sections[].placeholder`: MG 10, MR 54, NM 15, PT 1 y US 2. Este hallazgo es independiente del estado de segunda pasada clínica; no se marca ninguna de estas plantillas como clínicamente revisada por esta detección.
- Se identificaron **seis grupos MR** con defaults heredados idénticos en protocolos distintos: seis protocolos cerebrales; mielopatía vs neuroeje completo; RM hombro vs artro-RM; biopsia mamaria guiada por RM vs RM mamaria unilateral; muñeca vs mano; tobillo vs pie.
- Se sincronizaron los defaults de esos **16 protocolos MR** con sus cuatro placeholders específicos. No se fusionaron ni eliminaron plantillas; se conserva la separación anatómica/técnica/indicación. Se añadió regresión que impide volver a compartir esos defaults genéricos.
- Pendiente: revisar los **66 desajustes restantes** (MG 10, MR 38, NM 15, PT 1, US 2) antes de decidir sincronización, limpieza o retirada de defaults. No asumir que una diferencia entre defaults y placeholders es duplicidad semántica.



### Actualización tras Tanda 189 (2026-12-25)
- Segunda pasada semántica: **167/425**; pendientes: **258/425**.
- CR 117/117, DX 5/5, NM 37/37 y PT 3/3 completas; CT **5/64** completadas; MG 0/10, MR 0/83 y US 0/106 pendientes.
- CT abdomen/pelvis sin contraste para urolitiasis: cotejo ACR 2023; se confirma que es el protocolo inicial apropiado en sospecha de litiasis en escenarios definidos y que no excluye lesión visceral/vascular traumática.
- CT abdominal de fase única: cotejo ACR dolor abdominal; fase seleccionada por pregunta clínica, sin añadir fases ni contraste oral de rutina y sin inferir realce/lavado no adquiridos.
- CT hepática multifásica: cotejo ACR LI-RADS CT/MRI; categoría solo en población de riesgo y con protocolo adecuado.
- CT pancreática multifásica: cotejo ACR PDAC; protocolo dedicado, fase pancreática/portal y relación vascular, sin inferir histología ni resecabilidad fuera de criterios.
- CT renal multifásica: cotejo ACR masa renal indeterminada y Bosniak v2019; caracterización de realce por fases y clasificación Bosniak solo para lesiones quísticas.
- Las cinco plantillas ya tenían cuatro secciones específicas y `defaults: {}`; se registran `REVISADA_SIN_CAMBIOS_T189` y se añade regresión. Validación final independiente/aprobación institucional siguen en **0/425**; CI no ejecutado.
- Fuentes: ACR *Acute Onset Flank Pain—Suspicion of Stone Disease* (https://acsearch.acr.org/docs/69362/Narrative/); ACR *Acute Nonlocalized Abdominal Pain* (https://acsearch.acr.org/docs/69467/Narrative/); ACR *LI-RADS CT/MRI* (https://www.acr.org/Clinical-Resources/Clinical-Tools-and-Reference/Reporting-and-Data-Systems/LI-RADS); ACR *Screening, Locoregional Assessment, and Surveillance of Pancreatic Ductal Adenocarcinoma* (https://acsearch.acr.org/docs/3099847/Narrative); ACR *Indeterminate Renal Mass* (https://acsearch.acr.org/docs/69367/Narrative/).



### Actualización tras Tanda 190 (2026-12-25)
- Segunda pasada semántica: **172/425**; pendientes: **253/425**.
- CR 117/117, CT **10/64**, DX 5/5, NM 37/37 y PT 3/3 completadas; MG 0/10, MR 0/83 y US 0/106 pendientes.
- CCTA: revisión SCCT 2026 y CAD-RADS 2.0; se confirma separación frente a CAC y TAVI, con evaluación segmentaria, carga de placa y limitaciones.
- CAC: revisión de consenso EACVI/ASE/ASNC/SCCT/SCMR; adquisición sin contraste ECG-sincronizada y Agatston; no estimar estenosis ni excluir placa no calcificada.
- TAVI/TAVR: revisión ACR 2023 y consenso SCCT/ESCR; plano anular, área/perímetro, alturas coronarias y accesos iliofemorales; sin asignar prótesis/vía de acceso automáticamente.
- Colono-TC: revisión C-RADS 2023 y versión ACR vigente; limpieza/distensión por segmento, categorías y límites por calidad técnica.
- TC-mielografía: se corrige técnica para exigir revisión previa, contraste intratecal aprobado, distribución homogénea, cortes finos y posiciones/reconstrucciones adecuadas; se aclara que complementa la mielografía fluoroscópica y no equivale a TC simple.
- Fuentes: SCCT CCTA 2026 (https://www.journalofcardiovascularct.com/article/S1934-5925%2826%2900480-6/fulltext); CAD-RADS 2.0 (https://www.jacc.org/doi/full/10.1016/j.jcmg.2022.07.002); EACVI/ASE/ASNC/SCCT/SCMR non-invasive coronary imaging recommendations (https://www.journalofcardiovascularct.com/article/S1934-5925%2822%2900074-0/fulltext); ACR Preprocedural Planning for TAVR 2023 (https://www.jacr.org/article/S1546-1440%2823%2900608-7/pdf); SCCT/ESCR TAVI CT consensus (https://pmc.ncbi.nlm.nih.gov/articles/PMC7160220/); ACR C-RADS (https://www.acr.org/Clinical-Resources/Clinical-Tools-and-Reference/Reporting-and-Data-Systems/C-RADS); C-RADS 2023 update (https://pubmed.ncbi.nlm.nih.gov/38289209/); ACR–ASNR–SPR Myelography/Cisternography parameter (https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=64).
- Se añadieron pruebas T190. Validación independiente final/aprobación institucional permanecen en **0/425**; CI no ejecutado.



### Actualización tras Tanda 191 (2026-12-25)
- Segunda pasada semántica: **177/425**; pendientes: **248/425**.
- CT **15/64** completadas; CR 117/117, DX 5/5, NM 37/37 y PT 3/3 completas; MG 0/10, MR 0/83 y US 0/106 pendientes.
- CT de columna traumática: ACR Acute Spinal Trauma 2024. CT sin contraste para evaluación ósea en escenarios indicados; RM como modalidad siguiente ante sospecha de lesión ligamentosa, medular o radicular; CTA vascular es protocolo separado.
- CT degenerativa de columna: ACR Cervical Pain/Radiculopathy 2024. Se elimina el requisito universal de grosor de 1 mm/adquisición en carga y se diferencia evaluación ósea CT de tejidos blandos, médula y raíces por RM.
- CT espectral de cráneo: AAPM TG291. Mapas de yodo y VNC son herramientas complementarias; no equivalen universalmente a una adquisición basal ni sustituyen angio-TC/CTV.
- CTP de ictus: AHA/ASA 2026. Se explicita selección por escenario, no retrasar reperfusión, documentar software/umbrales y advertir truncamiento de curvas; no se fijan parámetros universales ni se decide elegibilidad por CTP aislada.
- TC cráneo sin contraste: ACR Head Trauma. Interpretación según riesgo/criterios clínicos; no es cribado universal de trauma leve de bajo riesgo y no sustituye CTA/CTV cuando se sospecha lesión vascular.
- Fuentes: ACR Acute Spinal Trauma (https://acsearch.acr.org/docs/69359/Narrative/); ACR Cervical Pain or Cervical Radiculopathy (https://acsearch.acr.org/docs/69426/Narrative/); AAPM TG291 Principles and Applications of Multienergy CT (https://aapm.onlinelibrary.wiley.com/doi/10.1002/mp.14157); AHA/ASA 2026 Early Management of Acute Ischemic Stroke (https://www.ahajournals.org/doi/full/10.1161/STR.0000000000000513); AHA Automated Brain Perfusion Imaging Pearls and Pitfalls (https://www.ahajournals.org/doi/pdf/10.1161/strokeaha.121.035049); ACR Head Trauma (https://acsearch.acr.org/docs/69481/Narrative/).
- Se añadieron pruebas T191. Validación independiente final y aprobación institucional permanecen en **0/425**; CI no ejecutado.



### Actualización tras Tanda 192 (2026-12-25)
- Segunda pasada semántica: **182/425**; pendientes: **243/425**.
- CT **20/64** completadas; CR 117/117, DX 5/5, NM 37/37 y PT 3/3 completas; MG 0/10, MR 0/83 y US 0/106 pendientes.
- TC cráneo simple + postcontraste: reforzada como protocolo excepcional con justificación explícita; ACR no respalda TC craneal sin y con contraste como estudio inicial rutinario; RM suele ser preferible para caracterización intracraneal. No sustituye CTA/CTV.
- TC cráneo postcontraste aislada: fase y retardo adaptados a indicación; no asumir TC simple previa ni añadirla rutinariamente; no sustituye CTV/MRV para trombosis venosa.
- TC maxilofacial sin contraste: se mantiene como protocolo de trauma/fractura. ACR considera apropiada TC sin contraste; contraste no mejora detección de lesión ósea.
- TC maxilofacial con contraste: protocolo distinto para infección/masa; se detallan espacios profundos, absceso, extensión y relaciones con vía aérea/órbita.
- TC cuello con contraste: se explicita fase venosa/tejidos blandos, cobertura y evaluación ganglionar/abscesos; no confundir con CTA ni inferir permeabilidad vascular.
- Fuentes: ACR Altered Mental Status (https://acsearch.acr.org/list/TopicNarrativePdf?topicId=271#page=7); ACR Imaging of Facial Trauma (https://acsearch.acr.org/docs/3179912/Narrative/); ACR CT Extracranial Head and Neck Practice Parameter (https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=169&ReleaseId=2); ACR Neck Mass/Adenopathy (https://acsearch.acr.org/docs/69504/Narrative/).
- Pruebas T192 añadidas. Validación independiente final y aprobación institucional permanecen en **0/425**; CI no ejecutado.



### Actualización tras Tanda 193 (2026-12-25)
- Segunda pasada semántica: **187/425**; pendientes: **238/425**.
- CT **25/64** completadas; CR 117/117, DX 5/5, NM 37/37 y PT 3/3 completas; MG 0/10, MR 0/83 y US 0/106 pendientes.
- Planificación articular: se eliminó un paquete universal de mediciones; la articulación, método y referencias dependen de la intervención y deben especificarse.
- Enterografía: se alineó con ACR Crohn Disease/CTE; contraste neutro y distensión adecuada, con volúmenes/tiempos de referencia no impuestos como universales; se separa de TC abdomen-pelvis rutinaria.
- Peñascos: ACR–ASNR–SPR; reconstrucciones óseas axiales/coronales/oblicuas ≤1 mm; contraste reservado para complicación de mastoiditis, neoplasia o sospecha vascular; eliminado default de ausencia de complicaciones intracraneales.
- Mediastino: ACR; TC con o sin IV según pregunta; se desaconseja rutina sin y con contraste; MRI para lesiones indeterminadas.
- Pelvis: fase única seleccionada; se explicita cobertura real y no extrapolar al abdomen; CTA/CTV y protocolos multifásicos son distintos.
- Fuentes: ACR CTE (https://acsearch.acr.org/docs/69470/Narrative/); ACR CT Extracranial Head and Neck Practice Parameter (https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=169&ReleaseId=2); ACR Imaging of Mediastinal Masses (https://acsearch.acr.org/docs/3157912/Narrative/); ACR Practice Parameter CT (https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=168); ACR Acute/Chronic Pelvic Pain (https://acsearch.acr.org/docs/3102398/Narrative/).
- Pruebas T193 añadidas. Validación independiente final y aprobación institucional permanecen en **0/425**; CI no ejecutado.

### Actualización tras Tanda 194 (2026-12-25)
- Segunda pasada semántica: **192/425**; pendientes: **233/425**.
- CT **30/64** completadas; CR 117/117, DX 5/5, NM 37/37 y PT 3/3 completas; MG 0/10, MR 0/83 y US 0/106 pendientes.
- TC pelvis sin contraste: se explicitan cobertura e indicación; no caracterizar masas, perfusión, infección o vasos con un protocolo simple ni declarar normalidad de órganos no evaluables.
- TC ósea de base de cráneo/silla: se limita a detalle/remodelación ósea; no diagnosticar ni excluir microadenoma por CT ósea. RM selar dedicada para la pregunta hipofisaria cuando factible.
- TC senos paranasales: ACR Sinonasal Disease; sin imagen rutinaria en rinosinusitis aguda no complicada; TC sin contraste para enfermedad crónica/recurrente y planificación; contraste/RM si complicaciones o masa. Se retiraron afirmaciones de normalidad orbitaria/intracraneal no demostrables.
- Uro-TC: AUA/SUFU Microhematuria amended 2025 y ACR Hematuria; indicación estratificada por riesgo, fases excretoras según protocolo y documentación de segmentos no opacificados; CTU no universal y cistoscopia no sustituible por CT.
- Pared torácica/malla: ACR CT Practice Parameter; masa/infección, trauma óseo y complicaciones de material requieren objetivos distintos; contraste, cobertura y 3D se seleccionan según pregunta.
- Fuentes: ACR Acute Pelvic Pain (https://acsearch.acr.org/docs/69503/Narrative/); ACR Neuroendocrine Imaging (https://acsearch.acr.org/docs/69485/Narrative/); Pituitary Society incidentaloma consensus 2025 (https://www.nature.com/articles/s41574-025-01134-8); ACR Sinonasal Disease (https://acsearch.acr.org/docs/69502/Narrative/); AUA/SUFU Microhematuria Guideline amended 2025 (https://www.auanet.org/documents/Guidelines/PDF/2025%20Guidelines/MH%20Unabridged%2002.2025FINAL3-1.pdf); ACR Hematuria (https://acsearch.acr.org/docs/69490/Narrative/); ACR CT Practice Parameter (https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=168).
- Prueba de regresión T194 añadida. No se afirma ejecución local/CI: pendiente de ejecutar. Validación independiente final y aprobación institucional permanecen en **0/425**.

### Actualización tras Tanda 195 (2026-12-25)
- Segunda pasada semántica: **197/425**; pendientes: **228/425**.
- CT **35/64** completadas; CR 117/117, DX 5/5, NM 37/37 y PT 3/3 completas; MG 0/10, MR 0/83 y US 0/106 pendientes.
- TC de tórax en trauma: ACR Major Blunt Trauma 2025; en trauma mayor estable con sospecha torácica, TC con contraste IV/CTA según pregunta; sin contraste no excluye lesión vascular; TC no determina taponamiento fisiológico.
- Cribado pulmonar LDCT: ACR Lung-RADS **v2026**, publicado el 30-11-2026; actualizados medición, crecimiento, categorías y conducta. Se separa de nódulo incidental y TC diagnóstica.
- Nódulo incidental: Fleischner 2017 solo en población elegible; excluir cribado, cáncer conocido e inmunosupresión; no asignar Lung-RADS fuera del programa.
- HRCT EPID/vía aérea: ATS/ERS/JRS/ALAT 2022; series espiratoria/prono según pregunta; no informar series no adquiridas ni asignar patrón UIP fuera de criterios/contexto.
- TC tórax convencional: delimitada frente a HRCT, LDCT de cribado, seguimiento de nódulos y CTA; límites de evaluación vascular sin contraste.
- Fuentes: ACR Major Blunt Trauma Update 2025 (https://www.jacr.org/article/S1546-1440%2826%2900057-8/pdf); ACR Lung-RADS v2026 (https://www.acr.org/Clinical-Resources/Clinical-Tools-and-Reference/Reporting-and-Data-Systems/Lung-RADS); ACR Lung-RADS v2026 release (https://www.acr.org/News-and-Publications/Media-Center/2026/lung-rads-v2026-advances-lung-cancer-detection); Fleischner Society 2017 (https://pubs.rsna.org/doi/10.1148/radiol.2017161659); ATS/ERS/JRS/ALAT IPF/PPF guideline 2022 (https://pmc.ncbi.nlm.nih.gov/articles/PMC9851481/); ACR–SABI–SPR–STR Thoracic CT Practice Parameter (https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=13&ReleaseId=2).
- Prueba de regresión T195 añadida. Validación independiente final y aprobación institucional permanecen en **0/425**; CI no ejecutado localmente.

### Actualización tras Tanda 196 (2026-12-25)
- Segunda pasada semántica: **202/425**; pendientes: **223/425**.
- CT **40/64** completadas; CR 117/117, DX 5/5, NM 37/37 y PT 3/3 completas; MG 0/10, MR 0/83 y US 0/106 pendientes.
- TC tórax con contraste: fase venosa para pleura/mediastino/pared según indicación; CTA pulmonar/aórtica es protocolo distinto; no excluir TEP en estudio no temporizado para arteria pulmonar. ACR señala que CTA de TEP no sustituye la fase venosa para enfermedad pleural.
- TC oncológica torácica: RECIST 1.1 solo en evaluación formal con selección de lesiones diana/no diana y técnica comparable; hasta 5 lesiones diana totales y máximo 2 por órgano. Deauville corresponde a PET, no a TC anatómica.
- CTA aortoilíaca/femoropoplítea: delimitar cobertura real y runoff; documentar opacificación y artefacto por calcificación. CTA/MRA/duplex se utilizan para anatomía cuando se considera revascularización; no cartografiar por rutina si no cambia manejo.
- CTA aorta abdominal nativa: medición externa a externa ortogonal al eje central; separar aneurisma nativo de vigilancia post-EVAR. ACR 2025/2026 destaca evaluación de toda la aorta en pacientes de novo para tratamiento cuando no hay imagen previa.
- CTA aorta torácica: ECG-gating para raíz/ascendente cuando necesario, mediciones ortogonales reproducibles y límites de cobertura explícitos; Stanford solo si la relación con aorta ascendente está evaluada.
- Fuentes: ACR Suspected Acute Aortic Syndrome (https://acsearch.acr.org/docs/69402/narrative/); ACR Lower Extremity Arterial Claudication-Imaging Assessment for Revascularization (https://acsearch.acr.org/docs/69411/Narrative/); ACC/AHA PAD Guideline 2024 (https://www.jacc.org/doi/full/10.1016/j.jacc.2024.02.013); RECIST 1.1 EORTC (https://recist.eortc.org/recist-1-1/); ACR Pleural Disease / chest wall imaging (https://acsearch.acr.org/list/TopicNarrativePdf?topicId=106); ACR AAA or Dissection Planning and Follow-Up Update 2025 (https://www.jacr.org/article/S1546-1440%2826%2900077-3/pdf); ACR AAA/Dissection 2026 (https://acsearch.acr.org/docs/70548/narrative/); ACC/AHA Aortic Disease Guideline 2022 (https://www.ahajournals.org/doi/full/10.1161/CIR.0000000000001106); SVS Abdominal Aortic Aneurysm (https://vascular.org/pmg/vascular-conditions/abdominal-aortic-aneurysms).
- Prueba de regresión T196 añadida. Validación independiente final y aprobación institucional permanecen en **0/425**; CI pendiente de resultado.

### Actualización tras Tanda 197 (2026-12-25)
- Segunda pasada semántica: **207/425**; pendientes: **218/425**.
- CT **45/64** completadas; CR 117/117, DX 5/5, NM 37/37 y PT 3/3 completas; MG 0/10, MR 0/83 y US 0/106 pendientes.
- CTA supraaórtica: NASCET para estenosis de carótida interna extracraneal solo cuando medible; registrar arco, cuello y segmentos intracraneales realmente cubiertos.
- CTA cerebral: delimitada como angiografía arterial; no calcular ASPECTS ni excluir hemorragia con CTA aislada; CTV/MRV para trombosis venosa.
- CTPA: temporización a arterias pulmonares y conclusión limitada a ramas/segmentos diagnósticos; se incorporó el principio de ACR de no solicitar imagen en pacientes de baja/intermedia probabilidad con D-dímero negativo, según contexto.
- CTA pelvis/ilíacas: no extrapolar permeabilidad a ejes femoropoplíteos o runoff distal no adquiridos; CTA anatómica ligada a una pregunta de revascularización.
- CTA mesentérica: fase arterial y venosa portal según protocolo; correlacionar vasos y signos de isquemia intestinal; no confundir con estudio renal.
- Fuentes: ACR Cerebrovascular Diseases–Stroke and Stroke-Related Conditions 2024 (https://acsearch.acr.org/docs/3149012/Narrative); ACR Suspected Pulmonary Embolism (https://acsearch.acr.org/docs/69404/narrative/); ACR Imaging of Mesenteric Ischemia (https://acsearch.acr.org/docs/70909/Narrative/); ACR Lower Extremity Arterial Claudication-Imaging Assessment for Revascularization (https://acsearch.acr.org/docs/69411/Narrative/); ACC/AHA PAD Guideline 2024 (https://www.jacc.org/doi/full/10.1016/j.jacc.2024.02.013).
- Prueba de regresión T197 añadida. Validación independiente final y aprobación institucional permanecen en **0/425**; CI no se declara verde hasta resultado de Actions.

### Actualización tras Tanda 198 (2026-12-25)
- Segunda pasada semántica: **212/425**; pendientes: **213/425**.
- CT **50/64** completadas; CR 117/117, DX 5/5, NM 37/37 y PT 3/3 completas; MG 0/10, MR 0/83 y US 0/106 pendientes.
- CBCT dentoalveolar: AAE/AAOMR 2025; no screening ni uso rutinario, FOV limitado y resolución/voxel según pregunta; estructuras neurovasculares y medidas anatómicas descritas sin certificar aptitud para implante ni inferir vitalidad.
- CBCT maxilar/senos: para anatomía ósea dento-sinusal focal; limitada en tejidos blandos, complejo ostiomeatal y extensión extrasinusal. No equivale a CT de senos/CT maxilofacial cuando la pregunta es ORL extensa, masa o complicación.
- CBCT ATM: para hueso (degeneración, anomalías, trauma); MRI para disco, derrame, sinovitis y otros tejidos blandos. Posiciones abierta/cerrada solo si adquiridas.
- CTA renal: ACR Renovascular Hypertension revisada 2026: CTA abdominal con contraste suele ser apropiada en sospecha inicial con función renal normal; no apropiada en sospecha inicial con eGFR <30 ml/min/1,73 m², donde Doppler/MRA son alternativas usuales. No atribuir hipertensión ni indicar revascularización por estenosis anatómica aislada.
- CTV intracraneal: temporización venosa; diferenciar trombosis de hipoplasia/asimetría, granulaciones aracnoideas y artefacto de mezcla. Conclusión solo en segmentos diagnósticos; CTV y MRV son alternativas para sospecha de trombosis de senos durales.
- Fuentes: AAE/AAOMR Endodontics CBCT Joint Position Statement 2025 (https://www.oooojournal.net/article/S2212-4403%2825%2901213-1/fulltext); AAOMR Dental Implantology CBCT position paper (https://aaomr.org/common/Uploaded%20files/Position%20Papers/aaomr_implants_position_paper.pdf); ACR Sinonasal Disease (https://acsearch.acr.org/docs/69502/narrative); AAOMR/AAOP TMJ Imaging Position Statement 2023 (https://pmc.ncbi.nlm.nih.gov/articles/PMC12539345/); ADA/AAOMR patient selection recommendations 2025 (https://www.sciencedirect.com/science/article/pii/S2212440325013252); ACR Renovascular Hypertension revised 2026 (https://acsearch.acr.org/docs/69374/Narrative/); ACR Cerebrovascular Disease—suspected dural venous sinus thrombosis (https://acsearch.acr.org/docs/69478/narrative/).
- Prueba de regresión T198 añadida. Validación independiente final y aprobación institucional permanecen en **0/425**; CI pendiente de resultado.

### Actualización tras Tanda 199 (2026-12-25)
- Segunda pasada semántica: **217/425**; pendientes: **208/425**.
- CT **55/64** completadas. CR 117/117, DX 5/5, NM 37/37 y PT 3/3 completas; MG 0/10, MR 0/83 y US 0/106 pendientes.
- Prótesis articular: radiografía inicial; TC sin contraste para aflojamiento, desgaste/osteólisis o fractura cuando aporta información. La evidencia ACR consultada es específica para artroplastia de cadera; no se extrapola como regla universal a toda articulación. TC no excluye infección periprotésica.
- Órbita traumática sin contraste: cortes finos; TC orbitarias para trauma directo localizado, TC maxilofacial cuando hay sospecha de lesiones faciales asociadas. TC no descarta lesión del globo ocular.
- Órbita infecciosa/masa con contraste: separar celulitis preseptal/postseptal, flemón y absceso; evaluar seno cavernoso solo con cobertura/opacificación adecuadas. MRI complementa para tejidos blandos/ápice/extensión intracraneal.
- Hombro y codo: radiografías como evaluación inicial. TC sin contraste para caracterizar fracturas conocidas/seleccionadas o sospecha de fractura oculta; no atribuir evaluación de manguito, labrum o ligamentos a CT.
- Fuentes: ACR Imaging After Total Hip Arthroplasty (https://acsearch.acr.org/docs/3094200/narrative); ACR Orbits, Vision, and Visual Loss (https://acsearch.acr.org/docs/69486/Narrative); ACR Acute Shoulder Pain revised 2024 (https://acsearch.acr.org/docs/, topic 91; https://acsearch.acr.org/list/TopicNarrativePdf?topicId=91); ACR Acute Elbow and Forearm Pain (https://acsearch.acr.org/docs/3195154/Narrative/).
- Prueba de regresión T199 añadida. Validación independiente final y aprobación institucional siguen **0/425**; CI aún sin resultado final.

### Actualización tras Tanda 200 (2026-12-25)
- Segunda pasada semántica: **222/425**; pendientes: **203/425**.
- CT **60/64** completadas; quedan 4 CT para completar la segunda pasada.
- Muñeca: radiografía inicial; CT sin contraste caracteriza fracturas intraarticulares/alineación; MRI para fractura oculta y TFCC/ligamentos. No declarar integridad ligamentaria por CT.
- Mano: radiografía inicial; CT no rutinaria para fracturas agudas simples de metacarpianos/falanges; reservar para fractura compleja o luxofractura carpometacarpiana. MRI/US para tejidos blandos.
- Cadera: radiografía inicial; ante sospecha persistente con radiografías negativas/equívocas, CT sin contraste o MRI; si persiste sospecha tras CT negativa, MRI. La TC focal de cadera no evalúa pelvis completa.
- Rodilla: CT para anatomía ósea de fractura de meseta tibial y planificación; MRI para fractura oculta y lesiones meniscales/ligamentarias adicionales. No inferir estabilidad de tejidos blandos por CT.
- Tobillo: selección inicial por Ottawa Ankle Rules y radiografía según criterios; CT para fractura compleja/osteocondral y alineación; MRI para lesión ligamentaria u osteocondral oculta.
- Fuentes: ACR Acute Hand and Wrist Trauma (https://acsearch.acr.org/docs/69418/Narrative); ACR Acute Hip Pain revised 2024 (https://acsearch.acr.org/list/TopicNarrativePdf?topicId=189); ACR Acute Trauma to the Knee (https://acsearch.acr.org/docs/69419/narrative/); ACR Acute Trauma to the Ankle (https://acsearch.acr.org/docs/69436/Narrative/).
- Prueba de regresión T200 añadida. Validación independiente final y aprobación clínica institucional siguen **0/425**. No se atribuye ejecución local ni CI verde sin evidencia.


### Actualización tras Tanda 201 (2026-12-25)
- Segunda pasada semántica: **226/425**; pendientes: **199/425**.
- CT **64/64** completadas en segunda pasada. CR 117/117, DX 5/5, NM 37/37 y PT 3/3 completas; MG 0/10, MR 0/83 y US 0/106 pendientes.
- TC de pie: ACR Acute Trauma to the Foot; radiografías iniciales; CT sin contraste o MRI tras radiografías normales/equívocas cuando persiste sospecha de Lisfranc/fractura oculta. CT ósea no determina estabilidad ligamentaria.
- Post-EVAR: ACR AAA/Dissection Update 2025; CTA abdomen/pelvis evalúa endofuga, saco y dispositivo; fases según indicación y protocolo, considerar volumen además de diámetro; alternativas no ionizantes/contraste adaptadas a función renal. No imponer calendario automático.
- Trauma aórtico torácico: ACR Major Blunt Trauma Update 2025; CTA arterial para lesión aórtica/grandes vasos, no TC simple; documentar cobertura/calidad y clasificar grado SVS solo si morfología suficiente.
- Trauma abdomen/pelvis: ACR Major Blunt Trauma Update 2025; fase portovenosa con contraste IV en trauma contuso estable; arterial/CTA, excretora o cistografía retrógrada según sospecha; evitar contraste oral rutinario que retrase diagnóstico.
- Fuentes: ACR Acute Trauma to the Foot (https://acsearch.acr.org/docs/70546/Narrative/); ACR AAA/Dissection Interventional Planning and Follow-Up Update 2025 (https://acsearch.acr.org/docs/70548/narrative/; https://www.jacr.org/article/S1546-1440%2826%2900077-3/pdf); SVS AAA follow-up (https://vascular.org/node/87); ACR Major Blunt Trauma Update 2025 (https://acsearch.acr.org/docs/3102405/Narrative/).
- Prueba de regresión T201 añadida. Validación independiente final y aprobación clínica institucional siguen **0/425**; no declarar CI verde sin resultado de Actions.


### Actualización tras Tanda 202 (2026-12-25)
- Segunda pasada semántica: **231/425**; pendientes **194/425**.
- MG: **5/10** revisadas; galactografía, DBT, mamografía de cribado, CNB estereotáxica/DBT y mamografía postratamiento.
- Galactografía: ACR Evaluation of Nipple Discharge 2022 no la recomienda como imagen inicial; mamografía/DBT diagnóstica y ecografía son el estudio inicial según edad. Se conserva como procedimiento selectivo, no como primera línea ni como test que excluya malignidad.
- DBT: se separa de mamografía 2D y CEM; la indicación de tamizaje o diagnóstico debe quedar explícita. Mamografía de cribado se limita a pacientes asintomáticas; síntomas/hallazgos pasan a diagnóstico.
- CNB: se especifica aguja de corte y se diferencia de VAB; exige verificación de diana, espécimen para calcificaciones, marcador cuando proceda y concordancia radiológico-patológica.
- Postratamiento: distingue cirugía conservadora/radioterapia de mastectomía total y cirugía benigna; no presupone mamografía ipsilateral tras mastectomía total ni un intervalo fijo universal.
- Defaults heredados eliminados en las cinco plantillas: se conservan placeholders clínicos para evitar texto normal predeterminado inseguro.
- Fuentes: ACR BI-RADS v2025 (https://www.acr.org/Clinical-Resources/Clinical-Tools-and-Reference/Reporting-and-Data-Systems/BI-RADS); ACR Evaluation of Nipple Discharge (https://acsearch.acr.org/docs/3099312/Narrative/); ACR Practice Parameter for Screening and Diagnostic Mammography (https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=8); ACR Stereotactic/Tomosynthesis-Guided Breast Interventional Procedures (https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=65); ACR Imaging after Breast Surgery (https://acsearch.acr.org/docs/3178300/Narrative/); ASCO Breast Cancer Follow-Up and Surveillance After Primary Treatment 2026 (https://ascopubs.org/doi/10.1200/JCO-26-01700).
- Test de regresión T202 añadido. Validación independiente final y aprobación clínica institucional siguen **0/425**.


### Actualización tras Tanda 203 (2026-12-25)
- Segunda pasada semántica: **236/425**; pendientes **189/425**.
- MG **10/10** completadas en segunda pasada; modalidades completas ahora CR 117/117, CT 64/64, DX 5/5, MG 10/10, NM 37/37 y PT 3/3. MR 0/83 y US 0/106 permanecen pendientes.
- VAB: diferenciada de CNB; documentación de diana, dispositivo/calibre, muestras, radiografía de especímenes para calcificaciones, marcador y concordancia. No asumir adecuación por cantidad de muestras.
- Mamografía diagnóstica: síntomas/hallazgos y seguimiento diagnóstico; vistas suplementarias y DBT solo si efectivamente adquiridas; BI-RADS final, BI-RADS 0 solo si la evaluación está incompleta y categoría 6 solo con malignidad confirmada.
- CEM: separa imágenes de baja energía de recombinadas; documenta agente/volumen/velocidad/tiempos/riesgos; no impone dosis/tiempo universal ni interpreta ausencia de realce como exclusión absoluta de cáncer. Biopsia guiada por US si correlato o por CEM donde esté disponible.
- Proyecciones adicionales: se conserva registro para documentar compresión focal, magnificación, tangencial, roll y CC exagerada; se clasifica como adquisición auxiliar del work-up, no necesariamente estudio independiente.
- Eklund: se reclasifica conceptualmente como técnica complementaria en mamografía con implantes; mamografía evalúa tejido nativo y no descarta rotura intracapsular. ACR Implant Evaluation 2025 orienta US/MRI sin contraste según escenario.
- Se eliminaron defaults prellenados en las cinco plantillas pendientes de MG; cuatro secciones con placeholders y sin default_text.
- Fuentes: ACR Practice Parameter Screening and Diagnostic Mammography (https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=8); ACR Practice Parameter for Performance of CEM (https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=114); ACR Breast Implant Evaluation revised 2025 (https://acsearch.acr.org/docs/3100728/Narrative/); ACR Stereotactic/Tomosynthesis-Guided Breast Interventional Procedures (https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=65); ACR BI-RADS v2025 (https://www.acr.org/Clinical-Resources/Clinical-Tools-and-Reference/Reporting-and-Data-Systems/BI-RADS).
- Test de regresión T203 añadido. Validación independiente final y aprobación clínica institucional siguen **0/425**.


### Actualización tras Tanda 204 (2026-12-25)
- Segunda pasada semántica: **241/425**; pendientes **184/425**.
- MR: **5/83** revisadas en esta tanda; 78 pendientes. Las 6 modalidades ya completadas (CR, CT, DX, MG, NM, PT) permanecen sin pendientes de segunda pasada; US 0/106.
- MRCP: se mantiene como colangiografía dedicada; secuencias T2 fuertemente ponderadas 2D/3D y contraste IV solo cuando la pregunta incluye masa, inflamación o complicación. Se evita extender el informe a LI-RADS o caracterización pancreática dedicada.
- ATM: se retiran defaults que asumían disco normal y excursión normal. PD/T1 en boca cerrada y abierta para disco; T2 si se sospecha derrame. MRI para disco/tejidos blandos; CT/CBCT para hueso. No se exige cine de múltiples fases ni se asigna Wilkes sin criterios completos.
- Mandíbula: protocolo orientado a médula y extensión a partes blandas; contraste según sospecha de tumor/infección. Se advierte que CT/CBCT es superior para cortical y detalle dentoalveolar; artefactos dentales limitan RM.
- Cadera nativa: se retiran defaults normales y recomendaciones de artroscopia/control. Se diferencia RM sin inyección intraarticular de artro-RM; radiografía precede en dolor crónico y la selección depende de pregunta labral/extraarticular.
- Ictus: se eliminan defaults genéricos y contraste rutinario. DWI/ADC, FLAIR y SWI/GRE; MRA/PWI solo si ayudan a selección y no retrasan reperfusión. Documentar última vez conocido bien y comunicar hallazgos agudos.
- Fuentes: ACR Jaundice (https://acsearch.acr.org/docs/69497/Narrative/); ACR Abnormal Liver Function Tests/Cholestasis (https://acsearch.acr.org/docs/3158167/Narrative/); AAOMR/AAOP TMJ Imaging Position Statement 2023 (https://pmc.ncbi.nlm.nih.gov/articles/PMC12539345/); ACR Suspected Primary Bone Tumors revised 2024 (https://acsearch.acr.org/docs/69421/Narrative/); ACR Chronic Hip Pain (https://acsearch.acr.org/docs/69425/Narrative/); AHA/ASA 2026 Acute Ischemic Stroke Guideline (https://www.ahajournals.org/doi/full/10.1161/STR.0000000000000513).
- Test de regresión T204 añadido. Validación independiente final y aprobación clínica institucional siguen **0/425**.


### Actualización tras Tanda 205 (2026-12-25)
- Segunda pasada semántica: **246/425**; pendientes **179/425**.
- MR: 10/83 revisadas; 73 pendientes. Las modalidades CR 117/117, CT 64/64, DX 5/5, MG 10/10, NM 37/37 y PT 3/3 continúan completas; US 0/106.
- Cine LCR: se limita a PC-MRI sincronizada, con sitio/plano/VENC y parámetros si realmente medidos; se separa de cisternografía de fuga. Se eliminan volúmenes de flujo presuntos, afirmaciones de permeabilidad en agujeros de Luschka/Magendie y diagnóstico/planificación automática de ETV. No hay puntos de corte universales ni selección de derivación por flujo acueductal aislado.
- Demencia: MRI estructural con T1/T2/FLAIR/DWI/SWI; contraste y angio-RM solo según indicación. MTA/GCA y Fazekas son descriptores probabilísticos dependientes de edad/contexto. Volumetría solo con método y referencias validadas; se elimina pérdida de señal del claustro y diagnóstico de Alzheimer preseleccionado; sin PET o RM anual automáticos.
- Epilepsia: adopta HARNESS-MRI (T1 3D, FLAIR 3D, T2 coronal perpendicular al eje hipocampal); gadolinio opcional para tumor/infección/lesión vascular. Se retiran escalas I-IV no sustentadas y afirmación de foco epileptógeno por imagen aislada.
- Esclerosis múltiple: se actualiza desde McDonald 2017 a criterios 2024 (publicados en Lancet Neurology 2025) y consenso MRI MAGNIMS-CMSC-NAIMS 2024. Nervio óptico es quinta localización anatómica; se describen lesiones y actividad sin certificar criterios diagnósticos ni subtipo clínico desde radiología. Gadolino individualizado, no rutinario en cada seguimiento.
- Tumor: se establece protocolo anatómico pre/postcontraste comparable; perfusión y MRS son complementarias según indicación. Se elimina la inferencia de glioblastoma/IDH por rCBV o Cho/NAA; RANO 2.0/BTIP para evaluación de glioma cuando corresponda.
- Se retiraron todos los defaults de las cinco plantillas; placeholders completos en las cuatro secciones.
- Fuentes: PC-MRI CSF flow review 2019 (https://pmc.ncbi.nlm.nih.gov/articles/PMC6717940/); Radiología 2026 PC-MRI clinical utility (https://www.sciencedirect.com/science/article/pii/S0033833826000573); ACR Dementia revised 2024 (https://acsearch.acr.org/docs/3111292/Narrative); Alzheimer’s Association DETeCD-ADRD (https://pmc.ncbi.nlm.nih.gov/articles/PMC12173843/); ILAE HARNESS-MRI consensus 2019 (https://www.ilae.org/files/ilaeGuideline/RecommendationsForUseOf-StructuralMRI-Bernasconi_et_al-2019-Epilepsia.pdf); 2024 McDonald criteria (https://pubmed.ncbi.nlm.nih.gov/40975101/); 2024 MAGNIMS-CMSC-NAIMS MRI recommendations (https://www.sciencedirect.com/science/article/abs/pii/S1474442225003047); RANO 2.0/BTIP (https://pmc.ncbi.nlm.nih.gov/articles/PMC11630866/); ACR Brain Tumors (https://acsearch.acr.org/docs/3195155/Narrative).
- Test de regresión T205 añadido. Validación independiente final y aprobación clínica institucional siguen **0/425**.


### Actualización tras Tanda 206 (2026-12-25)
- Segunda pasada: **251/425**; pendientes **174/425**. MR: 15/83 revisadas; 68 pendientes.
- RM cerebral rutinaria: protocolo estructural sin contraste; se eliminan defaults normales, Fazekas/atrofia como preselección, afirmaciones sobre senos venosos y controles automáticos. Se exige describir solo estructuras cubiertas y adquiridas.
- RM cerebral general con contraste: se aclara que el contraste se administra cuando está indicado y se registra realmente; perfusión, espectroscopia, vascular y protocolos dedicados no están implícitos. Se conserva diferenciación respecto de RM de rutina, tumor y pares craneales.
- RM de pares craneales/meninges: cobertura de trayectos y secuencias T1/T2 de alta resolución con contraste IV, adaptadas al nervio. DWI según diferencial; no inferir permeabilidad vascular ni normalidad de trayectos no cubiertos.
- RM de codo: contraste IV no rutinario; FABS selectivo para bíceps distal, no secuencia obligatoria. Se elimina recomendación automática de cirugía, EMG y control a 3 meses. ACR apoya RM sin contraste/US según sospecha tras radiografías; radiografía inicial en dolor agudo.
- RM postquirúrgica: registra procedimiento/fecha/niveles y artefactos; contraste individualizado para fibrosis vs disco e infección. ACR lumbar postquirúrgico con síntomas nuevos/progresivos admite RM sin o sin y con contraste. Se elimina calendario fijo y diagnóstico de infección/fuga por hallazgo aislado.
- Defaults eliminados en las cinco; cuatro secciones conservadas y placeholders completos.
- Fuentes: ACR Headache (https://acsearch.acr.org/docs/69482/Narrative/); ACR Cranial Neuropathy (https://acsearch.acr.org/docs/ pages/69509/Narrative/); ACR Acute Elbow and Forearm Pain 2024 (https://acsearch.acr.org/docs/3195154/Narrative/); ACR Chronic Elbow Pain (https://acsearch.acr.org/docs/69423/Narrative/); ACR Low Back Pain, variante 5 (https://acsearch.acr.org/docs/69483/Narrative/); RSNA MRI after Lumbar Spine Decompression and Fusion Surgery (https://pubs.rsna.org/doi/10.1148/radiol.222732); revisión de imagen posoperatoria (https://pmc.ncbi.nlm.nih.gov/articles/PMC8154286/); guía 2025 de dolor persistente posquirúrgico (https://link.springer.com/article/10.1186/s13244-025-02065-8).
- Validación independiente final y aprobación institucional permanecen 0/425.


### Actualización tras Tanda 207 (2026-12-25)
- Segunda pasada: **256/425**; pendientes **169/425**. MR: 25/83 revisadas; 58 pendientes.
- Mielopatía: plantilla ahora focal a región/segmentos indicados; contraste individualizado según etiología. Se retiró protocolo obligatorio de columna completa, DWI universal y diagnóstico etiológico por imagen aislada. ACR Myelopathy 2026 distingue compresión degenerativa (sin contraste) de sospecha inflamatoria/neoplásica (sin y con contraste).
- Neuroeje completo: plantilla enfocada a metástasis vertebrales/MSCC; sagital T1/STIR de toda la columna, sagital T2 y axiales en anomalías significativas. NICE recomienda RM urgente, siempre dentro de 24 h en sospecha MSCC con signos neurológicos. No es cribado rutinario asintomático.
- Cervical: protocolo anatómico estándar; gadolinio, ARM y flexión/extensión no son rutinarios. Se elimina prescripción automática de fisioterapia/ergonomía, control radiográfico y diagnósticos prellenados.
- Dorsal: protocolo segmentario; contraste solo ante sospecha específica. Se eliminan controles de fractura 6–12 semanas, vertebroplastia y cribado oncológico automáticos.
- Lumbar: se elimina normalidad por defecto, cuantificaciones arbitrarias y evaluación sacroilíaca no garantizada por cobertura. Contraste y mielografía-RM selectivos; no recomendar tratamientos ni intervalos fijos.
- Se vaciaron defaults y default_text de las cinco plantillas; cuatro secciones completas y placeholders actualizados.
- Fuentes: ACR Myelopathy 2026 update (https://www.sciencedirect.com/science/article/pii/S1546144026002930); NICE NG234, recomendaciones 1.5.2–1.5.6 (https://www.nice.org.uk/guidance/ng234/chapter/Recommendations); ACR Cervical Pain/Radiculopathy revised 2024 (https://acsearch.acr.org/docs/69426/Narrative/); ACR Thoracic Back Pain 2024 (https://acsearch.acr.org/docs/3195158/Narrative); ACR Low Back Pain (https://acsearch.acr.org/docs/69483/Narrative/).
- Validación independiente final y aprobación institucional siguen **0/425**.


### Actualización tras Tanda 208 (2026-12-25)
- Segunda pasada: **261/425**; pendientes **164/425**. MR: 30/83 revisadas; 53 pendientes.
- RM cuello: se limita a masa no tiroidea/no salival y adenopatías; contraste suele ser útil en masa sospechosa no pulsátil; se separa el algoritmo vascular y se evita ARM de rutina. No confundir con masa parotídea.
- RM glándulas salivales: protocolo dedicado de glándulas, extensión perineural y base de cráneo según pregunta. Sialografía-RM queda reservada a patología ductal; no es sinónimo de RM de cuello ni de sialografía fluoroscópica. Histología no inferible por RM.
- RM hombro sin contraste IV: se distingue de artro-RM directa. Se elimina descripción de distensión articular, clip o artrografía si no se efectuaron; limitaciones para labrum quedan explícitas. ACR considera MRI sin contraste o artro-RM según contexto clínico y temporalidad.
- RM hepática: se refuerza elegibilidad LI-RADS CT/MRI v2018, exclusiones, calidad y agente de contraste. Se corrige distinción de fase transicional con gadoxetato (no equipararla al lavado portal); LR-NC, LR-M y LR-TIV se diferencian; observaciones tratadas requieren algoritmo de respuesta al tratamiento.
- Biopsia mamaria MRI-only: se separa biopsia de localización prequirúrgica. Se retira uso rutinario de semilla/alambre, se exige visualización fiable del blanco, se define cancelación si no se visualiza y se documentan dispositivo, muestras, clip, posición y control posbiopsia. Anatomía patológica y addendum no tienen plazo universal.
- Se vaciaron defaults y default_text de las cinco plantillas; cuatro secciones y placeholders completos.
- Fuentes: ACR Neck Mass/Adenopathy (https://acsearch.acr.org/docs/69504/Narrative/); ACR Sialadenitis/Salivary Gland Disorders (https://acsearch.acr.org/docs/69500/Narrative/); ACR Acute Shoulder Pain 2024 (https://acsearch.acr.org/docs/69433/narrative/); ACR Chronic Shoulder Pain (https://acsearch.acr.org/docs/3101482/narrative/); ACR LI-RADS CT/MRI v2018 (https://www.acr.org/Clinical-Resources/Clinical-Tools-and-Reference/Reporting-and-Data-Systems/LI-RADS); ACR LI-RADS technical FAQ (https://radssupport.acr.org/support/solutions/articles/11000079466-technique); CAR Breast Intervention and Biopsy Procedures 2026 (https://journals.sagepub.com/doi/10.1177/08465371261451254).
- Validación independiente final y aprobación institucional permanecen 0/425.


### Tanda 209 — desagrupación efectiva y corrección del inventario (2026-12-25)
- Se detectó y corrigió una falla de ejecución previa: la etiqueta «estadificación / respuesta neoadyuvante» contenía dos indicaciones distintas; «problema diagnóstico / seguimiento focal» mezclaba diagnóstico y vigilancia; «muñeca simple / contraste IV» mezclaba dos órdenes/protocolos diferentes.
- Se crearon **3 registros independientes** con UUID propios. El catálogo MR pasa de 83 a 86 registros y el catálogo total de 425 a **428**. No se borraron los registros originales: se conservaron como plantilla de una sola indicación y se crearon sus complementarias.
- Se renombró la plantilla original de cáncer mamario conocido como estadificación locorregional basal. Nueva plantilla para evaluación de respuesta neoadyuvante exige RM basal comparable y prohíbe inferir respuesta patológica completa por RM.
- Se separó RM unilateral diagnóstica de seguimiento de hallazgo probablemente benigno MRI-only. La nueva plantilla de seguimiento no debe utilizarse para vigilancia de BI-RADS 3 mamográfico/ecográfico ni para diferir biopsia indicada.
- Se separó RM de muñeca sin contraste IV de RM sin y con contraste IV. ACR considera la RM sin contraste el protocolo habitual en escenarios frecuentes de dolor crónico de muñeca; contraste IV se reserva a preguntas seleccionadas (p. ej. masa/infección/sinovitis) y artro-RM es procedimiento distinto.
- Se corrigieron las cinco plantillas preexistentes de la tanda y se añadieron tres filas nuevas al registro. Pruebas de catálogo actualizadas de 425 a 428 y prueba de regresión T209 añadida.
- Fuentes: ACR Practice Parameter for the Performance of Contrast-Enhanced MRI of the Breast (https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=6); ACR BI-RADS MRI Reporting (https://cs.acr.org/-/media/ACR/Files/RADS/BI-RADS/MRI-Reporting.pdf); ACR Female Breast Cancer Screening 2025 Update (https://acsearch.acr.org/docs/3172908/Narrative/); ACR Monitoring Response to Neoadjuvant Systemic Therapy for Breast Cancer (https://gravitas.acr.org/ACPortal/TopicNarrativePdf?topicId=235); ACR Chronic Hand and Wrist Pain 2023/2024 (https://acsearch.acr.org/docs/69427/Narrative/).
- Validación final independiente y aprobación institucional siguen pendientes; las tres plantillas nuevas no se consideran liberadas.


### Tanda 210 — páncreas, pelvis y próstata (2026-12-25)
- Segunda pasada acumulada: **274/428**; pendientes **154/428**. MR: **38/86** revisadas; 48 pendientes. Las cinco entradas de esta tanda ya existían; no se crean duplicados ni aumenta el total.
- RM pancreática/MRCP: se mantiene independiente de MRCP biliar. La MRCP pancreática forma parte del protocolo dedicado para comunicación ductal/quistes/IPMN; no sustituye una MRCP primaria para coledocolitiasis ni una RM hepática dinámica. La ACR considera MRI con MRCP apropiada para evaluación inicial y seguimiento de quistes pancreáticos, con EUS complementaria según rasgos de riesgo.
- RM partes blandas de pelvis: se confirma como plantilla de masa profunda y compartimentos; no agrupa protocolos rectales, ginecológicos, prostáticos, de cadera o sacroilíacos. Se vació el objeto `defaults`, que aún contenía textos prellenados pese a los `default_text` vacíos. La biopsia debe planificarse con el equipo que realizará el manejo definitivo si se sospecha sarcoma.
- Próstata: se conservan separados mpMRI diagnóstica PI-RADS, mapeo prebiopsia para fusión y vigilancia activa PRECISE. No son tres procedimientos de imagen distintos: son flujos de informe especializados. La plantilla de mapeo añade coordenadas/registro de blancos y aclara que no equivale a biopsia; la vigilancia activa exige comparación longitudinal y no debe usar PRECISE en estudio diagnóstico inicial.
- Corrección clínica crítica: se eliminó el umbral erróneo **PI-QUAL ≥4** en vigilancia activa. PI-QUAL v2 utiliza escala 1–3; las recomendaciones ESUR 2026 consideran adecuados para PRECISE los estudios con puntuación 2 o 3 (preferencia 3), y un estudio de calidad no diagnóstica (1) debe clasificarse PRECISE X/no puntuable. 
- Pruebas añadidas para impedir la reintroducción del umbral PI-QUAL inválido y comprobar que la plantilla pélvica no contiene defaults ocultos.
- Fuentes: ACR Pancreatic Cyst (https://acsearch.acr.org/docs/3127236/Narrative/); ACR Soft Tissue Masses (https://acsearch.acr.org/docs/69434/Narrative/); ACR PI-RADS (https://www.acr.org/Clinical-Resources/Clinical-Tools-and-Reference/Reporting-and-Data-Systems/PI-RADS); ESUR perspectives on prostate MRI in active surveillance 2026 (https://link.springer.com/article/10.1186/s13244-026-02245-0).
- Validación independiente final y aprobación institucional siguen pendientes; **0/428 aprobadas**.


### Tanda 211 — recto, riñón, rodilla, hipófisis y cavidad nasosinusal (2026-12-25)
- Segunda pasada acumulada: **279/428**; pendientes **149/428**. MR: 43/86 revisadas; 43 pendientes.
- Recto: actualizada estadificación primaria según consenso ESGAR 2025/2026. Se ajustan categorías cT para invasión del esfínter externo/suelo pélvico, MRF positiva (≤1 mm desde tumor, EMVI o nódulos irregulares), definición cN a nivel paciente con confianza y evaluación de ganglios laterales. Se elimina categoría MRF «amenazada» 1–2 mm; DCE no se recomienda rutinariamente. La plantilla sigue siendo basal y no sustituye restadificación post-neoadyuvante.
- Riñón: se aclara que Bosniak v2019 se aplica solo a masas quísticas renales completamente caracterizadas y con realce evaluable; no a masas sólidas, quistes incompletamente caracterizados ni suprarrenales.
- Rodilla: se eliminó el objeto `defaults` que precargaba meniscos/ligamentos normales y prescribía fisioterapia/artroscopia. Se renombró a RM sin contraste IV, protocolo convencional habitual; se aclara que artro-RM directa es procedimiento distinto y que el contraste IV no es rutinario.
- Hipófisis: se eliminaron defaults prellenados duplicados y se deja la dinámica poscontraste como adquisición selectiva según pregunta (p. ej. sospecha de microadenoma), no universal.
- Cavidad nasosinusal: se eliminaron defaults prellenados duplicados; se refuerza RM para masa/complicación, y TC para detalle óseo. No usar para rinosinusitis no complicada.
- No se crearon plantillas nuevas: las variantes de contraste de rodilla no justifican por sí solas una plantilla independiente; RM renal sólida/quística permanece como estudio de caracterización renal con clasificación Bosniak solo en la rama quística.
- Fuentes: ESGAR 2025/2026 rectal MRI consensus (https://link.springer.com/article/10.1007/s00330-025-12274-w); ACR Sinonasal Disease (https://acsearch.acr.org/docs/69502/Narrative/); ACR Chronic Knee Pain (https://acsearch.acr.org/docs/69432/Narrative/); ACR Neuroendocrine Imaging (https://acsearch.acr.org/docs/69485/Narrative/).
- Validación independiente final y aprobación institucional permanecen **0/428**.


### Tanda 212 — tobillo, vejiga, angio-RM y venografía cerebral (2026-12-25)
- Corrección de control de calidad del registro: antes de esta tanda el CSV confirma 43/86 RM revisadas (43 pendientes), tal como indicaba el cierre T211. Se conserva el recuento de filas con estado de segunda pasada; no se infiere revisión a partir de pruebas o notas.
- Segunda pasada acumulada tras T212: **284/428**; pendientes **144/428**. MR: **48/86** revisadas; 38 pendientes.
- Tobillo: se elimina el objeto `defaults` duplicado y se renombra a RM sin contraste IV. El ACR Chronic Ankle Pain 2026 considera la RM sin contraste apropiada en varias preguntas específicas (lesión osteocondral, inestabilidad, tendones); RM con y sin contraste no es la opción habitual para esos escenarios. No se crea plantilla gemela solo por contraste; gadolinio queda reservado a preguntas específicas.
- Vejiga: se elimina `defaults` duplicado y se corrige un punto crítico: VI-RADS requiere protocolo multiparamétrico con DCE; si no se adquiere DCE o la calidad no permite puntuar, se informa descriptivamente sin asignar VI-RADS. Se conserva la indicación de estadificación local y la correlación endoscópica/histológica.
- Angio-RM cervical extracraneal e intracraneal se mantienen como estudios separados por territorio vascular y cobertura; se eliminan defaults duplicados en ambas.
- Venografía-RM cerebral se mantiene independiente de angio-RM arterial. Se refuerza la distinción entre hipoplasia/flujo lento y trombosis, y la posibilidad de CE-MRV y secuencias SWI/T2* según indicación; no diagnosticar trombosis por asimetría TOF aislada.
- No se crean plantillas nuevas: las variantes de contraste de tobillo no justifican una plantilla gemela general; los protocolos arteriales cervical e intracraneal ya están separados.
- Fuentes: ACR Chronic Ankle Pain 2026 (https://acsearch.acr.org/docs/69422/Narrative/); RSNA/Radiology, VI-RADS multiparametric MRI (2025; https://pubs.rsna.org/doi/pdf/10.1148/radiol.233459); ACR Cerebrovascular Diseases-Stroke and Stroke-Related Conditions (https://acsearch.acr.org/docs/3149012/Narrative/); AHA Scientific Statement: Diagnosis and Management of Cerebral Venous Thrombosis (2024; https://www.ahajournals.org/doi/10.1161/STR.0000000000000456).
- Validación final independiente y aprobación clínica siguen pendientes; **0/428 aprobadas**.


### Tanda 213 — runoff, órbitas, suprarrenal, cisternografía y localización mamaria (2026-12-25)
- Segunda pasada acumulada: **289/428**; pendientes **139/428**. MR: **53/86** revisadas; 33 pendientes.
- Angio-RM de miembros inferiores: se acota a cartografía cuando la anatomía afecta la decisión vascular/revascularización. CE-MRA de abdomen/pelvis con runoff bilateral es apropiada en el escenario de planificación; técnicas no contrastadas pueden ser alternativas seleccionadas. No usar como cribado inicial de claudicación ni asignar Rutherford/TASC sin datos clínicos/anatómicos.
- Órbitas/vías ópticas: se retiran defaults duplicados y se especifica protocolo según indicación. Ante neuritis óptica, secuencias finas con supresión grasa y T1 postgadolinio; la cobertura cerebral/quiasmática se adapta a la pregunta.
- Suprarrenal: se refuerza chemical-shift; caída homogénea apoya adenoma rico en lípidos, mientras caída heterogénea no es diagnóstica. La selección de imagen integra TC previa, tamaño, antecedentes y evaluación hormonal; no asumir que toda incidentaloma requiere RM.
- Cisternografía de base de cráneo: se corrige la recomendación que mezclaba técnicas de fuga espinal (DSM/CTM) con fuga craneal. La secuencia 3D fuertemente T2 complementa TC de alta resolución; gadolinio intratecal es off-label y no es primera línea.
- Localización mamaria guiada por RM: se delimita a lesión MRI-only con indicación de excisión cuando biopsia percutánea/localización convencional no es factible, es no diagnóstica/discordante, o existe enfermedad confirmada que requiere marcaje. Se exige coordinación con cirugía y confirmación según dispositivo; no confundir con biopsia guiada por RM.
- No se crean plantillas nuevas: son cinco flujos distintos ya representados; no se justifica duplicar por técnica/contraste ni fusionar la localización con biopsia.
- Fuentes: ACR Lower Extremity Arterial Claudication-Imaging Assessment for Revascularization (https://acsearch.acr.org/docs/69411/Narrative/); ACR Adrenal Mass Evaluation (https://acsearch.acr.org/docs/69366/Narrative/); CUA adrenal incidentaloma guideline (https://www.auajournals.org/doi/full/10.1097/JU.0000000000003644); ACR Sinonasal Disease / suspected CSF leak (https://acsearch.acr.org/docs/69502/Narrative/); ACR Practice Parameter for Breast Localization (https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=108); CAR Breast Imaging and Intervention 2025 (https://car.ca/wp-content/uploads/2025/03/Breast-Imaging-and-Intervention-2025-EN.pdf).
- Validación independiente final y aprobación clínica permanecen **0/428**.


### Tanda 214 — RM cardíaca: infarto, perfusión, miocarditis, miocardiopatía y cardiopatía congénita (2026-12-25)
- Segunda pasada acumulada: **295/429**; pendientes **134/429**. MR: **59/87** revisadas; 28 pendientes.
- Desagrupación real: la plantilla previa «cardiopatía isquémica y viabilidad» mezclaba infarto agudo con evaluación crónica de cicatriz/recuperación funcional. Se conserva la original como **RM cardíaca de cardiopatía isquémica crónica y viabilidad** y se crea un registro independiente con UUID f1a0c002-0001-4000-8000-000000000006 para **RM cardíaca de infarto agudo de miocardio**. El protocolo agudo documenta edema, MVO/hemorragia y complicaciones solo cuando las secuencias están adquiridas; la evaluación crónica prioriza LGE/transmuralidad y reserva contráctil opcional. La transmuralidad no se convierte en etiqueta binaria de viabilidad.
- Perfusión de estrés se mantiene independiente de infarto agudo y viabilidad crónica; se depuran instrucciones duplicadas de preparación, monitorización y análisis segmentario.
- Miocarditis: Lake Louise revisados exige ≥1 criterio T1-based y ≥1 T2-based; un dominio aislado puede apoyar inflamación en contexto apropiado, pero no cumple el criterio combinado.
- Miocardiopatía genérica se restringe a fenotipos no cubiertos por plantillas dedicadas (MCH, arritmogénica, amiloidosis, sarcoidosis, sobrecarga férrica). La plantilla congénita genérica excluye Fontan/Fallot ya dedicadas y evita Qp/Qs sin mediciones válidas.
- Se eliminaron los objetos `defaults` de las cinco plantillas revisadas; los placeholders se limpiaron de duplicaciones y de afirmaciones de mediciones no adquiridas. No se modifican migraciones, base de datos ni backend ajeno al catálogo.
- Fuentes: SCMR CMR reporting guidelines (https://pmc.ncbi.nlm.nih.gov/articles/PMC9052489/); SCMR standardized CMR protocols 2020 (https://events.scmr.org/wp-content/uploads/2024/08/Imaging-protocol.pdf); SCMR quantitative myocardial perfusion consensus 2025 (https://pmc.ncbi.nlm.nih.gov/articles/PMC12766621/); ACC myocarditis consensus 2024 (https://www.jacc.org/doi/10.1016/j.jacc.2024.10.080); SCMR 4D-flow congenital recommendations 2026 (https://www.journalofcmr.com/article/S1097-6647%2826%2900107-9/fulltext).
- Prueba de regresión T214 añadida; validación independiente final y aprobación institucional siguen pendientes (**0/429 aprobadas**).


### Tanda 215 — angiografía renal/mesentérica, artro-RM de cadera y venografía (2026-12-25)
- Segunda pasada acumulada: **301/430**; pendientes **129/430**. MR: **65/88** revisadas; 23 pendientes.
- Angio-RM renal: se eliminó el objeto `defaults` duplicado. Se precisa cobertura de arterias principales/accesorias, limitaciones por turbulencia y que una estimación morfológica no equivale a gradiente hemodinámico. ACR Renovascular Hypertension Update 2026 contempla Doppler, CTA y MRA según función renal y contexto.
- Angio-RM mesentérica: se elimina `defaults`; se centra en enfermedad vascular mesentérica crónica/indicaciones seleccionadas. Para sospecha aguda, CTA es la modalidad inicial preferida y MRA no debe retrasar la evaluación urgente. Fases venosas solo según indicación.
- Artro-RM de cadera: se elimina `defaults`; se distingue contraste intraarticular del IV, se documenta procedimiento/posición y se especifica que no es estudio inicial universal. ACR Chronic Hip Pain diferencia RM nativa y artro-RM según escenario.
- Desagrupación efectiva: «venografía del sistema venoso central e iliocavo» mezclaba territorios y flujos de adquisición distintos. Se renombra el registro original a **Venografía-RM del Sistema Venoso Central Torácico** y se crea **Venografía-RM del Sistema Venoso Iliocavo** con UUID `f1a0c002-0002-4000-8000-000000000004`, cuatro secciones propias y cobertura anatómica específica. El recuento real aumenta en una plantilla, de 429 a **430**.
- Venografía portal/hepática: se conserva independiente de la iliocava; porta/esplénica/mesentérica y venas hepáticas pertenecen al flujo hepatovascular. Se refuerza el rol inicial de Doppler y la caracterización por TC/RM cuando procede.
- Se vaciaron los objetos `defaults` de las cinco entradas existentes revisadas. Las seis filas (incluida la nueva) permanecen pendientes de validación clínica final; **0 aprobadas para liberación**.
- Fuentes: ACR Renovascular Hypertension Update 2026 (https://acsearch.acr.org/docs/69374/Narrative/); ACR Imaging of Mesenteric Ischemia (https://acsearch.acr.org/docs/70909/Narrative/); ACR Chronic Hip Pain (https://acsearch.acr.org/docs/69425/Narrative/); ACR Thoracic Venous Occlusions/SVC Syndrome (https://acsearch.acr.org/docs/3196043/Narrative/); ACR Nonthrombotic Iliac Vein Lesion (https://acsearch.acr.org/docs/3197174/Narrative/); ACR Lower Extremity Chronic Venous Disease (https://acsearch.acr.org/docs/69507/Narrative/); AASLD Vascular Liver Disorders/PVT guidance (https://aasldpubs.onlinelibrary.wiley.com/doi/full/10.1002/hep.31646).
- No se modificaron migraciones, base de datos ni backend ajeno al catálogo.


### Tanda 216 — RM pélvica ginecológica (2026-12-25)
- Segunda pasada acumulada: **306/430**; pendientes **124/430**. MR: **70/88** revisadas; 18 pendientes.
- Endometriosis: eliminado `defaults`; estructura por compartimentos según consenso ESUR 2025, incluyendo uréteres/riñones, lesiones intestinales (longitud, espesor, distancia anal), pared abdominal y límites para enfermedad superficial. dPEI opcional si se aplica de forma completa.
- Leiomiomas/adenomiosis: eliminado `defaults`; gadolinio no universal, descripción integrada de signos directos/indirectos de adenomiosis y cautela con zona de unión aislada; FIGO leiomioma solo si asignable.
- Cáncer cervical: eliminado `defaults`; se separan estadificación inicial y respuesta postratamiento en la indicación/campos; se describe extensión cT/cN por imagen sin presentar RM como estadificación sistémica completa.
- Cáncer endometrial: eliminado `defaults`; se adapta a FIGO 2023 y se impide inferir LVSI, subtipo, grado o perfil molecular por RM. La plantilla comunica extensión anatómica y reserva estadio completo para correlación clinicopatológica.
- Masa anexial O-RADS MRI: eliminado `defaults`; se corrige la regla demasiado restrictiva de no asignar score sin DCE: existe algoritmo no-DCE, con menor precisión, si se cumple adquisición técnica poscontraste apropiada. Se exige identificar algoritmo, estado menopáusico y caracterización por lesión.
- Agrupaciones: las cinco plantillas corresponden a preguntas clínicas diferenciadas y se mantienen separadas. No se creó una plantilla nueva en esta tanda: no se detectó una agrupación adicional que justificara aumentar el catálogo.
- Las cinco entradas quedan pendientes de validación clínica final; **0 aprobadas para liberación**.
- Fuentes: ESUR endometriosis consensus 2025 (https://link.springer.com/article/10.1007/s00330-025-11611-3); FIGO 2023 endometrial cancer staging (https://pmc.ncbi.nlm.nih.gov/articles/PMC10482588/); ESGO/ESTRO/ESP cervical cancer guideline update 2023 (https://pmc.ncbi.nlm.nih.gov/articles/PMC10247855/); ACR O-RADS MRI governing concepts/revised 2024 (https://cs.acr.org/-/media/ACR/Files/RADS/O-RADS/O-RADS-MR-Governing-Concepts-only-2024.pdf); FIGO fibroids MRI recommendations (https://www.figofibroids.org/mri).
- No se modificaron migraciones, base de datos ni backend ajeno al catálogo.


### Tanda 217 — espectroscopía cerebral, aorta y uretro-RM (2026-12-25)
- Segunda pasada acumulada: **311/430**; pendientes **119/430**. MR: **75/88** revisadas; **13 pendientes**.
- ¹H-MRS tumoral/tratamiento: se retiran los cuatro defaults duplicados. Se documentan localización y composición del voxel, secuencia/TE/TR, calidad, metabolitos y método solo cuando sean técnicamente fiables. La MRS es complementaria y no determina por sí sola histología, grado ni respuesta.
- ¹H-MRS en epilepsia: se retiran defaults; se exige localización y comparación por lado, calidad y factores periictales conocidos. La asimetría metabólica no confirma zona epileptógena ni lateralización quirúrgica.
- ¹H-MRS metabólica/leucodistrofia: se retiran defaults; TE y regiones dependen de la hipótesis. Metabolitos específicos solo se informan si son identificables; un pico aislado no confirma etiología y requiere correlación bioquímica/genética.
- Angio-RM de aorta: se retiran defaults; se precisa cobertura real, medición perpendicular al eje central, convención/plano reproducibles y comparación con técnica equivalente. Se conserva una plantilla con selección torácica, abdominal o toracoabdominal: el mismo examen puede cubrir segmentos contiguos y no hay evidencia suficiente para crear dos registros redundantes.
- RM uretrográfica: se retiran defaults y se explicita anatomía relevante, incluyendo divertículo uretral femenino y estructuras masculinas cuando correspondan. RUG/VCUG/cistoscopia mantienen su papel según anatomía; RM se reserva como complemento en escenarios complejos. No se crean plantillas separadas por sexo: los campos condicionales permiten cubrir los flujos sin duplicar la modalidad/procedimiento.
- Las cinco entradas quedan con cuatro secciones editables, defaults vacíos y default_text vacío. Validación final pendiente; no se aprueba ninguna para liberación.
- Fuentes: ACR–ASNR–SPR Practice Parameter for CNS MR Spectroscopy (https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=56&ReleaseId=2); ACR Thoracic Aortic Aneurysm or Dissection—Treatment Planning and Follow-Up, 2024 (https://acsearch.acr.org/list/TopicNarrativePdf?topicId=237); EAU Urethral Strictures—Diagnostic Evaluation (https://uroweb.org/guidelines/urethral-strictures/chapter/diagnostic-evaluation); AUA Urethral Stricture Disease Guideline Amendment 2023 (https://www.auajournals.org/doi/full/10.1097/JU.0000000000003482).
- No se modificaron migraciones, base de datos ni backend ajeno al catálogo.


### Tanda 218 — artro-RM de hombro y RM de mano/pie (2026-12-25)
- Segunda pasada acumulada: **314/430**; pendientes **116/430**. MR: **78/88** revisadas; **10 pendientes**.
- Artro-RM directa de hombro: se retiran defaults duplicados y se precisa que es un procedimiento intraarticular para preguntas seleccionadas (labrum/inestabilidad), no una RM inicial universal ni contraste IV. Se documentan punción, confirmación, distensión, extravasación y limitaciones. La RM nativa sigue siendo alternativa apropiada en escenarios seleccionados.
- RM de mano: se retiran defaults; cobertura por dedo/región y estructuras realmente incluidas. Contraste IV no rutinario; se reserva para masa, infección o sinovitis/inflamación específica. Radiografías suelen preceder a RM en dolor crónico.
- RM de pie: se retiran defaults; cobertura adaptada a antepié/mediopié y exclusión explícita de estructuras de tobillo fuera del campo. Contraste IV no rutinario; radiografías suelen ser la evaluación inicial del dolor crónico.
- No se crean plantillas adicionales: la artro-RM directa ya es distinta de RM nativa, y mano/pie ya son regiones separadas; las variaciones de contraste o FOV no justifican duplicados.
- Las tres entradas mantienen cuatro secciones editables, defaults vacíos y default_text vacío. Validación final pendiente; no se aprueba ninguna para liberación.
- Fuentes: ACR Chronic Shoulder Pain 2022 (https://acsearch.acr.org/docs/3101482/narrative/); ACR Chronic Hand and Wrist Pain 2023 (https://acsearch.acr.org/docs/69427/Narrative/); ACR Chronic Foot Pain 2025 (https://acsearch.acr.org/docs/69424/Narrative/).


### Tanda 219 — infección espinal, fuga de LCR, restadificación rectal y CMR (2026-12-25)
- Segunda pasada acumulada: **319/430**; pendientes **111/430**. MR: **83/88** revisadas; **5 pendientes**.
- RM por infección espinal: se retiran defaults; se explicita que RM sin contraste y RM sin/con contraste son opciones apropiadas según escenario; no realizar solo fase poscontraste. Se detallan compartimentos epidural/paravertebral, hardware y cautela ante cambios posoperatorios.
- Mielografía-RM sin contraste por fuga de LCR: se mantiene 3D fuertemente T2 y se incorpora T2 axial FS para el compartimento lateral. La ausencia de SLEC no excluye fístula LCR-venosa; la elección de CTM/DSM depende del patrón y posición. Gadolino intratecal no es primera ni segunda línea.
- Restadificación rectal postneoadyuvancia: actualizada con consenso ESGAR 2025/2026. DWI obligatoria e integrada con T2; respuesta global en categorías casi completa/residual menor/residual mayor; altura/longitud incluye todo el lecho fibrótico; no detallar ycT en casi-CR; DWI solo separa ycT0 de ycT+; mrTRG no identifica de forma fiable pCR. Se matiza MRF y EMVI.
- MCH: se retiran defaults y se preservan los parámetros útiles en campos editables. Se evita inferir gradiente hemodinámico por RM o decisiones de DAI/intervención sin integración clínica/Doppler.
- Miocardiopatía arritmogénica: se retiran defaults y se refuerza aplicación descriptiva de Padua, nomogramas por edad/sexo/superficie corporal, necesidad de anomalía regional más alteración global para criterio mayor VD, y cautela con grasa/realce de unión septal.
- Las cinco plantillas conservan cuatro secciones, defaults vacíos y default_text vacío. No se crean registros nuevos: son flujos diferenciados existentes. Validación final y liberación siguen pendientes.
- Fuentes: ACR Suspected Spine Infection (https://acsearch.acr.org/list/TopicNarrativePdf?topicId=279); consenso multidisciplinario SIH 2023 (https://pmc.ncbi.nlm.nih.gov/articles/PMC10511987/); ESGAR Rectal MRI Restaging 2025/2026 (https://pmc.ncbi.nlm.nih.gov/articles/PMC13212783/); AHA/ACC HCM Guideline 2024 (https://www.jacc.org/doi/full/10.1016/j.jacc.2024.02.014); Padua criteria 2024 (https://pmc.ncbi.nlm.nih.gov/articles/PMC11267345/).
- No se tocaron migraciones, base de datos ni backend ajeno al catálogo.


### Tanda 220 — cardiopatías congénitas y CMR específica (2026-12-25)
- Segunda pasada acumulada: **324/430**; pendientes **106/430**. MR: **88/88** revisadas; **0 pendientes** en este corte del registro.
- Fontan: se retiran defaults y se amplían campos para vía Glenn/Fontan, fenestración, ramas pulmonares, flujo por contraste de fase y colaterales. Se advierte no forzar Qp/Qs ni inferir presiones/resistencias invasivas con RM; deterioro clínico puede requerir cateterismo. La evaluación hepática/extra-cardíaca no se presume incluida en CMR.
- Fallot reparada: se retiran defaults; se precisan volúmenes/función VD y VI, fracción regurgitante pulmonar, RVOT, ramas pulmonares, shunts/colaterales y cicatriz. Se evita indicar reemplazo valvular por un parámetro aislado; la guía ACHD 2025 respalda CMR para cuantificación de válvula pulmonar, volúmenes, flujos, anatomía y fibrosis.
- Sobrecarga férrica T2*: se refuerza dependencia de campo, secuencia, TE, ROI y fitting. Umbrales T2* <20 ms (sobrecarga relevante) y <10 ms (grave) solo se consignan para protocolo validado a 1,5 T; no extrapolar a 3 T ni a secuencias no equivalentes.
- Amiloidosis: se mantiene la limitación esencial: CMR puede apoyar infiltración, pero no distingue AL de ATTR. Se refuerza correlación con cadenas ligeras libres e inmunofijación sérica/urinaria; gammagrafía ósea se interpreta dentro del algoritmo y no sin descartar proteína monoclonal.
- Sarcoidosis: LGE no es específico y representa lesión/fibrosis, no demuestra actividad inflamatoria por sí solo. Una CMR normal no excluye enfermedad si la sospecha clínica sigue alta; FDG-PET puede complementar para actividad.
- No se crean registros adicionales: Fontan, Fallot, hierro, amiloidosis y sarcoidosis son flujos clínicos diferenciados ya existentes. Defaults quedan vacíos en Fontan/Fallot; las otras tres ya estaban vacías. Validación final/liberación siguen pendientes.
- Fuentes: ACC/AHA ACHD Guideline 2025 (https://www.jacc.org/doi/full/10.1016/j.jacc.2025.09.006); ACR Congenital or Acquired Heart Disease (https://acsearch.acr.org/docs/3102389/Narrative/); SCMR CMR endpoints consensus (https://link.springer.com/article/10.1186/s12968-018-0484-5); ACC Cardiac Amyloidosis 2023 (https://www.jacc.org/doi/full/10.1016/j.jacc.2022.11.022); AHA Cardiac Sarcoidosis 2024 (https://www.ahajournals.org/doi/pdf/10.1161/CIR.0000000000001240).
- No se modificaron migraciones, base de datos ni backend ajeno al catálogo.


### Tanda 221 — ecografía abdominal, esplénica y de cadera (2026-12-25)
- Segunda pasada acumulada: **329/430**; pendientes **101/430**. MR: **88/88** revisadas; **0 pendientes**. Inicio de segunda pasada sistemática del grupo US.
- Ecografía abdominal completa: se retiran defaults duplicados; se aclara evaluación de hígado, vesícula/vía biliar, páncreas, bazo, ambos riñones y aorta/VCI. Vejiga/pelvis solo según protocolo/solicitud; no declarar normalidad de órganos no visualizados. Referencia AIUM abdomen/retroperitoneo 2026.
- Ecografía abdominal superior: se retiran defaults y se delimita como estudio dirigido de hígado, vesícula/vía biliar, páncreas y bazo, sin presentarlo como equivalente a abdomen completo ni afirmar evaluación renal/aórtica/vesical.
- Ecografía esplénica: se retiran defaults; se exige plano/método de medición y contexto demográfico/clínico; no recomendar seguimiento por tamaño aislado.
- Ecografía MSK de cadera adulta: se amplía a cuatro regiones (anterior, medial, lateral y posterior) según AIUM. Se corrige una exclusión demasiado absoluta del nervio ciático: puede evaluarse el segmento glúteo/proximal posterior cuando indicado, pero un segmento periférico normal no excluye patología intrapélvica.
- Ecografía DDH infantil: se precisa examen bilateral, plano coronal estándar de Graf y plano transversal de cadera flexionada con estabilidad dinámica cuando apropiado; ángulo alfa ≥60° para cadera madura; clasificación dependiente de edad; no estrés rutinario en arnés/férula; radiografía suele ser preferible con osificación avanzada/≥6 meses. No imponer tratamiento/controles automáticos.
- No se crean plantillas adicionales: abdomen completo y superior son protocolos de alcance distinto; bazo focal y cadera adulta/infantil responden a preguntas diferentes. Validación final y liberación clínica continúan pendientes.
- Fuentes: AIUM Abdomen/Retroperitoneum 2026 (https://onlinelibrary.wiley.com/doi/pdfdirect/10.1002/jum.70430); AIUM MSK Ultrasound 2023 (https://onlinelibrary.wiley.com/doi/10.1002/jum.16228); AIUM–ACR–SPR–SRU DDH 2024 (https://onlinelibrary.wiley.com/doi/10.1002/jum.16431); ACR DDH Child (https://acsearch.acr.org/docs/69437/Narrative/).
- No se modificaron migraciones, base de datos ni backend ajeno al catálogo.


### Tanda 222 — ecocardiografía fetal, TEE, TTE y estrés (2026-12-25)
- Segunda pasada acumulada: **334/430**; pendientes **96/430**. US: **10/106** revisadas; **96 pendientes**.
- Ecocardiograma fetal estructural: se amplía a examen segmentario completo (situs, retornos, conexiones AV/VA, cuatro cámaras, tractos, arcos y 3VT), ALARA y documentación de vistas no obtenidas/limitaciones por edad gestacional. No declarar normalidad con evaluación incompleta ni excluir lesiones evolutivas por examen temprano. ASE 2023.
- TEE diagnóstico 2D/Doppler: se refuerza evaluación de riesgos esofágicos, protocolo adaptado a la pregunta, válvulas/prótesis/endocarditis/orejuela/aorta y límites de un resultado negativo si precoz o incompleto.
- TEE 3D estructural: se detallan 3D/4D, MPR/en-face, gating, single-beat/multibeat, stitching y medidas anatómicas de planificación. Se conserva como flujo dedicado de planificación estructural; no presupone que toda TEE diagnóstica sea 3D.
- TTE adulto completo: actualizado con recomendaciones ASE 2025; FEVI 3D preferida cuando calidad adecuada o Simpson biplano, vista enfocada VD, volumen AI y evaluación diastólica integrada actualizada. GLS/3D/mapping solo si adquiridos y válidos; PSAP solo con señal TR y estimación de presión AD fiables.
- Eco estrés ejercicio: se exige registrar carga/METs, duración, FC/PA, síntomas/ECG y adecuación; imágenes de cinta inmediatamente tras ejercicio (ideal 1–2 min) o durante etapas de bicicleta. Contraste si ≥2 segmentos contiguos/territorio no se visualizan. No declarar negativo si esfuerzo o imágenes insuficientes.
- No se crean registros nuevos: eco fetal estructural, TEE 2D, TEE 3D estructural, TTE completo y estrés ejercicio son flujos diferenciados. Validación final/liberación siguen pendientes.
- Fuentes: ASE Fetal Echo 2023 (https://www.asecho.org/wp-content/uploads/2023/07/PIIS0894731723002067-1.pdf); ASE TEE Structural Intervention (https://www.asecho.org/wp-content/uploads/2025/04/PIIS0894731721005940.pdf); EACVI 3D TOE consensus 2023 (https://academic.oup.com/ehjcimaging/article/24/8/e119/7187512); ASE Comprehensive TTE 2025 (https://www.asecho.org/wp-content/uploads/2025/07/Guidelines-for-Performing-a-Comprehensive-Transthoracic-Echocardiographic-Examination-in-Adults.pdf); ASE Stress Echo 2020 (https://www.asecho.org/wp-content/uploads/2020/01/Stress-Echo-2020.pdf).


### Tanda 223 — dobutamina, arritmias fetales, TTE pediátrico y MSK (2026-12-25)
- Segunda pasada acumulada: **339/430**; pendientes **91/430**. US: **15/106** revisadas; **91 pendientes**.
- Eco estrés con dobutamina: se separan explícitamente protocolos de dosis altas para isquemia y dosis bajas para viabilidad; se documentan etapas/dosis reales, respuesta bifásica, atropina si indicada y pérdida de sensibilidad si no se alcanza FC objetivo. ASE 2020 y consenso EACVI de viabilidad.
- Eco fetal de arritmias/hemodinamia: M-mode y Doppler simultáneos para relación A:V/VA, mecanismo e intervalos mecánicos; valoración de función, cardiomegalia, regurgitación AV e hidrops. Se advierte que la arritmia puede alterar Doppler venoso y simular compromiso. ASE 2023.
- TTE pediátrico completo: se refuerza abordaje segmentario secuencial, retornos venosos, válvulas, shunts, arco/ductus y coronarias según pregunta; Z-scores con modelo/nomograma identificado y sin aplicar umbrales adultos. ASE 2024.
- Ecografía de codo: se corrige una limitación previa. AIUM contempla el nervio cubital en el compartimento medial y evaluación dinámica con flexoextensión; se incorpora su valoración cuando procede, junto con ligamento colateral cubital y estrés en valgo.
- Ecografía musculoesquelética cervical: se precisa alcance en músculos accesibles, método reproducible y límites frente a plexo/raíces, ganglios, tiroides y vasos; no inferir denervación por ecogenicidad aislada.
- No se crean registros adicionales. Validación final y liberación clínica continúan pendientes.
- Fuentes: ASE Stress Echo 2020 (https://www.asecho.org/wp-content/uploads/2020/01/Stress-Echo-2020.pdf); EACVI Viability 2021 (https://academic.oup.com/ehjcimaging/article/22/8/e97/6294432); ASE Fetal Echo 2023 (https://www.asecho.org/wp-content/uploads/2023/07/PIIS0894731723002067-1.pdf); ASE Pediatric TTE 2024 (https://www.asecho.org/wp-content/uploads/2024/02/2024-Peds-TTE_PIIS0894731723006223.pdf); AIUM MSK US 2023 (https://onlinelibrary.wiley.com/doi/10.1002/jum.16228).
- No se modificaron migraciones, base de datos ni backend ajeno al catálogo.


### Tanda 224 — neurosonografía, salivales, hombro, hígado y mama (2026-12-25)
- Segunda pasada acumulada: **344/430**; pendientes **86/430**. US: **20/106** revisadas; **86 pendientes**.
- Neurosonografía neonatal/infantil: protocolo reforzado con vistas anterior, posterior y mastoidea según pregunta; mediciones Levene/índice ventricular, AHW y TOD con curvas por edad posmenstrual; PVHI diferenciada de GMH-IVH y no denominada simplemente grado IV. Se mantiene cautela con hiperecogenicidad aislada y límites de US para lesión sutil de sustancia blanca. AIUM 2024; SoR/BMUS 2025.
- Glándulas salivales: evaluación bilateral en dos planos, oblicuos/transductor menor para parótida profunda, Doppler según indicación, seguimiento del conducto dilatado hasta obstrucción y descriptores 3D de lesión focal. AIUM Head/Neck 2023.
- Hombro MSK: se detallan bíceps en dos planos/dinámica, subescapular, supra/infraespinoso, teres minor cuando indicado, receso posterior, bursa y AC; se incorporan maniobras de subluxación/pinzamiento pertinentes. AIUM MSK 2023.
- Ecografía hepática/elastografía: se retiran defaults y se refuerzan técnica/dispositivo/ROI/calidad y confusores (ingesta, inflamación, colestasis, congestión, ejercicio, obesidad). No traducir un valor aislado a F0-F4 ni transferir umbrales entre técnicas. EASL 2021; WFUMB 2024.
- Ecografía mamaria bilateral: se actualiza a lexicón ACR BI-RADS US v2025; alcance dirigido/completo, localización, morfología, características posteriores, vascularidad, hallazgos asociados, axila si evaluada y conducta por categoría. Elastografía complementaria, no permite invalidar morfología.
- No se crean registros adicionales. Validación final y liberación clínica siguen pendientes.
- Fuentes: AIUM Neurosonography Neonates/Infants 2024 (https://onlinelibrary.wiley.com/doi/10.1002/jum.16551); SoR/BMUS Ultrasound Guidelines 2025 (https://www.sor.org/getmedia/73ed50ce-af74-4988-a73d-5f44a9127b79/2025-SoR-and-BMUS-guidelines-9th-Ed-FINAL-v2); AIUM Head/Neck 2023 (https://onlinelibrary.wiley.com/doi/10.1002/jum.16251); AIUM MSK 2023 (https://onlinelibrary.wiley.com/doi/10.1002/jum.16228); WFUMB Liver Elastography 2024 (https://www.umbjournal.org/article/S0301-5629%2824%2900142-X/fulltext); EASL NIT 2021 (https://www.sciencedirect.com/science/article/pii/S0168827821003986); ACR BI-RADS v2025 (https://www.acr.org/Clinical-Resources/Clinical-Tools-and-Reference/Reporting-and-Data-Systems/BI-RADS).
- No se modificaron migraciones, base de datos ni backend ajeno al catálogo.


### Tanda 225 — intervencionismo mamario, mama postratamiento, muñeca y cervicometría (2026-12-25)
- Segunda pasada acumulada: **349/430**; pendientes **81/430**. US: **25/106** revisadas; **81 pendientes**.
- Biopsia/BAAF/BAGB mamaria guiada: se retiran defaults; se incluyen consentimiento, time-out, verificación de lado/sitio, anestesia, incisión, calibre/dispositivo, abordaje, número de muestras, imagen de muestras, clip/localización y complicaciones. Histología y concordancia radiológico-patológica no se presuponen. ACR image-guided breast intervention.
- Mama postquirúrgica/post-radioterapia: se retiran defaults; se detallan cicatriz/lecho, fibrosis, necrosis grasa, seroma/hematoma, lesión sospechosa, ganglios y comparación temporal. Integridad de implante se excluye y conserva plantilla separada.
- Ecografía mamaria unilateral: se elimina orientación/ecogenicidad precargada en placeholders; se adapta al lexicón BI-RADS US v2025 y al alcance focal/unilateral, con categoría final solo si work-up suficiente.
- Muñeca MSK: se amplía evaluación volar/dorsal, flexores y deslizamiento, seis compartimentos extensores con dinámica, mediano/canal carpiano y túnel Guyon según indicación; se limita afirmación sobre ligamentos profundos. AIUM MSK 2023.
- Cervicometría: se refuerza medición transvaginal estandarizada y menor de ≥3 mediciones válidas. Umbral ≤25 mm aplica a singleton sin antecedente de parto pretérmino espontáneo; se distinguen ≤20 mm antes de 24 semanas y 21–25 mm para valoración clínica según SMFM #70 2024. No indicar progesterona/cerclaje/pesario automáticamente desde la plantilla.
- No se crean registros adicionales. Validación final y liberación clínica siguen pendientes.
- Fuentes: ACR Ultrasound-Guided Breast Interventional Procedures (https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=125&ReleaseId=2); ACR BI-RADS v2025 (https://www.acr.org/Clinical-Resources/Clinical-Tools-and-Reference/Reporting-and-Data-Systems/BI-RADS); AIUM MSK US 2023 (https://onlinelibrary.wiley.com/doi/10.1002/jum.16228); SMFM Consult Series #70 2024 (https://publications.smfm.org/publications/560-society-for-maternal-fetal-medicine-consult-series-70/).
- No se modificaron migraciones, base de datos ni backend ajeno al catálogo.


### Tanda 226 — datación, anatomía, tercer trimestre, gemelar y 3D/4D (2026-12-25)
- Segunda pasada acumulada: **354/430**; pendientes **76/430**. US: **30/106** revisadas; **76 pendientes**.
- Datación 1T por CRL: se precisa media de tres mediciones cuando posible, plano neutro y calidad; en ART la EDD se calcula por edad embrionaria/transferencia, no CRL; MSD no es método para EDD y CRL >84 mm no debe usarse para datación. ACOG/AIUM/SMFM; ISUOG.
- Anatomía 2T: se explicita survey por sistemas (cerebro/cráneo, cara, cuello, columna, cuatro cámaras/tractos/3VT, tórax/diafragma, abdomen, extremidades, placenta/cordón) y registro de vistas no obtenidas. Doppler no universal en gestación de bajo riesgo. ISUOG.
- Tercer trimestre: se refuerza EDD fiable, biometría/PFE con fórmula/curva, comparación/intervalo de crecimiento, líquido y placenta; Doppler/BPP solo por indicación. No redatar por biometría tardía ni diagnosticar FGR por cifra aislada. ISUOG 2024.
- Gemelar: corionicidad por membrana/lambda/T y capas antes de 13+6, no solo número de masas placentarias; identificación constante A/B, discordancia, DVP, UA y ACM-PSV para TAPS. Vigilancia ISUOG: DC cada 4 semanas tras primer trimestre/anatomía; MC cada 2 semanas desde 16 semanas, ajustado a complicaciones.
- 3D/4D: se refuerza como complemento de superficie; no sustituye anatomía 2D ni permite excluir anomalías internas por renderizado normal.
- No se crean registros adicionales. Validación final y liberación clínica siguen pendientes.
- Fuentes: ACOG/AIUM/SMFM Methods for Estimating Due Date (https://grin.io/archive/www.acog.org~clinical~clinical-guidance~committee-opinion~articles~2017~05~methods-for-estimating-the-due-date.html); ISUOG 11–14-week scan (https://obgyn.onlinelibrary.wiley.com/doi/full/10.1002/uog.26106); ISUOG mid-trimester scan (https://obgyn.onlinelibrary.wiley.com/doi/10.1002/uog.24888); ISUOG third-trimester scan 2024 (https://onlinelibrary.wiley.com/doi/full/10.1002/uog.27538); ISUOG twin pregnancy 2025 (https://obgyn.onlinelibrary.wiley.com/doi/10.1002/uog.29166).
- No se modificaron migraciones, base de datos ni backend ajeno al catálogo.


### Tanda 227 — páncreas, paratiroides, masas superficiales, cuello y pelvis (2026-12-25)
- Segunda pasada acumulada: **359/430**; pendientes **71/430**. US: **35/106** revisadas; **71 pendientes**.
- Ecografía pancreática: se precisa cobertura de cabeza/proceso unciforme/cuello/cuerpo/cola, colédoco distal, Wirsung medido y región peripancreática; documentar segmentos no visualizados y no afirmar normalidad si cobertura incompleta. AIUM abdomen.
- Paratiroides: se corrige el alcance: US es localización preoperatoria tras hiperparatiroidismo bioquímicamente establecido, no prueba diagnóstica ni de exclusión. US negativa no descarta enfermedad multiglandular/ectopia no visible; correlación con PTH/calcio y modalidades adicionales si discordante. ACR Parathyroid Adenoma.
- Masa superficial: se refuerza US como imagen inicial para lesión superficial y RM/valoración especializada si profunda, creciente o indeterminada; no inferir lipoma/benignidad por ecogenicidad aislada. ACR Soft Tissue Masses 2022.
- Cuello/adenopatías: se retiran defaults y se añade mapa de niveles I–VI, dimensiones, hilio/corteza, necrosis/quistes, calcificaciones y patrón vascular; morfología importa más que tamaño. US no sustituye TC/RM con contraste en masa adulta persistente/de alto riesgo o lesión profunda/multiespacial. AIUM–ACR–SPR–SRU; ACR Neck Mass/Adenopathy.
- Pelvis transabdominal: se eliminan afirmaciones precargadas de vejiga anecoica/normal y ovarios normales; se exige registrar visualización, contexto menstrual/menopáusico, medidas uterinas/endometriales y ovarios visibles, sin normalizar estructuras no vistas. Vejiga llena sin sobredistensión; TV complementaria si indicada. AIUM Pelvis 2024.
- No se crean registros adicionales: páncreas y pelvis son estudios dirigidos por órgano/vía; paratiroides y adenopatías cervicales responden a preguntas distintas; masa superficial general no sustituye mapeo ganglionar cervical.
- Fuentes: AIUM Abdomen/Retroperitoneum (https://onlinelibrary.wiley.com/doi/10.1002/jum.15874); ACR Parathyroid Adenoma (https://gravitas.acr.org/ACPortal/TopicNarrativePdf?topicId=292); ACR Soft Tissue Masses 2022 (https://acsearch.acr.org/docs/69434/Narrative/); AIUM Head/Neck 2023 (https://onlinelibrary.wiley.com/doi/10.1002/jum.16251); ACR Neck Mass/Adenopathy (https://acsearch.acr.org/docs/69504/Narrative/); AIUM Female Pelvis 2024 (https://onlinelibrary.wiley.com/doi/10.1002/jum.16556).
- Validación final y liberación clínica siguen pendientes. No se modificaron migraciones, base de datos ni backend ajeno al catálogo.


### Tanda 228 — Doppler peneano, renal/vesical, rodilla, suprarrenal y tiroides (2026-12-25)
- Segunda pasada acumulada: **364/430**; pendientes **66/430**. US: **40/106** revisadas; **66 pendientes**.
- Eco-Doppler dinámico peneano: se retiran defaults; se exigen fármaco/dosis/tiempos seriados, rigidez lograda, PSV/EDV/RI por lado y limitaciones. Los umbrales publicados son orientativos; ansiedad/dosis insuficiente pueden generar falsos positivos y no debe inferirse disfunción veno-oclusiva sin respuesta suficiente. EAU/AUA.
- Renal/vesical: se refuerzan longitud bipolar, parénquima, pelvis AP, vejiga, residuo solo si medido y jets ureterales si pregunta por obstrucción. Próstata transabdominal solo si solicitada; no Bosniak por ecografía convencional. AIUM 2026.
- Rodilla MSK: se retiran defaults; se detallan cuatro regiones, tendones/bursas, colaterales, menisco periférico, quiste poplíteo con cuello anatómico y nervio fibular común cuando visible. LCA/LCP no se evalúan de forma fiable por US convencional. AIUM 2023.
- Suprarrenales: se retiran defaults y se distingue pediatría (US inicial para masa/hemorragia) de adulto (sensibilidad limitada, especialmente izquierda). US negativa no excluye masa adulta ni estadifica tumor pediátrico. COG/SPR 2023.
- Tiroides: se refuerzan mediciones de ambos lóbulos/istmo, los cinco dominios ACR TI-RADS y puntuación/categoría TR1–TR5 solo si completos; revisión ganglionar breve no sustituye mapeo dedicado.
- No se crean registros adicionales. Validación final/liberación clínica siguen pendientes.
- Fuentes: EAU Erectile Dysfunction (https://uroweb.org/guidelines/sexual-and-reproductive-health/chapter/management-of-erectile-dysfunction); EAU Peyronie's Disease (https://uroweb.org/guidelines/sexual-and-reproductive-health/chapter/penile-curvature); AUA ED Guideline (https://www.auanet.org/Documents/Guidelines/PDF/ED%20Website%20Final.pdf); AIUM Abdomen 2026 (https://onlinelibrary.wiley.com/doi/pdfdirect/10.1002/jum.70430); AIUM MSK 2023 (https://onlinelibrary.wiley.com/doi/10.1002/jum.16228); COG/SPR Pediatric Adrenal Tumors (https://onlinelibrary.wiley.com/doi/10.1002/pbc.29973); ACR TI-RADS (https://www.acr.org/Clinical-Resources/Reporting-and-Data-Systems/TI-RADS).
- No se modificaron migraciones, base de datos ni backend ajeno al catálogo.


### Tanda 229 — mapeo ganglionar, elastografía tiroidea, tobillo y próstata (2026-12-25)
- Segunda pasada acumulada: **369/430 entradas de auditoría**; pendientes **61/430**. US: **45/106 entradas revisadas**, 61 pendientes. El catálogo activo pasa de **430 a 429 plantillas** por consolidación de un duplicado; la fila histórica de auditoría se conserva y se marca como consolidada.
- Mapeo ganglionar cervical: se delimita como survey oncológico sistemático bilateral por niveles II–VI (I/VII según indicación), distinto de la ecografía focal de masa cervical. Se miden ganglios anormales y se describe morfología; no medir todos los ganglios normales.
- Elastografía tiroidea: **duplicado consolidado y retirado del catálogo activo**. Era el mismo examen B-mode tiroideo con una adquisición complementaria opcional, no una pregunta/procedimiento distinto. Sus campos de técnica, ROI, calidad, resultado y limitaciones se integraron en la plantilla principal de tiroides. ACR TI-RADS continúa calculándose solo con B-mode; la elastografía no aporta categoría/umbral universal.
- Tobillo MSK: protocolo AIUM por cuatro regiones (anterior, medial, lateral, posterior), con tendones, recesos, ligamentos accesibles y dinámica; fascia plantar/antepié permanecen en estudio de pie.
- TRUS próstata: actualizado con AIUM 2025 (ápex-base, volumen por 3 ejes/planimetría, zonas, cápsula, grasa periprostática, uretra y vesículas seminales). No diagnostica ni excluye cáncer ni asigna PI-RADS.
- Biopsia prostática guiada por TRUS: se documentan vía de aguja transperineal/transrectal, sistemática/dirigida/fusión RM-US, objetivos, cilindros por sector, frascos, anestesia y complicaciones. Profilaxis infecciosa depende de la vía y protocolo; no se precarga antibiótico. Se conserva una sola plantilla con selección de abordaje, porque el registro de procedimiento/muestras es común y la vía queda explícita; la EAU prefiere TP por menor riesgo infeccioso en conjunto.
- Se retiran defaults ocultos de TRUS diagnóstica y biopsia prostática. La elastografía se integra en la plantilla tiroidea principal; el ID de add-on queda fuera del catálogo activo.
- Fuentes: AIUM Head/Neck 2023 (https://onlinelibrary.wiley.com/doi/10.1002/jum.16251); ACR elastography white paper (https://gravitas.acr.org/PPTS/DownloadPreviewDocument?DocId=37); AIUM MSK 2023 (https://onlinelibrary.wiley.com/doi/10.1002/jum.16228); AIUM Prostate 2025 (https://onlinelibrary.wiley.com/doi/10.1002/jum.70128); EAU Prostate Cancer 2025 (https://uroweb.org/guidelines/prostate-cancer/chapter/diagnostic-evaluation).
- Validación final y liberación clínica siguen pendientes. No se modificaron migraciones, base de datos ni backend ajeno al catálogo.


### Tanda 230 — Doppler transcraneal, cava, TVP, portal y aorta (2026-12-25)
- Segunda pasada acumulada: **374/430 entradas de auditoría**; pendientes **56/430**. US: **50/106 entradas revisadas**; **56 pendientes**. Catálogo activo: **429 plantillas** (una consolidación de duplicado en T229).
- TCD hemodinámico general: se precisan vasos/ventanas/profundidades, velocidades media/PSV/EDV y PI, además de variables fisiológicas (edad, CO₂, anemia, ventilación, temperatura y estado). No aplicar criterios de vasoespasmo, drepanocitosis, microémbolos o shunt si no se realiza el protocolo específico; velocidad aislada no diagnostica estenosis anatómica. AIUM TCD 2023.
- VCI: evaluación focal de permeabilidad/obstrucción con segmentos y tributarias; ondas de ambas femorales comunes/ilíacas para signos indirectos de obstrucción proximal. Un patrón monopásico puede reflejar trombo/estenosis/compresión, no localiza la causa; segmentos no visualizados no se consideran normales. No estimar presión AD ni congestión.
- TVP miembros inferiores: se actualiza a AIUM Peripheral Venous 2024: compresión seriada ≤2 cm, femoral común/femoral/profunda/poplítea/tibiales posteriores/peroneas y GSV-SFJ; ondas espectrales bilaterales CFV/EIV; se diferencia aguda, postrombótica crónica e indeterminada. Estudio proximal limitado no excluye TVP de pantorrilla.
- Doppler portal/hepático: porta principal/ramas, esplénica/VMS, venas hepáticas/VCI, ángulo/dirección/velocidad, colaterales y trombosis. Velocidad portal aislada no cuantifica presión/gradiente. Vigilancia TIPS sigue en plantilla separada.
- Aorta abdominal AAA: actualización AIUM 2025/ACC-AHA 2022: diámetro externo-externo perpendicular al eje; ≥3,0 cm AAA, 2,5–2,9 subaneurismático; intervalos por diámetro y sexo. Ecografía no excluye rotura ni reemplaza TC para planificación si indicado.
- No se crean registros adicionales; se mantienen separados TCD general/vasoespasmo, cava/portal, TVP/reflujo y AAA/TIPS por pregunta y protocolo.
- Fuentes: AIUM TCD 2023 (https://onlinelibrary.wiley.com/doi/10.1002/jum.16234); AIUM Peripheral Venous 2024 (https://onlinelibrary.wiley.com/doi/10.1002/jum.70049); IVC imaging review (https://pmc.ncbi.nlm.nih.gov/articles/PMC4862858/); Society for Vascular Medicine/SVU Doppler waveform consensus (https://journals.sagepub.com/doi/10.1177/1358863X20937665); AIUM Aorta 2025 (https://onlinelibrary.wiley.com/doi/10.1002/jum.70167); ACC/AHA Aortic Disease 2022 (https://www.jacc.org/doi/10.1016/j.jacc.2022.08.004).
- Validación final/liberación clínica siguen pendientes; no se modificaron migraciones, base de datos ni backend ajeno al catálogo.


### Tanda 231 — vasoespasmo HSA, troncos supraaórticos, arterias periféricas y escroto (2026-12-25)
- Segunda pasada acumulada: **379/430 entradas de auditoría**; pendientes **51/430**. US: **55/106 entradas revisadas**; **51 pendientes**. Catálogo activo: **429 plantillas**.
- TCD para vasoespasmo post-HSA: se retiran defaults; se incorpora MFV y relación de Lindegaard (ACM/ACI extracraneal ipsilateral), variables de hiperemia/anemia/CO₂ y comparación seriada. No diagnosticar DCI por TCD aislado ni aplicar criterios sin contexto. AIUM TCD 2023.
- Troncos supraaórticos: se corrige versión de criterios: **IAC 2021**, no 2023. Se explicita uso combinado de PSV/EDV/ratio/placa, near-occlusion con velocidades variables, presión interbraquial y evaluación de robo subclavio; IMT no gradúa estenosis.
- Arterial EEII: actualización AIUM 2025/ACC-AHA PAD 2024; ondas por segmento y PSV/ratio; ABI fisiológico con categorías anormal ≤0,90, borderline 0,91–0,99, normal 1,00–1,40, no compresible >1,40; TBI/presión digital cuando no compresible. ABI y dúplex anatómico son complementarios, no equivalentes.
- Arterial EESS: presión bilateral, segmentos subclavia/axilar/braquial/radial/cubital, flujo vertebral y respuesta a hiperemia para robo. TOS provocador y FAV/AVG se mantienen en protocolos específicos.
- Escrotal no urgente: protocolo bilateral, supino/de pie, respiración/Valsalva, diámetro venoso ≥3 mm y reflujo >2 s en bipedestación; volumen testicular por fórmula de Lambert L×W×H×0,71. Torsión/escroto agudo explícitamente fuera de esta plantilla.
- No se crean registros adicionales. Validación final/liberación clínica siguen pendientes.
- Fuentes: AIUM TCD 2023 (https://onlinelibrary.wiley.com/doi/10.1002/jum.16234); IAC Carotid Diagnostic Criteria Update 2021 (https://intersocietal.org/wp-content/uploads/2021/06/IAC_Carotid_Diagnostic_Criteria_Update_2021.pdf); AIUM Peripheral Arterial 2025 (https://pmc.ncbi.nlm.nih.gov/articles/PMC13489646/); ACC/AHA PAD 2024 (https://www.jacc.org/doi/full/10.1016/j.jacc.2024.02.013); ESUR-SPIWG Varicocele (https://www.esur.org/wp-content/uploads/2025/03/ESUR-SPIWG-varicocele-II.pdf); EAU Male Infertility (https://uroweb.org/guidelines/sexual-and-reproductive-health/chapter/male-infertility).
- No se modificaron migraciones, base de datos ni backend ajeno al catálogo.


### Tanda 232 — reflujo venoso, venoso EESS, vías biliares y TVUS (2026-12-25)
- Segunda pasada acumulada: **384/430 entradas de auditoría**; pendientes **46/430**. US: **60/106 entradas revisadas**; **46 pendientes**. Catálogo activo: **429 plantillas**.
- Reflujo venoso EEII: criterios SVS/AVF/AVLS 2023: >500 ms en troncos superficiales/tibiales/femoral profunda/perforantes; >1 s en CFV/femoral/poplítea; perforante patológica C2 >500 ms hacia afuera y >3,5 mm. No hay diámetro mínimo de tronco que defina reflujo patológico; paciente de pie cuando posible, Valsalva proximal y aumento distal para segmentos distales. El reflujo se traza hasta su fuente.
- Venoso EESS: actualizado a AIUM 2024: segmentos accesibles braquiocefálicos, yugulares, subclavias, axilares, braquiales, cefálica y basílica; compresión solo donde anatómicamente posible. Obstrucción central puede quedar limitada por falta de visualización de braquiocefálicas/VCI superior; acceso FAV/AVG y mapeo preoperatorio permanecen en protocolos separados.
- Vías biliares/vesícula: se retiran defaults; ayuno ideal ≥4 h para distensión, posición/maniobras para movilidad de cálculos, pared anterior y Murphy, colédoco inner-to-inner con nivel indicado. No usar 6 mm como corte universal ni excluir obstrucción si segmento distal no se visualiza. AIUM abdomen.
- TVUS ginecológica: se refuerzan medición endometrial doble capa/contexto ciclo-menopausia, miomas FIGO, signos MUSA de adenomiosis y O-RADS US solo en masas anexiales elegibles. O-RADS no aplica a ectópico/torsión/PID.
- TVUS embarazo temprano: actualizada al léxico SRU 2024/ACR; PUL solo cuando no se identifica IUP ni ectópico; criterios conservadores CRL ≥7 mm sin actividad o MSD ≥25 mm sin embrión; criterios temporales ≥11 días tras saco con YS o ≥14 días tras saco sin YS. No usar β-hCG discriminatoria ni «ring of fire» aislados para diagnosticar ectópico/pérdida; seguimiento si no cumple criterios y urgencia ante inestabilidad/hemoperitoneo.
- No se crean registros adicionales; se mantienen separados TVUS ginecológica y embarazo temprano, reflujo/TVP, y venoso EESS/acceso FAV.
- Fuentes: SVS/AVF/AVLS Varicose Veins 2023 (https://pmc.ncbi.nlm.nih.gov/articles/PMC11523430/); AIUM Peripheral Venous 2024 (https://onlinelibrary.wiley.com/doi/10.1002/jum.70049); AIUM Abdomen (https://onlinelibrary.wiley.com/doi/10.1002/jum.15874); ACR O-RADS US (https://www.acr.org/Clinical-Resources/Clinical-Tools-and-Reference/Reporting-and-Data-Systems/O-RADS/Ultrasound); SRU First-Trimester US Lexicon 2024 (https://assets.noviams.com/novi-file-uploads/smfm/Publications_and_Guidelines/Endorsed_Documents/SRU_Lexicon_for_First_Trimester_US_AJOG_PDF_for_Posting.pdf); ACR First Trimester Bleeding (https://acsearch.acr.org/list/TopicNarrativePdf?topicId=118).
- Validación final/liberación clínica siguen pendientes; no se modificaron migraciones, base de datos ni backend ajeno al catálogo.


### Tanda 233 — renal/mesentérico y ecografía pediátrica (2026-12-25)
- Segunda pasada acumulada: **389/430 entradas de auditoría**; pendientes **41/430**. US: **65/106 entradas revisadas**; **41 pendientes**. Catálogo activo: **429 plantillas**.
- Arterias renales: actualización AIUM Native Renal Vessels; PSV proximal/medio/hiliar, ratio renal-aórtico con PSV aórtica medida al nivel de origen, búsqueda de arterias accesorias, turbulencia postestenótica y tardus-parvus intrarrenal. Criterios frecuentes de estenosis ≥60% combinan PSV ≥180 cm/s, RAR ≥3,5 y turbulencia; no usar ratio/velocidad aislados ni declarar normal si origen no se visualiza.
- Arterias mesentéricas: ayuno 6–8 h, celíaco/AMS/AMI, PSV/EDV, ángulo y variación respiratoria. Criterios frecuentes >70%: celíaco PSV >200/EDV >55 cm/s; AMS PSV >275/EDV >45 cm/s. No diagnosticar síndrome de ligamento arcuato medio ni isquemia mesentérica solo por velocidad; requiere clínica y confirmación anatómica cuando indicada.
- Columna neonatal/infantil: actualización AIUM 2026; conus habitualmente a nivel L2–L3 o superior, límite inferior medio L3 especialmente en prematuros; filum <2 mm; saco tecal S2, movilidad y nivel vertebral por conteo fiable. Hoyuelo de alto riesgo si base no visible, >2,5 cm del ano o estigmas asociados; hoyuelo simple bajo tiene bajo rendimiento.
- Apendicitis pediátrica: apéndice desde base a punta, diámetro externo >6 mm, pared >3 mm, compresibilidad, hiperemia y signos secundarios. No visualización sin signos secundarios reduce probabilidad pero no siempre excluye; si US indeterminada y persiste sospecha, MRI/CT según ACR/IDSA 2024.
- Invaginación pediátrica: tipo ileocólica vs enteroentérica, signo diana/pseudorriñón, longitud/diámetro, punto guía, peristalsis, perfusión y signos de obstrucción/complicación. Repetir barrido para documentar resolución de invaginación de intestino delgado transitoria; reducción neumática/hidrostática se documenta en procedimiento separado.
- No se crean registros adicionales. Validación final/liberación clínica siguen pendientes.
- Fuentes: AIUM Native Renal Vessels (https://onlinelibrary.wiley.com/doi/10.1002/jum.16353); Mesenteric/Renal Arterial Duplex Review 2023 (https://journals.sagepub.com/doi/10.1177/1358863X231172247); AIUM Neonatal Spine 2026 (https://onlinelibrary.wiley.com/doi/10.1002/jum.70507); ACR Suspected Appendicitis Child (https://acsearch.acr.org/list/TopicNarrativePdf?topicId=273); IDSA Intra-abdominal Infections 2024 (https://www.idsociety.org/practice-guideline/intra-abdominal-infections/); ACR Suspected Intussusception Child (https://acsearch.acr.org/list/TopicNarrativePdf?topicId=351).
- No se modificaron migraciones, base de datos ni backend ajeno al catálogo.


### Tanda 234 — ecografía pediátrica, urgencias y trasplante renal (2026-12-25)
- Segunda pasada acumulada: **394/430**; pendientes **36/430**. Ecografía (US): **70/106** revisadas; **36 pendientes**. Las otras modalidades mantienen segunda pasada completada según el registro.
- **Píloro:** se refuerza medición ortogonal de una sola capa muscular, longitud sobre el eje del canal y observación dinámica prolongada para distinguir piloroespasmo de obstrucción fija. Se evita el diagnóstico por un único umbral, considerando edad, peso y prematuridad.
- **Riñón/vías urinarias pediátricas:** APD de pelvis en plano transversal a nivel hiliar, posición y distensión vesical documentadas, clasificación UTD P1/P2/P3 según el hallazgo de mayor riesgo y sus componentes. El primer estudio posnatal suele diferirse hasta después de 48 h si no hay indicación urgente; sospecha de obstrucción baja/alto riesgo no debe esperar.
- **Escroto agudo:** Doppler de bajo flujo y comparación bilateral, cordones seguidos hasta canal inguinal; el flujo conservado no excluye torsión y la imagen no debe retrasar valoración quirúrgica.
- **Torsión anexial:** se precisan volúmenes bilaterales, morfología estromal, folículos, pedículo y trompa. El flujo Doppler conservado no excluye torsión por irrigación dual/intermitencia; vía transvaginal solo cuando sea apropiada y consentida.
- **Doppler de injerto renal:** se explicitan arterias múltiples, mediciones por segmentos/anastomosis, vasos receptores, relación PSV cuando sea válida, vena y muestreo intrarrenal. No usar PSV o RI aislados para diagnosticar estenosis/rechazo.
- Se mantienen cinco plantillas separadas sin splits adicionales: píloro, renal pediátrica, escroto agudo, torsión anexial y trasplante tienen preguntas/protocolos diferenciados. Validación final y liberación clínica siguen pendientes; no se modificaron migraciones, base de datos ni backend ajeno al catálogo.
- Fuentes: BMUS/SoR Guidelines for Professional Ultrasound Practice, rev. 8 (2025); AAP Perinatal Urinary Tract Dilation Clinical Report (2025); EAU Paediatric Urology; ACR Acute Onset of Scrotal Pain (2024); ACOG Committee Opinion 783—Adnexal Torsion; AIUM Practice Parameter for Solid Organ Transplants (2024); EAU Renal Transplantation.

### Tanda 235 — TIPS, EVAR y vigilancia vascular (2026-12-25)
- Segunda pasada acumulada: **399/430 filas de auditoría**; pendientes **31/430**. US: **75/106 filas revisadas**, **31 pendientes**. Catálogo activo: **429 plantillas** (la fila consolidada de elastografía tiroidea permanece en el registro histórico, no en el catálogo).
- **TIPS:** muestreo reproducible por segmentos, comparación con basal y cambios clínicos. Se conserva vigilancia Doppler a 4–6 semanas y luego cada 6 meses/si sospecha, según EASL 2025. Doppler no mide el gradiente portosistémico invasivo; sospecha clínica/sonográfica conduce a valoración y venografía con medición invasiva según equipo.
- **EVAR infrarrenal estándar:** se precisa medición del saco perpendicular al eje aórtico, convención de bordes y comparación de modalidad/método equivalentes. Se enfatiza CTA inicial dentro de 30 días para endofuga, solapamiento y longitud de sellado; el dúplex no sustituye esa evaluación. Riesgo y seguimiento deben estratificarse según ESVS 2024/SVS; tipo I/III, pérdida de sellado o crecimiento significativo requieren comunicación prioritaria.
- **FAV nativa:** se mejoran medidas reproducibles de diámetro, profundidad, longitud utilizable y flujo volumétrico. KDOQI 2019 prioriza monitorización clínica y no recomienda imagen rutinaria adicional ni angioplastia preemptiva sin indicadores clínicos persistentes.
- **AVG protésico:** se diferencian lesiones de inflow, cuerpo, anastomosis venosa y outflow; no se extrapolan criterios de FAV nativa. KDOQI no sugiere vigilancia rutinaria adicional por imagen/flujo ni intervención preemptiva sin indicadores clínicos.
- **Bypass infrainguinal autógeno:** se mantiene calendario ACC/AHA 2024 (ABI y dúplex 1–3 meses, 6 y 12 meses, anual) como razonable; la evidencia para vigilancia rutinaria de bypass protésico es incierta y no se extrapola.
- Se mantienen cinco protocolos separados: TIPS, EVAR, FAV, AVG y bypass venoso autógeno representan dispositivos, anatomía y criterios de vigilancia distintos. Validación final y liberación clínica siguen pendientes.
- Fuentes: EASL Clinical Practice Guidelines on TIPS (2025); ESVS 2024 Abdominal Aorto-Iliac Aneurysm Guidelines; SVS AAA Guidelines; KDOQI Vascular Access Guideline (2019); 2024 ACC/AHA Peripheral Artery Disease Guideline.

### Tanda 236 — vigilancia vascular y neurosonografía (10 plantillas) (2026-12-25)
- Segunda pasada acumulada: **409/430 filas de auditoría**; pendientes **21/430**. US: **85/106 filas revisadas**, **21 pendientes**. Catálogo activo: **429 plantillas**.
- **Bypass infrainguinal protésico:** evaluación por segmentos (inflow, anastomosis, conducto y outflow), ABI y comparación basal. ACC/AHA 2024 considera incierta la efectividad de vigilancia rutinaria ABI+DUS en asintomáticos; no se hereda calendario del bypass autógeno.
- **Mapeo venoso para bypass:** continuidad, diámetro, longitud, profundidad, ramas y trombosis; la safena mayor se mapea en candidatos a bypass por CLTI. No convertir 3 mm en umbral universal de aptitud.
- **Mapeo preoperatorio de acceso HD:** KDOQI 2019 sugiere ecografía selectiva, especialmente en alto riesgo. Se recogen arterias/venas, profundidad, longitud, distensibilidad y drenaje central; no existe diámetro mínimo universal y vasos <2 mm requieren evaluación cuidadosa.
- **DASS/DHIS:** perfusión digital basal y con compresión, presión/índice dedo-brazo y PVR si disponibles; registrar última diálisis/ultrafiltración y enfermedad arterial fija. Flujo retrógrado distal aislado no establece síndrome ni justifica intervención.
- **TOS arterial:** maniobras protocolizadas, posición/ángulo, síntomas y recuperación; la compresión posicional aislada puede existir en asintomáticos y no confirma síndrome. CTA/MRA posicional puede definir anatomía cuando la sospecha es significativa.
- **TOS venoso:** evaluación en neutro y maniobras protocolizadas, compresión solo donde es anatómicamente posible y documentación de segmentos centrales no valorables. El colapso/reducción de calibre con abducción puede verse en asintomáticos; correlacionar con síntomas, trombosis, colaterales y anatomía.
- **Plexo braquial:** rastreo sistemático C5–T1 extraforaminal, troncos, divisiones/cordones y ramas accesibles; límites de raíces intraforaminales, lesión preganglionar y región retroclavicular. RM y electrodiagnóstico siguen siendo complementarios.
- **Nervio mediano/túnel carpiano:** CSA en entrada con trazado dentro del epineuro y método reproducible. No usar corte universal para diagnóstico ni graduar severidad electrofisiológica con US aislada.
- **Nervio cubital/codo:** rastreo completo, CSA/diámetro en niveles reproducibles y dinámica de subluxación. AANEM recomienda CSA o diámetro para confirmar/localizar neuropatía (nivel B); subluxación aislada no equivale a neuropatía.
- **Nervio ciático:** segmento extrapelviano accesible y límites por profundidad; no extrapolar a raíces/plexo lumbosacro ni atribuir síndrome piriforme por proximidad anatómica aislada.
- Se mantienen separados bypass protésico/autógeno, mapeo de bypass/mapeo de acceso, DASS, TOS arterial/venoso, plexo braquial y mononeuropatías por territorio y pregunta clínica. No se crean registros adicionales.
- Fuentes: ACC/AHA PAD Guideline 2024; KDOQI Vascular Access Guideline 2019; AIUM Postoperative Hemodialysis Access Ultrasound; ASDIN white paper on HAIDI; SVS Reporting Standards for TOS; ACR Thoracic Outlet Syndrome; AIUM/ACR/SPR/SSR/SRU MSK Ultrasound Practice Parameter (2023); AANEM Ulnar Neuropathy US Guideline (2021).
- Validación final/liberación clínica siguen pendientes; no se modificaron migraciones, base de datos ni backend ajeno al catálogo.

### Tanda 237 — nervios sural/safeno, SIS, HyCoSy y MES TCD (2026-12-25)
- Segunda pasada acumulada: **419/430 filas de auditoría**; pendientes **11/430**. US: **95/106 filas revisadas**, **11 pendientes**. Catálogo activo: **429 plantillas**.
- **Nervio sural:** se precisa rastreo desde región retromaleolar lateral hacia pantorrilla, relación con safena menor/Aquiles y variantes; la no visualización por pequeño calibre no excluye lesión. No usar CSA aislada.
- **Nervio safeno/rama infrapatelar:** se documentan canal aductor, rama infrapatelar y relaciones posquirúrgicas; se diferencia del nervio para vasto medial y se exige concordancia sensitiva.
- **SIS:** actualizada a AIUM 2025: fase folicular, excluir embarazo, ecografía basal, asepsia/purgado del catéter, salina estéril y evaluación de cavidad; medir capas endometriales por separado y revisar segmento inferior/canal tras desinflar balón. No inferir permeabilidad tubárica.
- **HyCoSy:** actualizada a AIUM 2025: medio apropiado, visualización en tiempo real desde porción intersticial hasta fimbria, documentar derrame y lateralización. Derrame pélvico demuestra al menos una trompa permeable, pero no siempre identifica cuál; espasmo/reflujo/limitación no equivalen a obstrucción definitiva.
- **MES TCD:** se establece duración objetivo mínima de 30 min cuando factible, vaso/profundidad, calidad y duración real; criterios HITS (<300 ms, ≥3 dB, unidireccionalidad y sonido característico) y confirmación visual/auditiva manual incluso con software automático. Se separa de test de shunt con contraste y de vasoespasmo.
- Se mantienen SIS y HyCoSy separadas por objetivo (cavidad vs permeabilidad tubárica); sural y safeno por territorio neural; MES por pregunta de embolización. No se crean nuevos registros.
- Fuentes: AIUM Practice Parameter Sonohysterography/HyCoSy 2025; AIUM Practice Parameter TCD; AIUM/ACR/SPR/SSR/SRU MSK Ultrasound Practice Parameter (2023); Neuromuscular Ultrasound in Clinical Practice; reviews of sural/saphenous nerve sonography.

### Tanda 238 — neurosonografía periférica de miembro inferior y ramas radiales (2026-12-25)
- Segunda pasada acumulada: **414/430 filas de auditoría**; pendientes **16/430**. US: **90/106 filas revisadas**, **16 pendientes**. Catálogo activo: **429 plantillas**.
- **Nervio fibular común:** rastreo continuo alrededor de cabeza/cuello fibular, medición en corte transversal verdadero para evitar sobreestimación oblicua y búsqueda de ganglión tibiofibular proximal. No usar CSA aislada como umbral universal.
- **Nervio tibial/túnel tarsiano:** evaluación estructural selectiva, no prueba rutinaria inicial; CSA proximal/intra/distal sin umbral universal y búsqueda de masas/variantes. ACOEM 2026 y AIUM MSK.
- **Neuroma de Morton:** continuidad neural, maniobra de Mulder con desplazamiento plantar y reproducción de síntomas; diferenciar de bursa intermetatarsiana dorsal, típicamente compresible. Un hallazgo puede ser incidental.
- **Nervio radial/ramas:** rastreo del surco espiral, bifurcación, rama profunda/interósea posterior por supinador/arcada de Frohse y rama superficial radial; medidas en corte corto verdadero y límites de visualización de ramas pequeñas.
- **Nervio cutáneo femoral lateral:** trayecto/variantes respecto a EIAS y ligamento inguinal, carácter puramente sensitivo y limitaciones de la ecografía; no visualización/CSA normal no excluye meralgia.
- Se mantienen cinco protocolos anatómicos diferenciados; no se fusionan en una plantilla genérica de neurosonografía ni se crean variantes por umbral/medición.
- Fuentes: AIUM/ACR/SPR/SSR/SRU MSK Ultrasound Practice Parameter (2023); Neuromuscular Ultrasound in Clinical Practice; ACOEM Ankle and Foot Disorders (2026); Sonographic Anatomy of Morton Neuroma (2023); Ultrasound in Radial Neuropathies (2019); LFCN Ultrasound Review (2021).


### Tanda 239 — shunt TCD, implantes mamarios y partes blandas (2026-12-25)
- Segunda pasada acumulada: **424/430 filas de auditoría**; pendientes **6/430**. US: **100/106 filas revisadas**, **6 pendientes**. Catálogo activo: **429 plantillas**.
- **Shunt derecha-izquierda por TCD:** se documentan vaso/profundidad, contraste, reposo/Valsalva, calidad de opacificación y escala validada. TCD detecta shunt funcional, pero no localiza PFO ni distingue por sí solo origen intracardíaco/intrapulmonar; no recomendar cierre por TCD aislado.
- **Implantes mamarios:** se corrige la recomendación de vigilancia: en silicona asintomática, US o MRI sin contraste a 5–6 años y luego cada 2–3 años según FDA/ACR; en salinos asintomáticos no se recomienda imagen rutinaria. Se incorpora alerta por seroma tardío, masa o adenopatía ante posible BIA-ALCL y se diferencia de cribado de cáncer mamario.
- **Colección/absceso:** se diferencia celulitis/flegmón de colección organizada, con evaluación de vascularidad central/periférica y extensión; mapear estructuras nobles y excluir pseudoaneurisma antes de cualquier drenaje. US no establece etiología infecciosa por sí sola.
- **Hematoma:** se describe fase/arquitectura sin datar por ecogenicidad aislada; flujo interno obliga a considerar pseudoaneurisma/lesión vascular o masa. Correlacionar con mecanismo, fecha y anticoagulación.
- **Cuerpo extraño:** se documentan material sospechado, artefacto, profundidad, orientación, marca cutánea y relación con estructuras; una ecografía negativa no excluye objetos pequeños/profundos/no conspicuos.
- Se mantienen separados shunt TCD, MES TCD y vasoespasmo; implantes y cribado mamario; absceso, hematoma y cuerpo extraño. No se crean registros adicionales.
- Fuentes: AIUM TCD Practice Parameter; ACR Breast Implant Evaluation 2025; FDA Breast Implant Labeling/Complications; AIUM MSK Ultrasound Practice Parameter; reviews of soft-tissue infection ultrasound.


### Tanda 240 — desagregación de hernias y cierre de segunda pasada (2026-12-25)
- **Segunda pasada completada: 431/431 filas de auditoría. Pendientes: 0.** La ampliación de una fila se debe a una desagregación clínica real, no a duplicación artificial.
- **Catálogo activo: 430 plantillas** (antes 429). **US: 106 plantillas activas** (antes 105). Registro de auditoría: 431 filas; la diferencia de una fila respecto al catálogo corresponde al registro histórico consolidado de elastografía tiroidea, que no es plantilla activa.
- **Desagregación real: hernia de pared abdominal vs hernia inguinal/femoral.** La plantilla original conserva solo hernias umbilicales, ventrales, incisionales, lumbares y Spigel. Se crea `f1a0c002-0005-4000-8000-000000000001` para hernias inguinales directas/indirectas y femorales. Los flujos requieren territorios, maniobras y referencias anatómicas diferentes: pared/peritoneo/capas musculares frente a vasos epigástricos inferiores, ligamento inguinal y vasos femorales. El catálogo aumenta de 429 a 430.
- **Ganglión:** se refuerza documentación de comunicación articular/tendinosa solo si demostrada, Doppler/compresibilidad y diferenciación de lesión sólida/vascular; no aspiración automática.
- **Ecografía MSK de mano y pie:** se precisan coberturas anatómicas, maniobras dinámicas y límites frente a muñeca/tobillo y protocolos neuromusculares dedicados.
- **TCD pediátrico en drepanocitosis:** se explicitan edades 2–16 años y fenotipos HbSS/HbSβ0, vasos ACI distal/ACM proximal, TAMMV en TCD no imagen frente a TAMX en TCCD y umbrales diferentes; no usar PSV ni indicar transfusión desde el informe.
- **Ecografía 11–14 semanas:** se precisa TN válida con CRL 45–84 mm, plano medio-sagital, feto neutro, amnios separado, tres mediciones y uso de la mayor; se refuerza anatomía temprana mínima sistemática. No calcular riesgo con marcadores aislados.
- Las seis entradas originales quedan revisadas; se incorpora la séptima plantilla de hernia inguinal/femoral como nueva fila revisada. **Validación clínica final: 0/431 aprobadas; liberación clínica: 0/431 aprobadas.** La segunda pasada no equivale a validación final ni autorización de producción.
- Fuentes: ACR Appropriateness Criteria Hernia (2022); AIUM Abdomen/Retroperitoneum Practice Parameter; AIUM MSK Ultrasound Practice Parameter (2023); ASH SCD Cerebrovascular Guideline (2020); ISUOG 11–14-week Ultrasound Guideline (2023); ACR Breast Implant Evaluation 2025 (tanda previa).
- No se modificaron migraciones, base de datos ni backend ajeno al catálogo.


### Tanda 241 — hernia dinámica, ganglión, mano/pie MSK y drepanocitosis (2026-12-25)
- Segunda pasada acumulada: **431/431 filas de auditoría**; pendientes **0/431**. US: **107/107 filas de auditoría revisadas**; **0 pendientes**. Catálogo activo: **430 plantillas**, de ellas **106 US**.
- Hernia pared/inguinal: se explicita examen en reposo, Valsalva y bipedestación; cuello, contenido, reducibilidad, relación con vasos epigástricos para directa/indirecta y vasos femorales/ligamento para femoral. No diagnosticar estrangulación por US aislada.
- Ganglión: se detallan tres ejes, contenido/pared/septos, compresibilidad, vascularidad interna/periférica y cuello/comunicación solo si demostrado; diferenciar bursitis y lesión sólida vascular.
- Mano MSK: se amplía a poleas A1–A5, flexores/extensores, placas volares, ligamentos colaterales, bandas sagitales/hood extensor y dinámica.
- Pie MSK: se amplía fascia plantar completa, placas plantares con estrés, espacios intermetatarsianos, maniobra de Mulder y diferenciación neuroma vs bursitis; tobillo y nervios interdigitales siguen protocolos dedicados.
- TCD drepanocitosis: se alinea con ASH 2020 y AHA 2024; cribado HbSS/HbSβ0 de 2–16 años; TCD no imagen TAMMV normal <170, condicional 170–199, anormal ≥200; TCCD TAMX ≥185 en dos mediciones o >205 en una. Umbrales no intercambiables; no usar PSV ni extrapolar a HbSC. Se mantiene técnica no imagen vs TCCD explícita.
- No se crean registros adicionales. Validación final/liberación clínica siguen pendientes.
- Fuentes: AIUM MSK 2023 (https://onlinelibrary.wiley.com/doi/10.1002/jum.16228); Washington Groin Hernia Protocol 2024 (https://depts.washington.edu/usrad/wordpress/wp-content/uploads/2024/04/Hernia-Protocol-3.2024-1.pdf); ASH SCD Cerebrovascular Guideline 2020 (https://ashpublications.org/bloodadvances/article/4/8/1554/454384/); AHA/ASA Primary Stroke Prevention 2024 (https://www.ahajournals.org/doi/10.1161/STR.0000000000000475).
- No se modificaron migraciones, base de datos ni backend ajeno al catálogo.


### Tanda 242 — limpieza global de defaults heredados (2026-12-25)
- El barrido estático global encontró **152 objetos `defaults` no vacíos** que persistían fuera de US: **116 CR, 33 NM y 3 PT**. Los 152 se vaciaron (`defaults: {}`); las secciones ya tenían placeholders específicos, cuatro secciones requeridas, `default_text` vacío y no requerían copiar esos textos a nuevos hallazgos.
- Verificación global posterior: **430 plantillas activas**, **430 UUID únicos**, cuatro secciones en cada plantilla, placeholders no vacíos, `defaults` vacíos y `default_text` vacío. La fila de auditoría consolidada T229 se conserva por trazabilidad; por eso hay **431 filas de auditoría** para 430 plantillas activas.
- Segunda pasada: **431/431 filas revisadas**, **0 pendientes**. Validación final clínica: **0 aprobadas**; todas siguen pendientes de validación final independiente y no se liberan automáticamente.
- Se añadió una aserción global al test de catálogo para impedir que vuelvan a introducirse `defaults` o `default_text` en cualquier modalidad.
- Este cierre es limpieza de valores precargados, no aprobación clínica ni sustituto de revisión por especialistas. No se modificaron migraciones, base de datos ni backend ajeno al catálogo.
