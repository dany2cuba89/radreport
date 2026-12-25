# Inventario de auditoría clínica del catálogo RadReport

Rama: `feat/hardcoded-radiology-catalog`  
PR: https://github.com/dany2cuba89/radreport/pull/2  
Última actualización: Tanda 74.

## Estado global

- Definiciones hardcoded: **515**.
- Activas: **392**.
- Inactivas/históricas: **123**.
- UUID únicos: **515**.
- UUID con revisión individual documentada: **355**.
- Pendientes de revisión individual: **160**.

«Revisado» significa que el UUID aparece en una revisión individual de `AUDITORIA_CLINICA_EXTERNA.md`; no equivale a certificación clínica ni a validación externa de cada frase. Los UUID históricos inactivos se conservan y también requieren trazabilidad cuando corresponda.

## Corregido

- Catálogo oficial hardcoded en ocho JSON; SQL reservado a plantillas personalizadas.
- UUID históricos conservados; no se reciclan identificadores.
- Cuatro secciones estables por plantilla: `technique`, `findings`, `impression`, `recommendations`.
- Tandas clínicas 1–74 documentadas con decisiones y fuentes en `docs/AUDITORIA_CLINICA_EXTERNA.md`.
- Separación de protocolos neuromusculares, vasculares, obstétricos, pediátricos, cardíacos, pélvicos, angiográficos, venográficos, intervencionistas y contrastados.
- Tanda 74: retirada de tres plantillas paraguas de intervencionismo; corrección de contaminación de placeholders de TIPS y vertebro/cifoplastia; retirada de duplicados contaminados de biopsia y drenaje; separación CPRE/PTC/colangiografía intraoperatoria y HSG/SIS/HyCoSy.

## Pendientes por UUID

La lista se calcula comparando los ocho JSON con los UUID documentados en la auditoría. No se infiere revisión por nombre, modalidad o similitud.

