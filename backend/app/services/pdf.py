"""PDF generation service for study reports"""
from datetime import datetime
from typing import Optional
import io

from weasyprint import HTML, CSS
from jinja2 import Environment, BaseLoader

from app.models import Study, StudyStatus, Modality, User, Patient, Template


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
        .signature-block {
            margin-top: 40px;
            padding-top: 20px;
            border-top: 1px solid #e2e8f0;
        }
        .signature-line {
            display: flex;
            align-items: flex-end;
            gap: 20px;
        }
        .signature-item {
            flex: 1;
            text-align: center;
        }
        .signature-item .line {
            border-bottom: 1px solid #333;
            height: 40px;
        }
        .signature-item .name {
            font-weight: bold;
            margin-top: 4px;
        }
        .signature-item .role {
            font-size: 10px;
            color: #666;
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
        .status-pending { background: #f3f4f6; color: #374151; }
        .status-in_progress { background: #dbeafe; color: #1e40af; }
        .status-dictated { background: #fef3c7; color: #92400e; }
        .status-signed { background: #dcfce7; color: #166534; }
        .status-delivered { background: #ede9fe; color: #5b21b6; }
        .priority-normal { background: #f3f4f6; color: #374151; }
        .priority-urgent { background: #fef3c7; color: #92400e; }
        .priority-stat { background: #fee2e2; color: #991b1b; }
    </style>
</head>
<body>
    <div class="header">
        <div class="header-left">
            <h1>Informe Radiológico</h1>
            <p>Hospital Arnaldo Milián Castro — Servicio de Radiología</p>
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
                <span class="info-value">{{ study.referring_physician or '—' }}</span>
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
                <span class="info-value">{{ study.template.name if study.template else 'Reporte libre' }}</span>
            </div>
        </div>
    </div>

    <div class="section">
        <div class="section-title">Informe</div>
        <div class="report-content">{{ study.report_text or 'Sin contenido' }}</div>
    </div>

    {% if study.author_signed_at %}
    <div class="signature-block">
        <div class="section-title">Firma Digital</div>
        <div class="signature-line">
            <div class="signature-item">
                <div class="line"></div>
                <div class="name">{{ study.author.full_name if study.author else 'Radiólogo' }}</div>
                <div class="role">{{ study.author.role.value if study.author else 'Radiólogo' }}</div>
            </div>
            <div class="signature-item">
                <div class="line"></div>
                <div class="name">Fecha / Hora (Autor)</div>
                <div class="role">{{ study.author_signed_at.strftime('%d/%m/%Y %H:%M') if study.author_signed_at else '—' }}</div>
            </div>
        </div>
        {% if study.reviewer_signed_at %}
        <div class="signature-line" style="margin-top: 20px;">
            <div class="signature-item">
                <div class="line"></div>
                <div class="name">{{ study.reviewer.full_name if study.reviewer else 'Revisor' }}</div>
                <div class="role">{{ study.reviewer.role.value if study.reviewer else 'Revisor' }}</div>
            </div>
            <div class="signature-item">
                <div class="line"></div>
                <div class="name">Fecha / Hora (Revisor)</div>
                <div class="role">{{ study.reviewer_signed_at.strftime('%d/%m/%Y %H:%M') if study.reviewer_signed_at else '—' }}</div>
            </div>
        </div>
        {% endif %}
    </div>
    {% endif %}

    <div class="footer">
        <p>RadReport — Sistema de Reporting Radiológico Offline-first</p>
        <p>Generado el {{ datetime.now().strftime('%d/%m/%Y %H:%M') }} | Este documento tiene validez legal con firma digital X.509 (ONAT Res. 190/2019)</p>
    </div>
</body>
</html>
"""


def generate_study_pdf(study: Study) -> bytes:
    """Generate PDF bytes for a study report"""
    # Create Jinja2 environment
    env = Environment(loader=BaseLoader())
    template = env.from_string(PDF_TEMPLATE)
    
    # Render HTML
    html_content = template.render(
        study=study,
        datetime=datetime,
    )
    
    # Generate PDF with WeasyPrint
    html = HTML(string=html_content)
    css = CSS(string="""
        @font-face {
            font-family: 'DejaVu Sans';
            src: url('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf');
        }
        @font-face {
            font-family: 'DejaVu Sans';
            font-weight: bold;
            src: url('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf');
        }
    """)
    
    pdf_bytes = html.write_pdf(stylesheets=[css])
    return pdf_bytes