"""PDF generation service for study reports"""
from datetime import datetime
from typing import Optional
import io

from weasyprint import HTML, CSS
from jinja2 import Environment, BaseLoader

from app.models import Study, StudyStatus, Modality, User, Patient, Template
from app.services.template_catalog import get_builtin_template


PDF_TEMPLATE = """
<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <title>Informe Radiológico - {{ study.accession_number }}</title>
    <style>
        @page {
            size: A4;
            margin: 2cm 1.5cm;
            @top-center {
                content: "INFORME RADIOLÓGICO";
                font-size: 10px;
                color: #666;
            }
            @bottom-center {
                content: "Página " counter(page) " de " counter(pages);
                font-size: 10px;
                color: #666;
            }
        }
        body {
            font-family: 'DejaVu Sans', 'Helvetica', 'Arial', sans-serif;
            font-size: 11px;
            line-height: 1.5;
            color: #1a1a1a;
        }
        .header {
            display: flex;
            justify-content: space-between;
            border-bottom: 2px solid #0ea5e9;
            padding-bottom: 10px;
            margin-bottom: 20px;
        }
        .header-left h1 {
            font-size: 20px;
            margin: 0;
            color: #0ea5e9;
        }
        .header-left p {
            margin: 4px 0 0;
            font-size: 12px;
            color: #666;
        }
        .header-right {
            text-align: right;
        }
        .header-right .accession {
            font-family: monospace;
            font-size: 14px;
            font-weight: bold;
            color: #0ea5e9;
        }
        .section {
            margin-bottom: 20px;
        }
        .section-title {
            font-size: 13px;
            font-weight: bold;
            color: #0ea5e9;
            border-bottom: 1px solid #e2e8f0;
            padding-bottom: 4px;
            margin-bottom: 10px;
            text-transform: uppercase;
        }
        .info-grid {
            display: grid;
            grid-template-columns: repeat(2, 1fr);
            gap: 8px 16px;
        }
        .info-item {
            display: flex;
            flex-direction: column;
        }
        .info-label {
            font-size: 10px;
            text-transform: uppercase;
            color: #666;
            font-weight: 600;
        }
        .info-value {
            font-size: 11px;
        }
        .report-content {
            white-space: pre-wrap;
            font-family: 'DejaVu Sans', 'Helvetica', 'Arial', sans-serif;
            line-height: 1.6;
        }
        .footer {
            margin-top: 30px;
            padding-top: 10px;
            border-top: 1px solid #e2e8f0;
            font-size: 9px;
            color: #999;
            text-align: center;
        }
        .status-badge {
            display: inline-block;
            padding: 2px 8px;
            border-radius: 4px;
            font-size: 10px;
            font-weight: bold;
            text-transform: uppercase;
        }
        .status-recibido { background: #e0f2fe; color: #075985; }
        .status-revisado { background: #fef3c7; color: #92400e; }
        .status-aprobado { background: #dcfce7; color: #166534; }
        .priority-normal { background: #f3f4f6; color: #374151; }
        .priority-urgent { background: #fef3c7; color: #92400e; }
        .priority-stat { background: #fee2e2; color: #991b1b; }
        .watermark {
            position: fixed;
            top: 50%;
            left: 50%;
            transform: translate(-50%, -50%) rotate(-45deg);
            font-size: 80px;
            font-weight: bold;
            color: rgba(239, 68, 68, 0.15);
            pointer-events: none;
            z-index: 1000;
            white-space: nowrap;
            user-select: none;
        }
        .draft-notice {
            background: #fef2f2;
            border: 1px solid #fecaca;
            border-radius: 4px;
            padding: 8px 12px;
            margin-bottom: 20px;
            text-align: center;
            color: #991b1b;
            font-weight: 600;
        }
        </style>
        </head>
        <body>
        {% if not is_signed %}
        <div class="watermark">SIN APROBACIÓN — SIN VALIDEZ LEGAL</div>
        <div class="draft-notice">
            ⚠️ ESTE DOCUMENTO NO HA SIDO APROBADO Y NO TIENE VALIDEZ LEGAL — Solo para revisión interna
        </div>
        {% endif %}
    <div class="header">
        <div class="header-left">
            <h1>Informe Radiológico</h1>
            <p>{{ hospital_name or 'Hospital' }} — Servicio de Radiología</p>
        </div>
        <div class="header-right">
            <div class="accession">{{ study.accession_number }}</div>
            <div style="margin-top: 4px;">
                <span class="status-badge status-{{ study.status.value.replace('_', '-') }}">{{ study.status.value|capitalize }}</span>
            </div>
        </div>
    </div>

    <div class="section">
        <div class="section-title">Datos del Paciente</div>
        <div class="info-grid">
            <div class="info-item">
                <span class="info-label">Nombre</span>
                <span class="info-value">{{ study.patient.last_name }}, {{ study.patient.first_name }}</span>
            </div>
            <div class="info-item">
                <span class="info-label">MRN / CI</span>
                <span class="info-value">{{ study.patient.mrn }}{% if study.patient.ci %} / {{ study.patient.ci }}{% endif %}</span>
            </div>
            <div class="info-item">
                <span class="info-label">Fecha Nac. / Edad</span>
                <span class="info-value">{% if study.patient.birth_date %}{{ study.patient.birth_date.strftime('%d/%m/%Y') }}{% else %}—{% endif %}</span>
            </div>
            <div class="info-item">
                <span class="info-label">Sexo</span>
                <span class="info-value">{% if study.patient.sex %}{{ study.patient.sex }}{% else %}—{% endif %}</span>
            </div>
        </div>
    </div>

    <div class="section">
        <div class="section-title">Datos del Estudio</div>
        <div class="info-grid">
            <div class="info-item">
                <span class="info-label">Modalidad</span>
                <span class="info-value">{{ study.modality.value }}</span>
            </div>
            <div class="info-item">
                <span class="info-label">Descripción</span>
                <span class="info-value">{{ study.study_description or '—' }}</span>
            </div>
            <div class="info-item">
                <span class="info-label">Parte Corporal</span>
                <span class="info-value">{{ study.body_part or '—' }}</span>
            </div>
            <div class="info-item">
                <span class="info-label">Médico Referente</span>
                <span class="info-value">{{ study.referring_physician or (study.reviewer.full_name if study.reviewer else '—') or '—' }}</span>
            </div>
            <div class="info-item">
                <span class="info-label">Fecha / Hora</span>
                <span class="info-value">{{ study.study_date.strftime('%d/%m/%Y') if study.study_date else '—' }} {{ study.study_time or '' }}</span>
            </div>
            <div class="info-item">
                <span class="info-label">Prioridad</span>
                <span class="info-value">
                    <span class="status-badge priority-{{ ['normal', 'urgent', 'stat'][study.priority] }}">
                        {{ ['Normal', 'Urgente', 'STAT'][study.priority] }}
                    </span>
                </span>
            </div>
            <div class="info-item">
                <span class="info-label">Plantilla</span>
                <span class="info-value">{{ template_name }}</span>
            </div>
        </div>
    </div>

    <div class="section">
        <div class="section-title">Informe</div>
        <div class="report-content">{{ study.report_text or 'Sin contenido' }}</div>
    </div>

    <div class="footer">
        <p>RadReport — Sistema de Reporting Radiológico Offline-first</p>
        <p>Generado el {{ (study.created_at or datetime.now()).strftime('%d/%m/%Y %H:%M') }}</p>
    </div>
</body>
</html>
"""