### CR — 96 pendientes
- `90d1d854-3649-46aa-93bd-65c92dadcb9e` — Radiografía Simple Abdomen (Erecto / Decúbito / Serie) (inactiva/histórica)
- `a4f2514d-2c9f-4b4c-acb7-c61dd72cb897` — Radiografía Simple de Abdomen (Erecto y Decúbito)
- `f8887bce-2bc5-4740-8de2-f27a5fe3f3c1` — Radiografía Simple de Abdomen Decúbito Supino
- `c53f9af5-ed3c-4626-905c-3b9ac578335a` — Radiografía Simple de Abdomen Erecto
- `c6c08c83-2228-43af-b54c-0cad7e610c35` — Radiografía Simple de Abdomen Serie (Erecto + Decúbito)
- `c2d30e06-9b96-4c7c-acd8-a713a63277b1` — Radiografía de Abdomen en Pediatría (Serie Obstructiva)
- `390db0cd-8f88-47ee-964b-d3bc664e7da0` — Radiografía de Abdomen para Cálculos (KUB)
- `97e3ed5a-9211-4376-939c-a148512de33c` — Radiografía de Antebrazo (AP y Lateral)
- `0b55450b-3262-47a9-844c-d45df8ac7a1c` — Artrografía multirregional (retirada del selector; sustituida por protocolos articulares individuales) (inactiva/histórica)
- `3204ff79-b1ad-4380-b62b-40bf9e1ecfc2` — Radiografía de Articulación Temporomandibular (Boca Abierta/Cerrada)
- `59e12175-5ab3-4fcb-8150-d43a88c47eba` — Esplenoportografía (± Prueba Hemodinámica)
- `6d0e31f3-fb2c-4efe-ae68-12391af43b8b` — Radiografía de Cadera (AP y Rana/Lauenstein)
- `4f2be252-9874-4db8-b383-bd3453e5ee6e` — Radiografía de Calcáneo (Axilar)
- `ca505a56-2d59-4ce7-94b2-029638d9df97` — Cistografía Miccional / Retrógrada
- `a83bd84f-ce0e-46e1-86c9-54a17ddbc38c` — Radiografía de Clavícula
- `deee4639-7a1f-49cc-97fe-f8cf9e3ca139` — Radiografía de Codo (AP, Lateral, Oblicuas)
- `711aec2d-7c10-4b78-a186-736f61161039` — Enema Opaco (Colon por Enema)
- `e9a123ef-5120-406b-bb9b-d587d5fb6481` — Enema Opaco / Colon por Enema (Simple / Doble Contraste / Transoperatorio)
- `35b42790-627d-4296-adfb-b51c72a3d891` — Enema Opaco / Colon por Enema (Simple/Doble Contraste)
- `64c5bc31-85bf-4613-92dd-098635f67fda` — Radiografía Simple Columna (Cervical, Dorsal, Lumbar, Dorsolumbar, Lumbosacra, Total, Odontoides) (inactiva/histórica)
- `50db81bc-5a0b-4bc2-ad0d-0d93ad4cd9f1` — Radiografía de Columna Total (Escaneograma)
- `de7e5593-4f8a-44be-bea3-e7235f9ff63d` — Radiografía de Columna Cervical Flexión-Extensión
- `9afcc4d7-bf5c-43de-8301-e0bf47b0444b` — Radiografía de Cráneo (AP y Lateral)
- `f7143b95-7388-40f5-a94a-cdedcff0f5ab` — Radiografía de Cráneo AP y Lateral (inactiva/histórica)
- `7ec24268-c987-4f7c-9c5c-a7b559950656` — Radiografía de Cráneo Carrasquilla (Base de Cráneo) (inactiva/histórica)
- `a8d26dd9-61cb-4d75-8252-dca508094df5` — Telerradiografía Cefalométrica (Ortodoncia / Cirugía Ortognática)
- `64e71b27-0f8a-4c4b-bf8b-396440500975` — Telerradiografía de Cráneo (Cefalometría)
- `c7bd9950-bda5-427f-ad91-cef39ef77c74` — Unión Cráneo-Encefálica por Proyección
- `a182cdbf-0fc0-41f1-a5d0-ccb0fdfbb4be` — Radiografía de Dedo(s) (AP, Lateral, Oblicua)
- `7477c241-938f-4ccc-a60b-dfbd0161036f` — Densitometría Ósea (DEXA - Columna / Cadera / Cuerpo Total)
- `be9bf3cb-d580-48d4-9ccf-c95410149bae` — Densitometría Ósea DEXA (Columna / Cadera / Cuello Femoral / Antebrazo / Femur / Vertebral / Cuerpo Total / Ultrasónica)
- `52590944-9bc6-40a6-b499-b77085428f12` — Densitometría Ósea DEXA (Columna Lumbar / Cadera / Cuello Femoral / Antebrazo / Cuerpo Total / VFA / TBS)
- `f5833a4e-0039-466f-b9e6-8ca63e95fd91` — Densitometría Ósea Ultrasónica (Calcáneo / Tibia)
- `11296449-734d-4be5-b33a-fa5492fa8fba` — Discoografía / Discografía
- `51aab183-e30f-4e92-aedc-76bbac45ab32` — Radiografía de Escápula
- `fffd6534-e808-4224-97a6-2cbfa3e0bfc5` — Radiografía de Articulación Esternoclavicular
- `8072a324-1d28-4e55-a099-a5f87b2fbfaf` — Radiografía de Esternón (Lateral y Oblicua)
- `4f9eb2dc-1e8c-4943-8514-695f4b0f9e6a` — Radiografía de Esternón (Lateral y Oblicua)
- `abcf4316-0b8a-4ee9-a6aa-cd61799a7bd0` — Gastroduodenal (Simple / Doble Contraste / Hipotónica / Bajo Pantalla TV)
- `e4744e28-be82-4529-947f-282f86d3a950` — Gastroduodenal (Tránsito Estómago y Duodeno)
- `d24cb619-87f6-4480-993a-ef5ad16509f8` — Gastroduodenal (Tránsito Estómago/Duodeno Simple/Doble Contraste)
- `3948e695-fc22-4144-966f-b59887220691` — Esofagograma (Simple / Doble Contraste / Bajo Pantalla TV)
- `b9f6ef2a-6e3c-4f4f-b04c-d3442b0e59d8` — Esofagograma (Tránsito Esofágico Simple/Doble Contraste)
- `c7f022ec-27e1-45aa-800f-2923e2d57c41` — Esofagograma (Tránsito Esofágico)
- `b11defb6-6efd-45dc-94b6-7865633c79b3` — Radiografía Simple Extremidad (Hombro, Codo, Muñeca, Mano, Rodilla, Tobillo, Pie, Dedo, Clavícula, Escápula, Mortise, Túnel) (inactiva/histórica)
- `c26861eb-d456-4af9-bef0-05107c8939cd` — Radiografía de Extremidad (AP y Lateral) - Genérica
- `a201d5f4-bf87-4ab1-ad4e-a75e99519675` — Radiografía de Extremidad para Longitud (Escaneograma)
- `bfc2a448-d60b-466f-b526-6bc94946f525` — Radiografía de Fémur (AP y Lateral)
- `06c3d27d-87a5-45ad-a4e9-ac47e37c0f70` — Fistulografía / Senografía
- `27ad66c1-05cb-4697-98a7-6f28286da1ce` — Sialografía (Glándulas Salivales)
- `b02eeb2d-7d3f-4b7c-ad83-6aaf43389064` — Radiografía de Articulación Acromioclavicular (Zanca / Serendipidad)
- `cce02fb9-1044-40f5-97e3-52ecfeb0aa98` — Radiografía de Brazo / Húmero (AP y Lateral)
- `3df016d0-2f95-467b-96e7-73f30cf54f79` — Biopsia Percutánea (TAC / US / RMN guiada) - Órgano / Lesión
- `a8c9523a-1dc2-46f5-8786-a520052a4c25` — Drenaje Percutáneo (Absceso / Colección / Biliar / Nefrostomía / Toracostomía / Biliar Interno/Externo)
- `6c457c6c-d2ec-44d6-9cbf-a6224573e839` — Tránsito Intestinal / Enteroclisis / Enterograma (Simple / Doble Contraste 6h / Hidrosoluble)
- `7f6fefef-9425-41ff-990b-8fa6985f8c44` — Tránsito Intestinal (Enteroclisis/Enterograma)
- `330cf28c-0590-48de-b3ab-47e34c3705a9` — Tránsito Intestinal / Enteroclisis / Enterograma
- `45345550-177d-42a5-b132-5cda1601f625` — Mamografía Bilateral (CC y MLO) / Unilateral / Estereotáctica con BAAF (inactiva/histórica)
- `fdb6d6da-f951-4a1c-a931-9ffb0de3de5a` — Radiografía de Mandíbula (AP, Lateral, Towne)
- `42744721-14fd-4c0b-bb54-d1f8246eaa91` — Radiografía de Mano (AP, Oblicua)
- `ebc8d17c-04a9-430c-ae41-4d97805a32ae` — Radiografía de Mano y Muñeca (AP, Lateral y Oblicua)
- `3f3c1ff2-3ae4-4825-99ff-831c71d2ea94` — Radiografía de Muñeca (AP, Lateral, Oblicua)
- `8f2c1810-1204-47c2-a6c6-44ee74b31515` — Radiografía de Rodilla (AP, Lateral, Axilar y Túnel)
- `333a79de-cb75-4aaa-befe-5508b1fe8ec9` — Radiografía de Rodilla (AP, Lateral, Axilar/Skyline, Túnel)
- `be64a7d7-ffb2-4f56-96e3-657be8d880e1` — Radiografía de Sacro y Cóccix
- `bc0f2589-7fad-4ec5-8204-1874a11cdca1` — Radiografía de Senos Paranasales (Waters y Lateral)
- `05ba1048-5658-45e2-8b16-df131477edbd` — Radiografía de Senos Paranasales (Waters, Caldwell, Lateral)
- `4bfd7516-2234-44c0-b59b-5cf63b2eb780` — Radiografía de Pierna / Tibia-Peroné (AP y Lateral)
- `ae073379-7025-4faa-8b12-c95ff93033bc` — Tractus Urinario Simple (Con/Sin Preparación) / Riñón-Uréter-Vejiga (KUB)
- `121ead60-a48e-4f54-9091-93534805ebbb` — Urografía Excretora (IVU) / Tractus Urinario Simple
- `cf005ab6-cca7-4b2b-93b3-8f8c61a69c90` — Radiografía Simple Tórax (PA/Lateral / AP Portátil / Lordótica / Telecardiograma Simple/Completo/Perfilograma / Distancia) (inactiva/histórica)
- `9e0714ba-02d0-41e6-a860-31f881e089d9` — Radiografía de Tórax (AP Portátil)
- `3dd1a38a-695e-44f4-9411-3378242be041` — Radiografía de Tórax (Lordótica) (inactiva/histórica)
- `2b560cb1-85b7-4580-b894-191384164a6b` — Radiografía de Tórax (PA y Lateral)
- `f0bd089b-1b23-4e09-a660-393b309a24ad` — Radiografía de Tórax AP Portátil (inactiva/histórica)
- `ea6ea632-1406-486a-ae9d-b292b58cc07c` — Radiografía de Tórax Apical (Lordótica)
- `ec099914-9c89-447a-bb51-4f499929b29c` — Radiografía de Tórax Decúbito Lateral
- `413059e6-64fc-474e-948a-6051043aa99b` — Radiografía de Tórax Lordótica (inactiva/histórica)
- `464b646c-3c78-4e6e-b326-7776dce38839` — Radiografía de Tórax PA y Lateral (inactiva/histórica)
- `bb1b5ed7-d103-4ee8-a995-f0cf0e1c4710` — Radiografía de Tórax en Inspiración/Expiración Forzada
- `df77c044-5298-45ed-9732-81caec94c448` — Telecardiograma / Perfilograma Torácico
- `0bb8b701-3cc2-430c-adc8-7a610597c40c` — Uretrografía Retrógrada / Antegradada
- `44a5107c-974f-4abb-8f2e-9c8a3e0ef6c7` — Urografía Excretora (IVU)
- `6b845034-8813-4b43-b643-3e645f3c242a` — Estudios Urológicos Contrastados (IVU, Pielografía Retrógrada/Percutánea, Ureteropielografía, Cistografía, Uretrografía) (inactiva/histórica)
- `613c9789-d86f-4089-98b4-c171d9e1ad69` — Angiografía de Carótida
- `c6b003ea-74b6-478a-8719-cdb4214c5123` — Arteriografía de Miembro (Superior/Inferior)
- `f70fa995-add2-4d54-8c63-4cf922f0f7b4` — Cavografía (Superior / Inferior)
- `028937ff-6ec8-464c-b18f-309450c1673b` — Angiografía Pulmonar
- `5d94cb56-2447-4798-8758-c2fe7981131b` — Angiografía Visceral / Renal / Mesentérica / Celíaca
- `7224365e-4d7c-40f9-b883-f8b2825d9fa2` — Cavografía (Vena Cava Superior / Inferior)
- `35c73634-6bdb-4203-b87f-a0635e08601b` — Dacriocistografía
- `5482689e-ebdf-441b-8e88-ebffda950b3e` — Colangiografía (Endoscópica CPRE / Percutánea / Transoperatoria) (inactiva/histórica)
- `53dd4f68-a4ed-4098-b66c-a8fe6a86ca66` — Colangiografía (Endoscópica/PerCutánea/Transoperatoria) (inactiva/histórica)
- `99ca97e4-acaa-4d94-aa58-92d40e6e2c0c` — Colangiografía (Percutánea / Catéter-T / Transoperatoria / Endoscópica-CPRE) (inactiva/histórica)
- `cbc20bbc-6ee3-4204-a339-b38f649a5e4b` — Broncografía
- `3afb4410-b56b-46f2-be18-1ef847c58486` — Radiografía de Órbitas

