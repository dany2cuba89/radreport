#!/usr/bin/env python3
"""
Añade templates granulares faltantes a la BD de RadReport.
Cada template = estudio específico (modalidad + parte corporal + técnica).
Basado en: estándares ACR/RSNA, protocolos hospitalarios, plantillas PCs copiadas.
"""

import asyncio
import uuid
from datetime import datetime
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy import select
from app.models import Template, Modality

# Secciones estándar por modalidad (basado en ACR Practice Parameters)
SECCIONES_BASE = {
    "CR": [
        {"id": "tecnica", "label": "Técnica", "required": True, "default_text": "", "placeholder": "Proyecciones, kVp, mAs, distancia foco-piel, uso de cuadrícula..."},
        {"id": "hallazgos", "label": "Hallazgos", "required": True, "default_text": "", "placeholder": "Descripción sistemática por regiones/anatomía..."},
        {"id": "impresion", "label": "Impresión Diagnóstica", "required": True, "default_text": "", "placeholder": "Diagnóstico principal, hallazgos secundarios, recomendaciones..."},
        {"id": "recomendaciones", "label": "Recomendaciones", "required": False, "default_text": "", "placeholder": "Estudios complementarios, seguimiento, derivación..."},
    ],
    "CT": [
        {"id": "tecnica", "label": "Técnica", "required": True, "default_text": "", "placeholder": "Equipo, cortes (mm), reconstrucciones, contraste (tipo/dosis/vía), fases..."},
        {"id": "hallazgos", "label": "Hallazgos", "required": True, "default_text": "", "placeholder": "Descripción sistemática por órganos/estructuras, densidades (HU), realce..."},
        {"id": "impresion", "label": "Impresión Diagnóstica", "required": True, "default_text": "", "placeholder": "Diagnóstico principal (BI-RADS/LI-RADS/PI-RADS si aplica), hallazgos secundarios..."},
        {"id": "recomendaciones", "label": "Recomendaciones", "required": False, "default_text": "", "placeholder": "Seguimiento, estudios complementarios, derivación a especialista..."},
    ],
    "MR": [
        {"id": "tecnica", "label": "Técnica", "required": True, "default_text": "", "placeholder": "Campo (1.5T/3T), bobina, secuencias (T1, T2, FLAIR, DWI, GRE, post-contraste), planos..."},
        {"id": "hallazgos", "label": "Hallazgos", "required": True, "default_text": "", "placeholder": "Intensidad de señal por secuencia, localización, morfología, realce..."},
        {"id": "impresion", "label": "Impresión Diagnóstica", "required": True, "default_text": "", "placeholder": "Diagnóstico principal (PI-RADS/BI-RADS si aplica), diagnósticos diferenciales..."},
        {"id": "recomendaciones", "label": "Recomendaciones", "required": False, "default_text": "", "placeholder": "Seguimiento, biopsia, estudios complementarios, derivación..."},
    ],
    "US": [
        {"id": "tecnica", "label": "Técnica", "required": True, "default_text": "", "placeholder": "Equipo, transductor (frecuencia), vías de abordaje, preparación paciente..."},
        {"id": "hallazgos", "label": "Hallazgos", "required": True, "default_text": "", "placeholder": "Ecotextura, ecogenicidad, vascularización (Doppler), medidas, límites..."},
        {"id": "impresion", "label": "Impresión Diagnóstica", "required": True, "default_text": "", "placeholder": "Diagnóstico (BI-RADS/TIRADS si aplica), hallazgos secundarios..."},
        {"id": "recomendaciones", "label": "Recomendaciones", "required": False, "default_text": "", "placeholder": "Seguimiento ecográfico, biopsia guiada, derivación..."},
    ],
    "MG": [
        {"id": "tecnica", "label": "Técnica", "required": True, "default_text": "", "placeholder": "Proyecciones (CC, MLO, adicionales), compresión, equipo, dosis media glandular..."},
        {"id": "hallazgos", "label": "Hallazgos", "required": True, "default_text": "", "placeholder": "Composición mamaria (ACR a-d), masas, calcificaciones, asimetrías, distorsión arquitectural..."},
        {"id": "impresion", "label": "Impresión Diagnóstica (BI-RADS)", "required": True, "default_text": "Categoría BI-RADS: ", "placeholder": "0: Incompleto | 1: Negativo | 2: Benigno | 3: Probablemente benigno | 4: Sospechoso | 5: Altamente sugestivo | 6: Biopsia probada..."},
        {"id": "recomendaciones", "label": "Recomendaciones", "required": False, "default_text": "", "placeholder": "Según BI-RADS: US complementaria, biopsia, seguimiento 6m, mamografía bilateral..."},
    ],
    "NM": [
        {"id": "tecnica", "label": "Técnica", "required": True, "default_text": "", "placeholder": "Radiofármaco, actividad administrada, vía, tiempo post-inyección, cámara, colimador, adquisición..."},
        {"id": "hallazgos", "label": "Hallazgos", "required": True, "default_text": "", "placeholder": "Distribución del trazador, captación (normal/aumentada/disminuida/ausente), patrón, cuantificación si aplica..."},
        {"id": "impresion", "label": "Impresión Diagnóstica", "required": True, "default_text": "", "placeholder": "Diagnóstico, hallazgos secundarios, correlación clínica..."},
        {"id": "recomendaciones", "label": "Recomendaciones", "required": False, "default_text": "", "placeholder": "Estudios complementarios, seguimiento, tratamiento..."},
    ],
    "DX": [
        {"id": "tecnica", "label": "Técnica", "required": True, "default_text": "", "placeholder": "Proyecciones, kVp, mAs, detector digital, cuadrícula..."},
        {"id": "hallazgos", "label": "Hallazgos", "required": True, "default_text": "", "placeholder": "Descripción sistemática..."},
        {"id": "impresion", "label": "Impresión Diagnóstica", "required": True, "default_text": "", "placeholder": "Diagnóstico principal..."},
        {"id": "recomendaciones", "label": "Recomendaciones", "required": False, "default_text": "", "placeholder": "..."},
    ],
    "XA": [
        {"id": "tecnica", "label": "Técnica", "required": True, "default_text": "", "placeholder": "Acceso vascular, catéteres, contraste, fluoroscopia, adquisición DSA..."},
        {"id": "hallazgos", "label": "Hallazgos", "required": True, "default_text": "", "placeholder": "Anatomía vascular, permeabilidad, estenosis, aneurismas, colaterales, hallazgos del procedimiento..."},
        {"id": "impresion", "label": "Impresión Diagnóstica", "required": True, "default_text": "", "placeholder": "Diagnóstico, éxito técnico del procedimiento, complicaciones..."},
        {"id": "recomendaciones", "label": "Recomendaciones", "required": False, "default_text": "", "placeholder": "Seguimiento clínico/imagenológico, medicación, reintervención..."},
    ],
    "RF": [
        {"id": "tecnica", "label": "Técnica", "required": True, "default_text": "", "placeholder": "Contraste, vía, fluoroscopia, proyecciones, serie temporal..."},
        {"id": "hallazgos", "label": "Hallazgos", "required": True, "default_text": "", "placeholder": "Dinámica del contraste, morfología, motilidad, reflujo, aspiración..."},
        {"id": "impresion", "label": "Impresión Diagnóstica", "required": True, "default_text": "", "placeholder": "Diagnóstico funcional y morfológico..."},
        {"id": "recomendaciones", "label": "Recomendaciones", "required": False, "default_text": "", "placeholder": "..."},
    ],
    "OT": [
        {"id": "tecnica", "label": "Técnica", "required": True, "default_text": "", "placeholder": "..."},
        {"id": "hallazgos", "label": "Hallazgos", "required": True, "default_text": "", "placeholder": "..."},
        {"id": "impresion", "label": "Impresión Diagnóstica", "required": True, "default_text": "", "placeholder": "..."},
        {"id": "recomendaciones", "label": "Recomendaciones", "required": False, "default_text": "", "placeholder": "..."},
    ],
}

