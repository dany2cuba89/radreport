# Términos de Licencia - RadReport

## 1. Definiciones

**RadReport** ("El Software"): Sistema de reporting radiológico que incluye backend (FastAPI), frontend (React PWA), documentación, scripts de instalación y configuración.

**Licenciatario** ("Usted", "Hospital"): Entidad legal que adquiere la licencia de uso.

**Licenciante** ("Proveedor", "Nosotros"): Desarrollador y titular de derechos de RadReport.

**Licencia**: Autorización revocable y no exclusiva para usar El Software bajo los términos aquí descritos.

**Período de Licencia**: 365 días desde la fecha de emisión, renovable anualmente.

**Clave de Licencia**: Cadena codificada en Base64URL firmada digitalmente (RSA-PSS-SHA256) que contiene los parámetros de la licencia.

---

## 2. Concesión de Licencia

Sujeto al pago de las tarifas correspondientes y al cumplimiento de este acuerdo, el Licenciante concede al Licenciatario una licencia **revocable, no exclusiva, intransferible y limitada** para:

1. **Instalar y ejecutar** El Software en servidores propios del Hospital (on-premise)
2. **Usar** El Software para fines internos de reporting radiológico del Hospital
3. **Acceder** a actualizaciones de mantenimiento (versiones patch) durante la vigencia
4. **Recibir** soporte técnico según el nivel contratado

**No se concede derecho a:**
- Sublicenciar, arrendar, vender o distribuir El Software
- Modificar, descompilar, hacer ingeniería inversa
- Usar El Software para prestar servicios a terceros (SaaS, hosting)
- Remover avisos de copyright, marca o patente

---

## 3. Alcance Funcional

La licencia incluye los siguientes **módulos habilitados** (según plan contratado):

| Módulo | Descripción |
|--------|-------------|
| **core** | Reporting estructurado, plantillas, workflow, PDF, pacientes, auditoría |
| **hl7** | Motor HL7 v2.x MLLP (ORM/ADT inbound, ORU/MDM outbound) |
| **dicom** | MWL SCP, C-FIND SCU (XAVIA/IMEDIG), Storage SCP opcional |
| **pwa** | Progressive Web App offline-first (Service Worker, IndexedDB, Background Sync) |
| **minseap** | Generador estadístico MINSAP (XML/CSV/PDF) |

Los módulos activos se definen en la Clave de Licencia (`modules_enabled`).

---

## 4. Límites de Uso

| Límite | Valor Estándar | Ampliable |
|--------|----------------|-----------|
| **Usuarios concurrentes** | 50 | Sí (plan superior) |
| **Estudios/mes** | 10,000 | Sí (plan superior) |
| **Servidores de producción** | 1 clúster | Sí (multi-sede) |
| **Almacenamiento PDF** | Ilimitado (disco local) | N/A |

El exceso sostenido de límites puede requerir actualización de plan.

---

## 5. Vigencia y Renovación

### Vigencia
- La licencia es válida por **365 días** desde `issued_at`
- Al expirar (`expires_at`): El Software entra en **modo solo lectura**
  - No se pueden crear/editar estudios
  - No se generan PDFs
  - API devuelve `403 License Expired`
  - Acceso a datos histórico permanece para exportación

### Renovación
1. **Notificación**: 30, 15, 7 y 1 día antes por email (contact_email)
2. **Proceso**: Contactar proveedor → Pago → Nueva clave firmada
3. **Aplicación**: Admin ingresa nueva clave vía UI o API
4. **Continuidad**: Sin interrupción si se renueva antes de expirar

### Renovación Tardía
- Hasta 30 días post-expiración: Reactivación inmediata tras pago
- 30-90 días: Reactivación + recargo 10%
- > 90 días: Nueva licencia (puede requerir migración de datos)

---

## 6. Soporte Técnico

### Niveles Incluidos (Standard)
| Canal | Horario | Tiempo Respuesta |
|-------|---------|------------------|
| Email | Lun-Vie 8:00-17:00 GMT-4 | 24h hábiles |
| Portal tickets | 24/7 | 48h hábiles |

### Niveles Opcionales (Adicional)
- **Profesional**: Teléfono + Email, 8h respuesta, ventana mantenimiento acordada
- **Empresarial**: 24/7, 2h respuesta, ingeniero dedicado, SLA 99.9%

### Alcance del Soporte
**Incluido:**
- Instalación y configuración inicial
- Diagnóstico errores de Software
- Actualizaciones patch (seguridad, bugfixes)
- Consultas de configuración HL7/DICOM
- Ayuda con backup/restore

**No Incluido:**
- Desarrollo de features a medida
- Integración con sistemas no estándar
- Administración de servidores/red del Hospital
- Capacitación presencial (contratable aparte)
- Migración de datos de sistemas legacy

---

## 7. Actualizaciones

### Versiones Patch (x.y.Z)
- Correcciones de seguridad y bugs
- **Incluidas** en licencia vigente
- Aplicación: `docker compose pull && docker compose up -d`