### CT — 4 pendientes
- `2e1bdbd9-3c54-4d71-8d29-cee00f61493d` — TAC Abdomen (Simple, Trifásico, Enterotac, Urotac, Angio Visceral, Renal-Suprarrenal, PET-CT) (inactiva/histórica)
- `8e259d95-0f29-4d07-a41e-77f1af325006` — Angio-TAC Cardio/Aórtico (Coronario: Score Calcio/FEVI/Anomalías, Aorta Torácica/Abdominal, Pulmonar/TEP) (inactiva/histórica)
- `6c5dea9a-603c-4269-b3f0-18756a58724c` — TAC Craneofacial (Cráneo Simple/Contraste, Facial, Órbitas, Silla Turca, Mastoides, Senos, Base Cráneo, Carotídeos) (inactiva/histórica)
- `ac1b1dc1-e87e-4ee3-9285-3567ce85e355` — TAC Tórax (Simple / Alta Resolución / Contraste / Angio-TAC / Low Dose Nódulo / Pesquisa / Enterotac Torácica) (inactiva/histórica)

### DX — 0 pendientes
- Ninguna

### MG — 0 pendientes
- Ninguna

### MR — 5 pendientes
- `dd86589d-41c8-456d-a7e1-405b201c1d76` — RMN Abdominal (Hepática LI-RADS, Pancreática MRCP/IPMN, Renal, Suprarrenal, Vascular Porta/Hepática/Renales) (inactiva/histórica)
- `31416d8f-7426-414d-964d-21a809bdc650` — RMN Articular (Hombro / Codo / Muñeca / Cadera / Rodilla / Tobillo / Pie / Mandíbula-ATM) (inactiva/histórica)
- `2c061615-4618-49de-82c2-a0aed294b6cf` — RMN Cerebral (Simple/Contraste, DWI/PWI, Espectroscopía, Angio-RM/Venografía, CSF-Flow, Neurografía, Protocolos Epilepsia/EM) (inactiva/histórica)
- `687d9aac-06be-4def-a60a-94651f3d45ba` — RMN Columna (Cervical / Dorsal / Lumbar / Lumbosacra / Total / Segmentaria / Craneocervical) (inactiva/histórica)
- `383bc749-ab02-415c-b595-e480ba5a1da3` — RMN Pélvica (Ginecológica / Rectal / Urológica) (inactiva/histórica)