def generate_study_pdf(
    study: Study,
    is_signed: bool = False,
    hospital_name: Optional[str] = None,
) -> bytes:
    """Generate PDF bytes for a study report

    Args:
        study: The Study object with all relationships loaded
        is_signed: Whether the study is approved (APROBADO)
        hospital_name: Nombre del hospital (por defecto se lee de system_config)
    """
    if hospital_name is None:
        try:
            from app.services.license import SystemConfigManager
            hospital_name = SystemConfigManager.get_config("general.hospital_name", "Hospital")
        except Exception:
            hospital_name = "Hospital"
    # Verify fonts exist, fallback to system defaults
    import os
    font_paths = {
        'regular': '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',
        'bold': '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',
    }
    
    for name, path in font_paths.items():
        if not os.path.exists(path):
            # Try common alternative locations
            alt_paths = [
                f'/usr/share/fonts/truetype/dejavu/DejaVuSans{"" if name == "regular" else "-Bold"}.ttf',
                f'/usr/share/fonts/dejavu/DejaVuSans{"" if name == "regular" else "-Bold"}.ttf',
                f'/usr/local/share/fonts/dejavu/DejaVuSans{"" if name == "regular" else "-Bold"}.ttf',
            ]
            for alt in alt_paths:
                if os.path.exists(alt):
                    font_paths[name] = alt
                    break
            else:
                # Font not found, will use system default
                font_paths[name] = None

    # Resolve the template title from the packaged catalog; SQL rows are not required.
    builtin_template = get_builtin_template(str(study.template_id)) if study.template_id else None
    template_name = (
        builtin_template["name"] if builtin_template
        else (study.study_description or "Plantilla personalizada") if study.template_id
        else "Reporte libre"
    )

    # Create Jinja2 environment
    env = Environment(loader=BaseLoader())
    template = env.from_string(PDF_TEMPLATE)

    # Render HTML
    html_content = template.render(
        study=study,
        template_name=template_name,
        datetime=datetime,
        is_signed=is_signed,
        hospital_name=hospital_name,
    )

    # Generate PDF with WeasyPrint
    html = HTML(string=html_content)
    
    # Build CSS with available fonts
    css_font_faces = []
    if font_paths['regular']:
        css_font_faces.append(f"""
        @font-face {{
            font-family: 'DejaVu Sans';
            src: url('{font_paths['regular']}');
        }}""")
    if font_paths['bold']:
        css_font_faces.append(f"""
        @font-face {{
            font-family: 'DejaVu Sans';
            font-weight: bold;
            src: url('{font_paths['bold']}');
        }}""")
    
    css_content = "\n".join(css_font_faces) if css_font_faces else ""
    css = CSS(string=css_content) if css_content else CSS(string="")

    pdf_bytes = html.write_pdf(stylesheets=[css])
    return pdf_bytes