### Versiones Minor (x.Y.z)
- Nuevas funcionalidades, mejoras
- **Incluidas** en licencia vigente
- Requieren: `alembic upgrade head` + reinicio

### Versiones Major (X.y.z)
- Cambios breaking (API, schema BD, arquitectura)
- **Pueden requerir** nueva licencia o adenda
- Notificación con 90 días de antelación
- Migración asistida incluida en soporte Profesional+

---

## 8. Propiedad Intelectual

- El Software es propiedad exclusiva del Licenciante
- Todos los derechos no concedidos expresamente están reservados
- El Licenciatario no adquiere título, patente ni copyright sobre El Software
- Los datos clínicos generados son propiedad del Hospital

---

## 9. Confidencialidad

Ambas partes acuerdan mantener confidencial:
- Claves RSA (privada/pública) de firma de licencias
- Credenciales de acceso, API keys, passwords
- Configuraciones de red interna (IPs, puertos, AE Titles)
- Datos de pacientes (PHI) - **Ley cubana de protección de datos**

---

## 10. Garantías y Limitación de Responsabilidad

### Garantía Limitada
El Licenciante garantiza que El Software:
- Funciona sustancialmente según documentación (MANUAL_TECNICO)
- No contiene código malicioso intencional
- Recibe patches de seguridad durante vigencia

### Exclusiones
**NO HAY GARANTÍA DE:**
- Disponibilidad 100% (sin SLA estándar)
- Compatibilidad con hardware/software no especificado
- Cumplimiento normativo específico (MINSAP, ONAT) - responsabilidad del Hospital
- Ausencia total de bugs

### Limitación de Responsabilidad
**La responsabilidad total del Licenciante no excederá el 50% de la tarifa anual pagada.**

**EXCLUIDOS:** Daños indirectos, incidentales, consecuentes, pérdida de beneficios, datos o uso.

---

## 11. Terminación

### Por el Licenciatario
- Notificación escrita 30 días antes
- Reembolso prorrateado (meses no usados) solo si termina por incumplimiento proveedor

### Por el Licenciante
- Impago > 15 días tras notificación
- Uso fuera de alcance (SaaS, reventa, ingeniería inversa)
- Violación confidencialidad o seguridad
- Efecto: Revocación inmediata de Clave de Licencia

### Efectos de Terminación
- Cese de uso del Software
- Devolución/destrucción de copias (excepto backup datos clínicos)
- Exportación de datos en formato estándar (HL7, DICOM, CSV) en 30 días
- Proveedor asiste migración (tarifa profesional)

---

## 12. Ley Aplicable y Jurisdicción

- **Ley aplicable**: República de Cuba
- **Jurisdicción**: Tribunales competentes de La Habana
- **Idioma**: Español (versión vinculante)

---

## 13. Disposiciones Generales

### Divisibilidad
Si alguna cláusula es inválida, las demás permanecen en vigor.

### Cesión
El Licenciatario no puede ceder esta licencia sin consentimiento escrito.

### Notificaciones
Válidas si enviadas a emails registrados (contact_email, soporte@radreport.local).

### Acuerdo Completo
Este documento sustituye toda comunicación previa. Modificaciones requieren firma digital de ambas partes.

---

## 14. Anexos

### Anexo A: Clave de Licencia - Ejemplo
```
eyJob3NwaXRhbF9uYW1lIjoiSG9zcGl0YWwgQXJuYWxkbyBNaWxpYW4gQ2FzdHJvIiwiaG9zcGl0YWxfY29kZSI6IkhBTVMiLCJpc3N1ZWRfYXQiOiIyMDI2LTAxLTE1VDEwOjAwOjAwIiwiZXhwaXJlc19hdCI6IjIwMjctMDEtMTVUMTA6MDA6MDAiLCJtYXhfdXNlcnMiOjUwLCJtYXhfc3R1ZGllc19wZXJfbW9udGgiOjEwMDAwLCJtb2R1bGVzX2VuYWJsZWQiOlsiY29yZSIsImhsNyIsImRpY29tIiwicHdhIiwibWluc2VhcCJdLCJoa3c... (firma RSA)
```

### Anexo B: Formulario de Renovación
```
Hospital: ___________________________________
Código: ___________________________________
Contacto: _________________________________
Email: ___________________________________
Plan actual: [ ] Standard  [ ] Profesional  [ ] Empresarial
Módulos solicitados: [ ] core  [ ] hl7  [ ] dicom  [ ] pwa  [ ] minseap
Límite usuarios: ________  Estudios/mes: ________
Firma autorizada: _________________________  Fecha: __________
```

### Anexo C: Especificaciones Técnicas Mínimas
Ver `INSTALACION.md` → Requisitos del Sistema

---

**FIRMA DIGITAL PROVEEDOR**
```
RadReport v0.1.0
Licencia Comercial Estándar
Emitida: 2026-01-15
Válida hasta: 2027-01-15
Firma: RSA-PSS-SHA256 (clave pública adjunta)
```

---
*Documento versión 1.0 - Enero 2026*
*RadReport - Sistema de Reporting Radiológico*