# Templates granulares a crear: (nombre, modalidad, parte_corporal, secciones_extra)
TEMPLATES_GRANULARES = [
    # ===== RADIOGRAFÍA (CR/DX) - TÓRAX =====
    ("Radiografía de Tórax PA y Lateral", Modality.CR, "TÓRAX"),
    ("Radiografía de Tórax AP Portátil", Modality.CR, "TÓRAX"),
    ("Radiografía de Tórax Lordótica", Modality.CR, "TÓRAX"),
    ("Radiografía de Tórax Decúbito Lateral", Modality.CR, "TÓRAX"),
    ("Radiografía de Tórax Apical (Lordótica)", Modality.CR, "TÓRAX"),
    ("Radiografía de Tórax en Inspiración/Expiración Forzada", Modality.CR, "TÓRAX"),
    ("Telecardiograma / Perfilograma Torácico", Modality.CR, "TÓRAX"),
    
    # ===== RADIOGRAFÍA - ABDOMEN =====
    ("Radiografía Simple de Abdomen Erecto", Modality.CR, "ABDOMEN"),
    ("Radiografía Simple de Abdomen Decúbito Supino", Modality.CR, "ABDOMEN"),
    ("Radiografía Simple de Abdomen Serie (Erecto + Decúbito)", Modality.CR, "ABDOMEN"),
    ("Radiografía de Abdomen para Cálculos (KUB)", Modality.CR, "ABDOMEN"),
    ("Radiografía de Abdomen en Pediatría (Serie Obstructiva)", Modality.CR, "ABDOMEN"),
    
    # ===== RADIOGRAFÍA - COLUMNA =====
    ("Radiografía de Columna Cervical AP, Lateral y Odontoides", Modality.CR, "COLUMNA CERVICAL"),
    ("Radiografía de Columna Cervical Flexión-Extensión", Modality.CR, "COLUMNA CERVICAL"),
    ("Radiografía de Columna Dorsal AP y Lateral", Modality.CR, "COLUMNA DORSAL"),
    ("Radiografía de Columna Lumbar AP, Lateral y Oblicuas", Modality.CR, "COLUMNA LUMBAR"),
    ("Radiografía de Columna Lumbosacra AP y Lateral", Modality.CR, "COLUMNA LUMBOSACRA"),
    ("Radiografía de Columna Total (Escaneograma)", Modality.CR, "COLUMNA"),
    ("Radiografía de Sacro y Cóccix", Modality.CR, "SACRO/CÓCCIX"),
    
    # ===== RADIOGRAFÍA - CRÁNEO/FACIAL =====
    ("Radiografía de Cráneo AP y Lateral", Modality.CR, "CRÁNEO"),
    ("Radiografía de Cráneo Carrasquilla (Base de Cráneo)", Modality.CR, "CRÁNEO"),
    ("Radiografía de Senos Paranasales (Waters, Caldwell, Lateral)", Modality.CR, "SENOS PARANASALES"),
    ("Radiografía de Órbitas", Modality.CR, "ÓRBITAS"),
    ("Radiografía de Mastoides (Ley y Schuller)", Modality.CR, "MASTOIDES"),
    ("Radiografía de Mandíbula (AP, Lateral, Towne)", Modality.CR, "MANDÍBULA"),
    ("Radiografía de Articulación Temporomandibular (Boca Abierta/Cerrada)", Modality.CR, "ATM"),
    ("Radiografía de Dientes / Periapical / Interproximal", Modality.DX, "DENTAL"),
    ("Ortopantomografía (Panorámica)", Modality.DX, "DENTAL"),
    ("Telerradiografía de Cráneo (Cefalometría)", Modality.CR, "CRÁNEO"),
    
    # ===== RADIOGRAFÍA - EXTREMIDADES =====
    ("Radiografía de Hombro (AP, Escápula Y, Axilar)", Modality.CR, "HOMBRO"),
    ("Radiografía de Clavícula", Modality.CR, "CLAVÍCULA"),
    ("Radiografía de Escápula", Modality.CR, "ESCÁPULA"),
    ("Radiografía de Brazo / Húmero (AP y Lateral)", Modality.CR, "HÚMERO"),
    ("Radiografía de Codo (AP, Lateral, Oblicuas)", Modality.CR, "CODO"),
    ("Radiografía de Antebrazo (AP y Lateral)", Modality.CR, "ANTEBRAZO"),
    ("Radiografía de Muñeca (AP, Lateral, Oblicua)", Modality.CR, "MUÑECA"),
    ("Radiografía de Mano (AP, Oblicua)", Modality.CR, "MANO"),
    ("Radiografía de Dedo(s) (AP, Lateral, Oblicua)", Modality.CR, "DEDO"),
    ("Radiografía de Cadera (AP y Rana/Lauenstein)", Modality.CR, "CADERA"),
    ("Radiografía de Pelvis AP", Modality.CR, "PELVIS"),
    ("Radiografía de Fémur (AP y Lateral)", Modality.CR, "FÉMUR"),
    ("Radiografía de Rodilla (AP, Lateral, Axilar/Skyline, Túnel)", Modality.CR, "RODILLA"),
    ("Radiografía de Pierna / Tibia-Peroné (AP y Lateral)", Modality.CR, "TIBIA/PERONÉ"),
    ("Radiografía de Tobillo (AP, Lateral, Mortise)", Modality.CR, "TOBILLO"),
    ("Radiografía de Pie (AP, Lateral, Oblicua)", Modality.CR, "PIE"),
    ("Radiografía de Calcáneo (Axilar)", Modality.CR, "CALCÁNEO"),
    ("Radiografía de Extremidad para Longitud (Escaneograma)", Modality.CR, "EXTREMIDADES"),
    
    # ===== RADIOGRAFÍA - COSTILLAS / ESTERNÓN =====
    ("Radiografía de Costillas (Serie Completa Uni/Bilateral)", Modality.CR, "COSTILLAS"),
    ("Radiografía de Esternón (Lateral y Oblicua)", Modality.CR, "ESTERNÓN"),
    ("Radiografía de Articulación Esternoclavicular", Modality.CR, "ESTERNÓN"),
    ("Radiografía de Articulación Acromioclavicular (Zanca / Serendipidad)", Modality.CR, "HOMBRO"),
    
    # ===== RADIOGRAFÍA - CONTRASTADOS GI/GU =====
    ("Esofagograma (Tránsito Esofágico Simple/Doble Contraste)", Modality.CR, "ESÓFAGO"),
    ("Gastroduodenal (Tránsito Estómago/Duodeno Simple/Doble Contraste)", Modality.CR, "ESTÓMAGO/DUODENO"),
    ("Tránsito Intestinal / Enteroclisis / Enterograma", Modality.CR, "INTESTINO DELGADO"),
    ("Enema Opaco / Colon por Enema (Simple/Doble Contraste)", Modality.CR, "COLON"),
    ("Colangiografía (Endoscópica CPRE / Percutánea / Transoperatoria)", Modality.CR, "VÍAS BILIARES"),
    ("Urografía Excretora (IVU)", Modality.CR, "UROGRAMA"),
    ("Cistografía Miccional / Retrógrada", Modality.CR, "CISTOGRAFÍA"),
    ("Uretrografía Retrógrada / Antegradada", Modality.CR, "URETRA"),
    ("Histerosalpingografía", Modality.CR, "HISTEROSALPINGOGRAFÍA"),
    ("Sialografía (Glándulas Salivales)", Modality.CR, "GLÁNDULAS SALIVALES"),
    ("Dacriocistografía", Modality.CR, "VÍA LACRIMAL"),
    ("Fistulografía / Senografía", Modality.CR, "FÍSTULA"),
    ("Artrografía (Hombro / Cadera / Rodilla / Tobillo / Muñeca)", Modality.CR, "ARTICULACIONES"),
    ("Mielografía (Cervical / Dorsal / Lumbar)", Modality.CR, "MÉDULA ESPINAL"),
    ("Discoografía / Discografía", Modality.CR, "DISCO INTERVERTEBRAL"),
    ("Broncografía", Modality.CR, "ÁRBOL BRONQUIAL"),
    ("Linfangiografía", Modality.CR, "LINFÁTICOS"),
    
    # ===== RADIOGRAFÍA - VASCULAR / INTERVENCIONISMO =====
    ("Angiografía Cerebral (Carótidas / Vertebrales / Arco Aórtico)", Modality.CR, "VASCULAR CEREBRAL"),
    ("Angiografía de Carótida (Bilateral)", Modality.CR, "VASCULAR CEREBRAL"),
    ("Angiografía Aorta-Ilio-Femoro-Poplítea", Modality.CR, "VASCULAR PERIFÉRICA"),
    ("Angiografía de Miembro Superior / Inferior", Modality.CR, "VASCULAR PERIFÉRICA"),
    ("Angiografía Visceral / Renal / Mesentérica / Celíaca", Modality.CR, "VASCULAR VISCERAL"),
    ("Angiografía Pulmonar", Modality.CR, "VASCULAR PULMONAR"),
    ("Flebografía Miembro Inferior / Superior", Modality.CR, "VASCULAR VENOSA"),
    ("Cavernosografía / Cavernosometría", Modality.CR, "VASCULAR PENEANA"),
    ("Cavografía (Vena Cava Superior / Inferior)", Modality.CR, "VENA CAVA"),
    ("Faloarteriografía", Modality.CR, "VASCULAR PENEANA"),
    ("Arteriografía Espinal / Medular", Modality.CR, "VASCULAR MEDULAR"),
    ("Biopsia Percutánea (TAC/US/RMN guiada) - Órgano/Lesión", Modality.CR, "INTERVENCIONISMO"),
    ("Drenaje Percutáneo (Absceso/Colección/Biliar/Nefrostomía/Toracostomía)", Modality.CR, "INTERVENCIONISMO"),
    ("Procedimientos Vasculares (Angioplastia, Stent, Embolización, TACE, TARE, Ablación)", Modality.CR, "INTERVENCIONISMO"),
    ("Vertebroplastia / Cifoplastia", Modality.CR, "INTERVENCIONISMO"),
    ("TIPS (Shunt Portosistémico Transyugular)", Modality.CR, "INTERVENCIONISMO"),
    
    # ===== MAMOGRAFÍA (MG) =====
    ("Mamografía Bilateral (CC y MLO)", Modality.MG, "MAMA"),
    ("Mamografía Unilateral (CC y MLO)", Modality.MG, "MAMA"),
    ("Mamografía con Proyecciones Adicionales (Exagerada CC, Rollo, Tangencial)", Modality.MG, "MAMA"),
    ("Mamografía Estereotáctica con BAAF (Biopsia Asistida por Vacío)", Modality.MG, "MAMA"),
    ("Mamografía de Prótesis (Eklund / Desplazamiento)", Modality.MG, "MAMA"),
    ("Mamografía Post-Quirúrgica / Post-Radioterapia", Modality.MG, "MAMA"),
    ("Galactografía / Ductografía", Modality.MG, "MAMA"),
    ("Mamografía con Contraste (CEM)", Modality.MG, "MAMA"),
    ("Mamografía 3D / Tomosíntesis", Modality.MG, "MAMA"),
    
    # ===== TAC (CT) - CRÁNEO =====
    ("TAC de Cráneo Simple", Modality.CT, "CRÁNEO"),
    ("TAC de Cráneo con Contraste", Modality.CT, "CRÁNEO"),
    ("TAC de Cráneo Simple + Contraste (Completo)", Modality.CT, "CRÁNEO"),
    ("TAC de Macizo Facial / Órbitas (Simple / Contraste)", Modality.CT, "CRÁNEO/FACIAL"),
    ("TAC de Senos Paranasales (Simple / Contraste)", Modality.CT, "SENOS PARANASALES"),
    ("TAC de Base de Cráneo / Silla Turca (Simple / Contraste)", Modality.CT, "SELLA TÚRCICA"),
    ("TAC de Mastoides / Roca Petrousa (Alta Resolución)", Modality.CT, "MASTOIDES"),
    ("TAC de Cuello (Simple / Contraste)", Modality.CT, "CUELLO"),
    ("Angio-TAC Carotídeas / Vertebrales / Arco Aórtico", Modality.CT, "VASCULAR CEREBRAL"),
    ("Angio-TAC Cerebral (Círculo de Willis)", Modality.CT, "VASCULAR CEREBRAL"),
    ("TAC de Cráneo Perfusion (CTP) - Ictus", Modality.CT, "CRÁNEO"),
    ("TAC de Cráneo Espectral / Dual Energy", Modality.CT, "CRÁNEO"),
    
    # ===== TAC - TÓRAX =====
    ("TAC de Tórax Simple (Alta Resolución / Estándar)", Modality.CT, "TÓRAX"),
    ("TAC de Tórax con Contraste (Angio-TAC / Estudio Oncológico)", Modality.CT, "TÓRAX"),
    ("TAC de Tórax Simple + Contraste (Completo)", Modality.CT, "TÓRAX"),
    ("TAC de Tórax - Pesquisa Nódulo Pulmonar (Low Dose)", Modality.CT, "TÓRAX"),
    ("TAC de Tórax - Seguimiento Nódulo (Fleischner)", Modality.CT, "TÓRAX"),
    ("Angio-TAC Pulmonar (TEP / Embolia)", Modality.CT, "VASCULAR PULMONAR"),
    ("TAC de Tórax - Ingreso Urgencias (Trauma / Neumotórax)", Modality.CT, "TÓRAX"),
    ("TAC de Pared Torácica / Malla / Quirúrgico", Modality.CT, "TÓRAX"),
    ("TAC de Mediastino (Simple / Contraste)", Modality.CT, "MEDIASTINO"),
    ("TAC Cardíaco / Angio-TAC Coronario (Score Calcio / Función / Anomalías)", Modality.CT, "CARDIO"),
    ("TAC de Aorta Torácica (Disección / Aneurisma / Trauma)", Modality.CT, "VASCULAR AÓRTICA"),
    
    # ===== TAC - ABDOMEN / PELVIS =====
    ("TAC de Abdomen Simple", Modality.CT, "ABDOMEN"),
    ("TAC de Abdomen con Contraste (Portovenoso / Trifásico Hepático)", Modality.CT, "ABDOMEN"),
    ("TAC de Abdomen Simple + Contraste (Completo)", Modality.CT, "ABDOMEN"),
    ("TAC de Abdomen Trifásico (Hepático / Pancreático / Nefrónico)", Modality.CT, "ABDOMEN"),
    ("TAC de Abdomen - Urotac (Tracto Urinario / Cálculos)", Modality.CT, "TRACTO URINARIO"),
    ("TAC de Abdomen - Enterotac (Intestino Delgado / Enfermedad Inflamatoria)", Modality.CT, "INTESTINO"),
    ("TAC de Abdomen - Colono-TAC (Colonoscopía Virtual)", Modality.CT, "COLON"),
    ("TAC de Pelvis Simple", Modality.CT, "PELVIS"),
    ("TAC de Pelvis con Contraste (Oncológico / Ginecológico / Urológico)", Modality.CT, "PELVIS"),
    ("TAC de Pelvis - Angio-TAC Ilíacas / Runoff", Modality.CT, "VASCULAR PÉLVICA"),
    ("TAC de Columna (Cervical / Dorsal / Lumbar / Cuerpos / Espacios)", Modality.CT, "COLUMNA"),
    ("TAC de Extremidad / Articulación (3D Opcional)", Modality.CT, "EXTREMIDADES"),
    ("TAC de Aorta Abdominal (Aneurisma / Dissección / Endoprótesis)", Modality.CT, "VASCULAR AÓRTICA"),
    ("Angio-TAC Visceral (Renales / Mesentéricas / Celíaca / Suprarrenales)", Modality.CT, "VASCULAR VISCERAL"),
    ("PET-CT con FDG / Ga-68 (Oncológico / Infección / Inflamación)", Modality.CT, "PET-CT"),
    ("PET-CT PSMA / DOTATATE / FAPI / FLT / Colina", Modality.CT, "PET-CT"),
    
    # ===== RMN (MR) - CEREBRO =====
    ("RMN Cerebral Simple (Rutina: T1, T2, FLAIR, DWI, GRE)", Modality.MR, "CEREBRO"),
    ("RMN Cerebral con Contraste (Post-Gadolinio)", Modality.MR, "CEREBRO"),
    ("RMN Cerebral Simple + Contraste (Completa)", Modality.MR, "CEREBRO"),
    ("RMN Cerebral - Protocolo Epilepsia (Hipocampo, T2 coronal oblicuo, FLAIR, DWI)", Modality.MR, "CEREBRO"),
    ("RMN Cerebral - Protocolo Esclerosis Múltiple (McDonald, médula cervical/dorsal)", Modality.MR, "CEREBRO"),
    ("RMN Cerebral - Protocolo Demencia / Atrofia (Volumetría hipocampo)", Modality.MR, "CEREBRO"),
    ("RMN Cerebral - Protocolo Tumor (Perfusion, Espectroscopía, DWI, Post-contraste)", Modality.MR, "CEREBRO"),
    ("RMN Cerebral - Angio-RM (TOF / Contraste) Carótidas / Vertebrales / Círculo Willis", Modality.MR, "VASCULAR CEREBRAL"),
    ("RMN Cerebral - Venografía-RM (Senos Venosos)", Modality.MR, "VASCULAR CEREBRAL"),
    ("RMN Cerebral - Flujo Liquido (Cisternografía / Flujo CSF)", Modality.MR, "CEREBRO"),
    ("RMN Cerebral - Espectroscopía (1H-MRS) - Tumor / Epilepsia / Metabólico", Modality.MR, "ESPECTROSCOPÍA"),
    ("RMN de Órbitas / Vías Ópticas", Modality.MR, "ÓRBITAS"),
    ("RMN de Hipófisis / Silla Turca (Dinámica)", Modality.MR, "SELLA TÚRCICA"),
    ("RMN de Senos Paranasales", Modality.MR, "SENOS PARANASALES"),
    ("RMN de Cuello / Espacios Cervicales", Modality.MR, "CUELLO"),
    ("RMN de Glándulas Salivales", Modality.MR, "GLÁNDULAS SALIVALES"),
    ("RMN de Articulación Temporomandibular (ATM)", Modality.MR, "ATM"),
    
    # ===== RMN - COLUMNA =====
    ("RMN Columna Cervical (Simple / Contraste)", Modality.MR, "COLUMNA CERVICAL"),
    ("RMN Columna Dorsal (Simple / Contraste)", Modality.MR, "COLUMNA DORSAL"),
    ("RMN Columna Lumbar / Lumbosacra (Simple / Contraste)", Modality.MR, "COLUMNA LUMBAR"),
    ("RMN Columna Total / Segmentaria (Craneocervical / Dorsolumbar)", Modality.MR, "COLUMNA"),
    ("RMN Columna - Protocolo Mielopatía / Compresión Medular", Modality.MR, "COLUMNA"),
    ("RMN Columna - Post-Quirúrgica (Hernia Recidiva / Cicatriz / Infección)", Modality.MR, "COLUMNA"),
    
    # ===== RMN - ARTICULACIONES (MSK) =====
    ("RMN de Hombro (Simple / Contraste / Artro-RMN)", Modality.MR, "HOMBRO"),
    ("RMN de Codo (Simple / Contraste)", Modality.MR, "CODO"),
    ("RMN de Muñeca / Mano (Simple / Contraste)", Modality.MR, "MUÑECA/MANO"),
    ("RMN de Cadera (Simple / Contraste / Artro-RMN)", Modality.MR, "CADERA"),
    ("RMN de Rodilla (Simple / Contraste)", Modality.MR, "RODILLA"),
    ("RMN de Tobillo / Pie (Simple / Contraste)", Modality.MR, "TOBILLO/PIE"),
    ("RMN de Mandíbula / ATM", Modality.MR, "ATM"),
    
    # ===== RMN - MAMA =====
    ("RMN Mamaria Bilateral (Screening Alto Riesgo / Estadificación / Neoadyuvancia)", Modality.MR, "MAMA"),
    ("RMN Mamaria Unilateral (Problema Diagnóstico)", Modality.MR, "MAMA"),
    ("RMN Mamaria - Biopsia Guiada / Marcaje Prequirúrgico", Modality.MR, "MAMA"),
    
    # ===== RMN - ABDOMEN / PELVIS =====
    ("RMN Abdominal - Hepática (LI-RADS: Primovial, Portal, Retrasada, Hepatobiliar)", Modality.MR, "HÉPATICA"),
    ("RMN Abdominal - Pancreática / MRCP (Vías Biliares / Páncreas / IPMN)", Modality.MR, "PANCREÁTICA"),
    ("RMN Abdominal - Renal / Suprarrenal (Caracterización Lesión)", Modality.MR, "RENAL/SUPRARRENAL"),
    ("RMN Abdominal - Vascular (Porta / Hepática / Renales / Mesentérica)", Modality.MR, "VASCULAR ABDOMINAL"),
    ("RMN Pélvica - Ginecológica (Endometriosis / Miomas / Estadificación Cervix/Endometrio/Ovario)", Modality.MR, "PELVIS GINECOLÓGICA"),
    ("RMN Pélvica - Rectal (TME / MRF / EMVI - Estadificación Cáncer Rectal)", Modality.MR, "RECTO"),
    ("RMN Pélvica - Prostática (mpMRI PI-RADS v2.1 / Biopsia Fusión / Vigilancia Activa)", Modality.MR, "PRÓSTATA"),
    ("RMN Pélvica - Urológica (Vejía / Uretra / Próstata)", Modality.MR, "UROLÓGICA"),
    ("RMN Pélvica - Partes Blandas / MSK Pélvico", Modality.MR, "PELVIS"),
    
    # ===== RMN - CARDIACA =====
    ("RMN Cardíaca (CMR: Viabilidad LGE, Perfusión Estrés, Función, Valvulopatías, Miocardiopatías, Congénitas, T1/T2/ECV)", Modality.MR, "CARDIO"),
    ("RMN Cardíaca - Angio-RM Coronaria / Aorta / Pulmonar", Modality.MR, "CARDIO"),
    
    # ===== RMN - VASCULAR =====
    ("Angio-RM Aorta Torácica / Abdominal / Ilíacas / Runoff", Modality.MR, "VASCULAR AÓRTICA"),
    ("Angio-RM Carotídeas / Vertebrales / Cerebral", Modality.MR, "VASCULAR CEREBRAL"),
    ("Angio-RM Renales / Mesentéricas / Viscerales", Modality.MR, "VASCULAR VISCERAL"),
    ("Angio-RM Miembros (Runoff)", Modality.MR, "VASCULAR PERIFÉRICA"),
    ("Venografía-RM (Senos Venosos Cerebrales / Vena Cava / Porta)", Modality.MR, "VASCULAR VENOSA"),
    
    # ===== ECOGRAFÍA (US) - ABDOMEN =====
    ("Ecografía Abdominal Completa (Hígado, VB, Vías Biliares, Páncreas, Bazo, Riñones, Aorta, IVC)", Modality.US, "ABDOMEN"),
    ("Ecografía Abdominal Superior (Hígado, VB, Páncreas, Bazo)", Modality.US, "ABDOMEN"),
    ("Ecografía Hepática (Parénquima, VB, Vías Biliares, Vascular Hepática ± Elastografía)", Modality.US, "HÉPATICA"),
    ("Ecografía de Vías Biliares / Vesícula Biliar (Ayuno)", Modality.US, "VÍAS BILIARES"),
    ("Ecografía Pancreática (Cabeza, Cuerpo, Cola, Conducto de Wirsung)", Modality.US, "PANCREÁTICA"),
    ("Ecografía Renal y Vejiga (Riñones, Vejiga, Próstata en varón)", Modality.US, "RENAL"),
    ("Ecografía de Aorta Abdominal / IVC (Aneurisma / Trombosis)", Modality.US, "VASCULAR ABDOMINAL"),
    ("Ecografía de Bazo (Tamaño, Parénquima, Lesiones)", Modality.US, "BÁZICO"),
    ("Ecografía de Glándulas Suprarrenales", Modality.US, "SUPRARRENALES"),
    
    # ===== ECOGRAFÍA - PELVIS / GINE / OBSTÉTRICA =====
    ("Ecografía Pélvica Vía Abdominal (Útero, Ovario, Vejiga, Douglas)", Modality.US, "PELVIS"),
    ("Ecografía Transvaginal (Endometrio, Miomas, Ovario, Folículos, Embarazo Temprano)", Modality.US, "TRANSVAGINAL"),
    ("Ecografía Obstétrica - 1er Trimestre (Datación, Translucencia Nucal, Cromosomopatías)", Modality.US, "OBSTÉTRICA"),
    ("Ecografía Obstétrica - 2do Trimestre (Morfológica Fetal Completa, Órganos, Biometría, Doppler Ut/Arteria Umbilical)", Modality.US, "OBSTÉTRICA"),
    ("Ecografía Obstétrica - 3er Trimestre (Crecimiento, Líquido Amniótico, Placenta, Doppler, Presentación, Perfil Biofísico)", Modality.US, "OBSTÉTRICA"),
    ("Ecografía Obstétrica - Gemelar / Múltiple (Corionicidad, Discordancia, TTTS)", Modality.US, "OBSTÉTRICA"),
    ("Ecografía Cervicometría (Longitud Cervical, Prematuridad)", Modality.US, "OBSTÉTRICA"),
    ("Ecografía Obstétrica 3D/4D (Superficie Fetal, Malformaciones)", Modality.US, "OBSTÉTRICA"),
    ("Ecografía Transrectal Próstata (Volumen, Zonas, Lesiones, Biopsia Guiada)", Modality.US, "TRANSRECTAL"),
    ("Ecografía Escrotal / Testicular (Tumor, Varicocele, Hidrocele, Epididimitis, Doppler Testicular)", Modality.US, "TESTÍCULO"),
    ("Ecografía Pene (Doppler Cavernoso, Prostaglandina, Índice Rigidez, Fotopletismografía)", Modality.US, "PENE"),
    
    # ===== ECOGRAFÍA - MAMA =====
    ("Ecografía Mamaria Bilateral (Densidad, Masas, Quistes, Ganglios Axilares ± Elastografía)", Modality.US, "MAMA"),
    ("Ecografía Mamaria Unilateral (Problema Focal, Seguimiento)", Modality.US, "MAMA"),
    ("Ecografía Mamaria - BAAF / BAGB Guiada (Biopsia / Marcaje)", Modality.US, "MAMA"),
    ("Ecografía Mamaria - Post-Quirúrgica / Post-Radioterapia / Prótesis", Modality.US, "MAMA"),
    
    # ===== ECOGRAFÍA - TIROIDES / CUELLO =====
    ("Ecografía Tiroides y Cuello (Lóbulos, Istmo, Ganglios Cervicales Niveles II-VI ± Elastografía)", Modality.US, "TIROIDES/CUELLO"),
    ("Ecografía Paratiroides (Adenoma / Hiperplasia)", Modality.US, "PARATIROIDES"),
    ("Ecografía Glándulas Salivales (Parótida, Submandibular, Sublingual ± Sialografía US)", Modality.US, "GLÁNDULAS SALIVALES"),
    ("Ecografía Partes Blandas Cuello (Ganglios, Quistes, Masas, Vascular Cervical)", Modality.US, "PARTES BLANDAS CUELLO"),
    
    # ===== ECOGRAFÍA - VASCULAR (DOPPLER) =====
    ("Eco-Doppler Carotídeo / Vertebral (Intima-Media, Placas, Estenosis, Flujo)", Modality.US, "VASCULAR CEREBRAL"),
    ("Eco-Doppler Transcraneal (Arterias Cerebrales, Vasoespasmo, Microburbujas, PFO)", Modality.US, "VASCULAR CEREBRAL"),
    ("Eco-Doppler Arterial Miembros Inferiores (Femoral, Poplítea, Tibiales, Índice Tobillo-Brazo)", Modality.US, "VASCULAR PERIFÉRICA"),
    ("Eco-Doppler Arterial Miembros Superiores (Subclavia, Axilar, Braquial, Radial, Cubital)", Modality.US, "VASCULAR PERIFÉRICA"),
    ("Eco-Doppler Venoso Miembros Inferiores (Trombosis Venosa Profunda, Insuficiencia, Varices, Mapeo Safena)", Modality.US, "VASCULAR VENOSA"),
    ("Eco-Doppler Venoso Miembros Superiores (Trombosis, Acceso Diálisis, Punciones)", Modality.US, "VASCULAR VENOSA"),
    ("Eco-Doppler Vena Cava / Vena Porta (Trombosis, Hipertensión Portal, Shunts)", Modality.US, "VASCULAR ABDOMINAL"),
    ("Eco-Doppler Renal / Suprarrenal / Mesentérico (Hipertensión Renovascular)", Modality.US, "VASCULAR VISCERAL"),
    ("Eco-Doppler Pene (Prostaglandina, Cavernoso, Índice Rigidez, Fotopletismografía, Enfermedad Peyronie)", Modality.US, "VASCULAR PENEANA"),
    ("Eco-Doppler Testicular (Espermatoceles, Varicocele, Torsión, Tumores, Flujo)", Modality.US, "VASCULAR TESTICULAR"),
    
    # ===== ECOGRAFÍA - CARDIACA =====
    ("Ecocardiograma Transtorácico (Bidimensional, M-Mode, Doppler Color/Espectral, Tejidos, Strain, 3D)", Modality.US, "CARDÍACA"),
    ("Ecocardiograma Transesofágico (Bidimensional, Doppler, Color, 3D, Contraste)", Modality.US, "CARDÍACA"),
    ("Ecocardiograma de Estrés (Ejercicio / Farmacológico - Dipiridamol/Dobutamina ± Contraste / Strain)", Modality.US, "CARDÍACA"),
    ("Ecocardiograma Fetal (Anatomía Cardíaca, Arritmias, Hemodinamia)", Modality.US, "CARDÍACA FETAL"),
    ("Ecocardiograma Neonatal / Pediátrico (Cardiopatías Congénitas, Shunts, Hipertensión Pulmonar)", Modality.US, "CARDÍACA PEDIÁTRICA"),
    
    # ===== ECOGRAFÍA - MSK / PEDIÁTRICA / ESPECIALES =====
    ("Ecografía MSK Hombro (Manguito Rotador, Bíceps, Articulación Acromioclavicular, Bursa, Dinámica)", Modality.US, "HOMBRO"),
    ("Ecografía MSK Codo (Epicóndilos, Nervio Cubital, Ligamentos, Bursa Olecranon)", Modality.US, "CODO"),
    ("Ecografía MSK Muñeca/Mano (Tendones Extensores/Flexores, Nervio Mediano/Cubital, Gangliones, Articulaciones)", Modality.US, "MUÑECA/MANO"),
    ("Ecografía MSK Cadera (Efusiones, Sinovitis, Tendones, Bursa, Snap, Graf Infantil)", Modality.US, "CADERA"),
    ("Ecografía MSK Rodilla (Cuádriceps, Rotuliano, Colaterales, Cruzados, Meniscos, Quiste Baker, Bursas)", Modality.US, "RODILLA"),
    ("Ecografía MSK Tobillo/Pie (Aquiles, Peroneos, Tibial Posterior, Fascitis Plantar, Morton, Articulaciones)", Modality.US, "TOBILLO/PIE"),
    ("Ecografía MSK Cuello (Esternocleidomastoideo, Escalenos, Ganglios, Raíces Nerviosas)", Modality.US, "CUELLO"),
    ("Ecografía Cadera Infantil (Graf - Displasia Evolutiva)", Modality.US, "CADERA PEDIÁTRICA"),
    ("Ecografía Transfontanelar Neonatal (Hemorragia Intraventricular, Leucomalacia, Hidrocefalia)", Modality.US, "FONTANELA"),
    ("Ecografía Prenatal / Fetal (Sistemas, Biometría, Doppler, Malformaciones)", Modality.US, "PRENATAL"),
    ("Ecografía Partes Blandas Genérica (Masa, Absceso, Hematoma, Cuerpo Extraño, Lipoma, Hernia, Ganglión)", Modality.US, "PARTES BLANDAS"),
    
    # ===== MEDICINA NUCLEAR (NM) =====
    ("Gammagrafía Ósea (Survey Corpóreo / SPECT / SPECT-CT / 3 Fases)", Modality.NM, "ÓSEA"),
    ("Gammagrafía Tiroidea (Tc-99m / I-123 / I-131) / Paratiroides (Sestamibi SPECT/CT)", Modality.NM, "ENDOCRINO"),
    ("Gammagrafía Hepática / Esplénica (Coloides / RBC Marcados / Hemangioma)", Modality.NM, "HEPÁTICO/ESPLÉNICO"),
    ("Gammagrafía Pulmonar V/Q (Ventilación/Perfusión SPECT - TEP)", Modality.NM, "PULMONAR"),
    ("Gammagrafía Perfusión Miocárdica (SPECT/CT - Stress/Reposo 1-2 días / Viabilidad / Función)", Modality.NM, "CARDÍACA"),
    ("Ventriculografía Nuclear (Reposo / Stress - FEVI)", Modality.NM, "CARDÍACA"),
    ("Gammagrafía Renal - Renograma Dinámico (MAG3/DTPA ± Captopril) / DMSA Cortical", Modality.NM, "RENAL"),
    ("Gammagrafía GI (Vaciamiento Gástrico / Tránsito Intestinal / Reflujo / Sangrado / Meckel)", Modality.NM, "GASTROINTESTINAL"),
    ("Gammagrafía Infección/Inflamación (Leucocitos Marcados / Anti-Granulocitos / Ciprofloxacina / MIBG / FDG-PET / Osteomielitis / Prótesis)", Modality.NM, "INFECCIÓN"),
    ("Gammagrafía Oncológica (MIBI Mamaria / Ganglios Centinela / MIBG Neuroendocrino / Octreoscan / FDG-PET)", Modality.NM, "ONCOLÓGICO"),
    ("Gammagrafía Linfática (Linfangiografía Isotópica / Ganglio Centinela)", Modality.NM, "LINFÁTICA"),
    ("Gammagrafía Cerebral (Perfusión / Dopamina Transportador DAT-SPECT / Beta-Amilode PET)", Modality.NM, "CEREBRO"),
    ("Terapia Metabólica (I-131 Tiroides / Lu-177 DOTATATE / Ra-223 Ósea / Y-90 Radioembolización)", Modality.NM, "TERAPIA"),
    
    # ===== DENSITOMETRÍA / OTROS =====
    ("Densitometría Ósea DEXA (Columna Lumbar / Cadera / Cuello Femoral / Antebrazo / Cuerpo Total / VFA / TBS)", Modality.CR, "DENSITOMETRÍA"),
    ("Densitometría Ósea Ultrasónica (Calcáneo / Tibia)", Modality.CR, "DENSITOMETRÍA"),
    ("Radiografía Dental Periapical / Interproximal / Oclusal", Modality.DX, "DENTAL"),
    ("Radiografía Panorámica (Ortopantomografía)", Modality.DX, "DENTAL"),
    ("Telerradiografía Cefalométrica (Ortodoncia / Cirugía Ortognática)", Modality.CR, "CRÁNEO"),
    ("CBCT (Tomografía Cone Beam) - Maxilofacial / Dental / Senos / ATM", Modality.CT, "MAXILOFACIAL"),
]