### NM — 7 pendientes
- `a12ffdc1-a2a5-465f-b488-49569ce0474a` — Gammagrafía Perfusión Miocárdica (SPECT/CT) / Ventriculografía Nuclear (inactiva/histórica)
- `b16f5268-a194-4e4f-a602-acb795c78bbd` — Estudios gastrointestinales combinados (retirado del selector) (inactiva/histórica)
- `b5de0579-d2f3-4194-a538-f8b6e6628a81` — Gammagrafía GI combinada (retirada del selector) (inactiva/histórica)
- `3c600ce3-e157-43ed-889e-254aaebdeb51` — Estudio renal dinámico y cortical combinado (retirado del selector) (inactiva/histórica)
- `f787d7b5-7b2d-4ed5-919f-bf1ae76b3193` — Renograma dinámico y DMSA combinados (retirado del selector) (inactiva/histórica)
- `f1a0c007-0001-4000-8000-000000000001` — PET/TC de Receptores de Somatostatina (68Ga / 64Cu-DOTATATE)
- `f1a0c007-0001-4000-8000-000000000002` — Gammagrafía con 123I-MIBG (Feocromocitoma / Paraganglioma / Neuroblastoma)

### PT — 2 pendientes
- `90f4cf82-3752-46de-a836-f384efc72c4f` — PET/CT con múltiples radiofármacos (plantilla paraguas retirada) (inactiva/histórica)
- `57fd8eb9-857d-4840-87c2-b411663dd6b9` — PET/CT con radiofármacos específicos múltiples (plantilla paraguas retirada) (inactiva/histórica)

### US — 46 pendientes
- `ac761238-6a22-4943-9069-2ec61bcf9110` — Ecografía Abdominal (Completa, Superior, Inferior, Próstata, VB, Hígado-Páncreas-Bazo, Renal, Vejiga, Aorta) (inactiva/histórica)
- `79fe2c44-0d74-4436-ada6-882a2c77bd3a` — Ecografía Abdominal Completa
- `b4707649-dbb5-4bfe-867c-23ec649e0f6b` — Ecografía Abdominal Superior (Hígado, VB, Páncreas, Bazo)
- `11406064-1241-44c1-b396-03e9f7b0f82e` — Ecografía de Bazo (Tamaño, Parénquima, Lesiones)
- `8bca37ec-18d5-4d9c-bbb4-0a02240886d3` — Ecocardiograma (Bidimensional, Doppler, Color) ± Impresión Color/CD (inactiva/histórica)
- `84095270-71de-4483-82dc-c165e1c63f9c` — Ecografía Glándulas Salivales (Parótida, Submandibular, Sublingual ± Sialografía US)
- `4f65a005-efd0-4006-bdd2-7600ce6f91cd` — Ecografía MSK Hombro (Manguito Rotador, Bíceps, Articulación Acromioclavicular, Bursa, Dinámica)
- `fa739df3-0f4d-438f-b209-38f1fb0288d3` — Ecografía Hepática (Parénquima, VB, Vías Biliares, Vascular Hepática ± Elastografía)
- `5f8fd408-2cda-44d2-a4dd-80222dd39c5f` — Ecografía Mamaria (Bilateral/Unilateral) (inactiva/histórica)
- `01c43271-0f58-49cd-bf9e-c5cc17600e79` — Ecografía Mamaria - BAAF / BAGB Guiada (Biopsia / Marcaje)
- `69cf8295-d09a-4cfd-9ddc-672197ab93c9` — Ecografía Mamaria - Post-Quirúrgica / Post-Radioterapia / Prótesis
- `5d7ac432-ba7f-43fa-95c7-10f03d0237d7` — Ecografía Mamaria Unilateral (Problema Focal, Seguimiento)
- `5a73e602-5130-496b-957f-ea1d3e7a1b90` — Ecografía Obstétrica (1er/2do/3er Trimestre) (inactiva/histórica)
- `32b6981f-0c3e-44e7-8c9a-968dee3e99cf` — Ecografía Obstétrica (1er/2do/3er Trimestre) / Perfil Biofísico / 3D-4D / Marcadores Genéticos / Cervicometría / Piloteo (inactiva/histórica)
- `2900f70a-489d-42ee-b933-aa7fa0b2f45c` — Ecografía Pancreática (Cabeza, Cuerpo, Cola, Conducto de Wirsung)
- `16f968de-bd6c-406f-bbdf-763b91136571` — Ecografía Paratiroides (Adenoma / Hiperplasia)
- `1689107a-26fd-4b6d-abc1-a6831392527a` — Ecografía Partes Blandas Genérica (Masa, Absceso, Hematoma, Cuerpo Extraño, Lipoma, Hernia, Ganglión)
- `27450fa5-f446-486f-bda2-d98c8141d96b` — Ecografía de Partes Blandas (Región [Especificar])
- `d73d55b1-bad1-4723-8999-5876b372e71f` — Ecografía Partes Blandas Cuello (Ganglios, Quistes, Masas, Vascular Cervical)
- `00b5c1aa-480a-4c1e-96df-ea4e676014d8` — Ecografía MSK/Pediátrica (Hombro, Codo, Muñeca, Cadera, Rodilla, Tobillo, Pie, Cuello, Cadera Graf, Fontanela, Prenatal) (inactiva/histórica)
- `4dca4de3-5dad-43d6-b06a-2a6358ee117c` — Ecografía Pélvica (Vía Abdominal y/o Transvaginal) (inactiva/histórica)
- `e723ff39-e244-4b19-923b-99636dc22ed3` — Ecografía Pélvica Vía Abdominal (Útero, Ovario, Vejiga, Douglas)
- `be92e619-ea8d-4157-bcc0-b6b4afa6f1a0` — Ecografía Pélvica/Obstétrica (Abdominal, Transvaginal, Transrectal, Cervicometría, 3D-4D, Perfil Biofísico, Marcadores, Piloteo) (inactiva/histórica)
- `e2d330c4-2919-43f0-a576-03de3da4e291` — Ecografía Pene (Doppler Cavernoso, Prostaglandina, Índice Rigidez, Fotopletismografía)
- `195d715b-1c96-4b6c-b00a-c877dd8ee2eb` — Ecografía Renal y Vejiga
- `c5f35fbc-1ee4-46df-993e-e437a8662b21` — Ecografía Renal y Vejiga (Riñones, Vejiga, Próstata en varón)
- `e65e1b44-24c0-45ef-934e-206277ccb083` — Ecografía Urológica/Vascular (Renal, Vejiga, Próstata, Transrectal, Testicular, Pene Doppler, Vascular Miembros/Abdominal) (inactiva/histórica)
- `00793d08-412b-4528-be20-1e672a85e2b8` — Ecografía MSK Rodilla (Cuádriceps, Rotuliano, Colaterales, Cruzados, Meniscos, Quiste Baker, Bursas)
- `353d9b48-7efc-4ec7-adcc-8b256e2e11c3` — Ecografía de Glándulas Suprarrenales
- `8dc117a3-b85d-4b8e-b666-177ae7d4d125` — Ecografía Escrotal / Testicular (Tumor, Varicocele, Hidrocele, Epididimitis, Doppler Testicular)
- `df8d2b94-3b87-49b6-909a-f223b26e5ae8` — Ecografía Escrotal/Testicular
- `5f0ff94a-dd84-45f9-b714-7ddd6343d569` — Ecografía Tiroides y Cuello
- `7c74dd64-cda8-4f3c-aac6-14fe6fc5f3ee` — Ecografía Tiroides y Cuello (Ganglios Cervicales Niveles II-VI)
- `9b54072b-0c93-41be-8a81-d78efa33a3b2` — Ecografía Tiroides y Cuello (Lóbulos, Istmo, Ganglios Cervicales Niveles II-VI ± Elastografía)
- `91d23331-5076-4b8a-b273-6ae745dcf265` — Ecografía Transrectal Próstata (Volumen, Zonas, Lesiones, Biopsia Guiada)
- `2dc050af-b66f-48b8-a3c8-75ffc51b4aad` — Ecografía Transrectal de Próstata (+/- Biopsia)
- `c3348bc9-73ad-4552-a65f-29f01da3e03d` — Eco-Doppler Urológico (Pene: Prostaglandina/Cavernosos/Índice, Fotopletismografía, Testicular Espermático)
- `c829b4d0-fc8f-4fbe-9760-0c1379baef6f` — Eco-Doppler Arterial Miembros (Inferiores/Superiores) (inactiva/histórica)
- `1d2290a5-f179-4ecc-87fa-348de5e35497` — Eco-Doppler Vascular (Carótidas / Miembros / Abdominal) (inactiva/histórica)
- `d890fa99-e3ab-431c-ae38-e4cd8566b349` — Doppler Transcraneal Espectral (hasta 3 territorios / adicionales)
- `9d0ac14e-7ceb-450c-8d09-120976e097f0` — Eco-Doppler Carotídeo / Vertebral (Intima-Media, Placas, Estenosis, Flujo)
- `b7feaa49-9be1-4c14-b635-90ebec3f25bd` — Eco-Doppler Transcraneal (Arterias Cerebrales, Vasoespasmo, Microburbujas, PFO)
- `9da8c6d1-d64d-4b83-bd20-229d96b1ce4d` — Eco-Doppler Pene (Prostaglandina, Cavernoso, Índice Rigidez, Fotopletismografía, Enfermedad Peyronie)
- `8f6409d9-4998-4ffc-b395-36458bb727af` — Ecografía de Vías Biliares / Vesícula Biliar (Ayuno)
- `f1a0c001-0001-4000-8000-000000000002` — Ecografía Transvaginal de Embarazo Temprano
- `f1a0c001-0001-4000-8000-000000000003` — Eco-Doppler de Arterias Renales

## Pendientes de validación técnica

- Ejecutar pruebas automatizadas en un entorno con dependencias configuradas.
- Ejecutar build del backend/frontend.
- Verificar carga real del catálogo y comportamiento del selector.
- Verificar migración en entorno de prueba.
- No se ha ejecutado merge ni despliegue.