async def main():
    import os
    db_url = os.getenv('DATABASE_URL', 'sqlite+aiosqlite:///./radreport.db')
    engine = create_async_engine(db_url)
    
    async with AsyncSession(engine) as session:
        # Ver existentes
        result = await session.execute(select(Template.name, Template.modality, Template.body_part))
        existentes = {(r.name, r.modality.value, r.body_part) for r in result}
        print(f"Templates existentes: {len(existentes)}")
        
        creados = 0
        for nombre, modalidad, parte in TEMPLATES_GRANULARES:
            key = (nombre, modalidad.value, parte)
            if key not in existentes:
                template = Template(
                    id=uuid.uuid4(),
                    name=nombre,
                    modality=modalidad,
                    body_part=parte,
                    description=f"Plantilla estándar para {nombre}",
                    sections=SECCIONES_BASE.get(modalidad.value, SECCIONES_BASE["OT"]),
                    version="1.0",
                    is_active=True,
                    created_at=datetime.utcnow(),
                    updated_at=datetime.utcnow(),
                )
                session.add(template)
                creados += 1
                print(f"  + {nombre} ({modalidad.value} - {parte})")
            else:
                print(f"  = {nombre} (ya existe)")
        
        await session.commit()
        print(f"\nTotal creados: {creados}")

if __name__ == "__main__":
    asyncio.run(main())
