"""Adaptador de infraestructura para renderizar Informes Ejecutivos de Auditoria en PDF."""

from io import BytesIO
from typing import Any, Dict, List

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from app.domain.ports import IPDFReportRenderer


class ReportLabPDFRenderer(IPDFReportRenderer):
    """Genera informes ejecutivos ISO/IEC 27001:2022 auditables en PDF."""

    def render_audit_report(self, report_data: Dict[str, Any]) -> bytes:
        buffer = BytesIO()
        doc = SimpleDocTemplate(
            buffer,
            pagesize=A4,
            rightMargin=1.8 * cm,
            leftMargin=1.8 * cm,
            topMargin=1.8 * cm,
            bottomMargin=1.8 * cm,
            title=report_data.get("title", "Informe de Auditoria ISO/IEC 27001:2022"),
        )

        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            "AuditTitle",
            parent=styles["Heading1"],
            fontSize=17,
            textColor=colors.HexColor("#0F172A"),
            spaceAfter=6,
        )
        subtitle_style = ParagraphStyle(
            "AuditSubtitle",
            parent=styles["Normal"],
            fontSize=9.5,
            textColor=colors.HexColor("#475569"),
            spaceAfter=14,
        )
        section_style = ParagraphStyle(
            "AuditSection",
            parent=styles["Heading2"],
            fontSize=12.5,
            textColor=colors.HexColor("#1E3A8A"),
            spaceBefore=12,
            spaceAfter=6,
        )
        body_style = ParagraphStyle(
            "AuditBody",
            parent=styles["Normal"],
            fontSize=9.5,
            leading=13.5,
            textColor=colors.HexColor("#1E293B"),
        )

        elements: List[Any] = []

        # Encabezado
        elements.append(Paragraph(report_data.get("title", "Informe de Auditoria Continua ISO/IEC 27001:2022"), title_style))
        elements.append(
            Paragraph(
                f"Generado: {report_data.get('generated_at', '')} | "
                f"Autor: {report_data.get('generated_by', 'Auditor Lider')} | "
                f"Estandar: ISO/IEC 27001:2022 + Wazuh SIEM + IA",
                subtitle_style,
            )
        )

        # 1. KPIs Globales
        elements.append(Paragraph("1. Resumen de Indicadores Clave (KPIs)", section_style))
        kpi_rows = [
            ["Metrica", "Valor Actual"],
            ["Cumplimiento Global ISO/IEC 27001:2022", f"{report_data.get('compliance_percentage', 0)}%"],
            ["Controles Evaluados", f"{report_data.get('evaluated_controls', 0)} / {report_data.get('total_controls', 93)}"],
            ["Agentes Wazuh Activos", f"{report_data.get('active_agents', 0)} / {report_data.get('total_agents', 0)}"],
            ["Alertas Wazuh (Total / Altas-Criticas)", f"{report_data.get('total_alerts', 0)} / {report_data.get('high_critical_alerts', 0)}"],
            ["Riesgos Registrados (Total / Altos-Criticos)", f"{report_data.get('total_risks', 0)} / {report_data.get('high_critical_risks', 0)}"],
        ]
        kpi_table = Table(kpi_rows, colWidths=[11 * cm, 6 * cm])
        kpi_table.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1E3A8A")),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                    ("FONTSIZE", (0, 0), (-1, -1), 9),
                    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.HexColor("#F8FAFC"), colors.white]),
                    ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
                    ("PADDING", (0, 0), (-1, -1), 6),
                ]
            )
        )
        elements.append(kpi_table)
        elements.append(Spacer(1, 8))

        # 2. Cumplimiento por Tema del Anexo A
        elements.append(Paragraph("2. Cumplimiento por Dominio del Anexo A (ISO/IEC 27001:2022)", section_style))
        theme_rows = [["Codigo", "Dominio", "Evaluados", "Cumplen", "% Cumplimiento"]]
        for th in report_data.get("by_theme", []):
            theme_rows.append(
                [
                    th["theme_code"],
                    th["theme_name"],
                    f"{th['evaluated_controls']}/{th['total_controls']}",
                    str(th["compliant_controls"]),
                    f"{th['compliance_percentage']}%",
                ]
            )
        theme_table = Table(theme_rows, colWidths=[2.2 * cm, 7.3 * cm, 2.5 * cm, 2.2 * cm, 2.8 * cm])
        theme_table.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0F172A")),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                    ("FONTSIZE", (0, 0), (-1, -1), 8.5),
                    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.HexColor("#F8FAFC"), colors.white]),
                    ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
                    ("PADDING", (0, 0), (-1, -1), 5),
                ]
            )
        )
        elements.append(theme_table)
        elements.append(Spacer(1, 8))

        # 3. Evaluacion de Hardening SCA (Wazuh)
        sca_items = report_data.get("sca_policies", [])
        if sca_items:
            elements.append(Paragraph("3. Auditoria Continua de Configuracion (Wazuh SCA / CIS)", section_style))
            sca_rows = [["Agente", "Politica SCA", "Aprobados", "Fallidos", "Score"]]
            for s in sca_items[:10]:
                sca_rows.append(
                    [
                        s.get("agent_name", "-"),
                        s.get("name", "-")[:45],
                        str(s.get("pass_count", 0)),
                        str(s.get("fail_count", 0)),
                        f"{s.get('score', 0)}%",
                    ]
                )
            sca_table = Table(sca_rows, colWidths=[3.2 * cm, 7.3 * cm, 2.2 * cm, 2.1 * cm, 2.2 * cm])
            sca_table.setStyle(
                TableStyle(
                    [
                        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0369A1")),
                        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                        ("FONTSIZE", (0, 0), (-1, -1), 8.5),
                        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
                        ("PADDING", (0, 0), (-1, -1), 5),
                    ]
                )
            )
            elements.append(sca_table)
            elements.append(Spacer(1, 8))

        # 4. Resumen Ejecutivo generado por Inteligencia Artificial (Groq)
        ai_summary = report_data.get("executive_summary") or {}
        elements.append(Paragraph("4. Analisis Ejecutivo Asistido por Inteligencia Artificial", section_style))
        if ai_summary.get("overall_posture"):
            elements.append(Paragraph(f"<b>Postura General:</b> {ai_summary['overall_posture']}", body_style))
            elements.append(Spacer(1, 4))

        for label, key in [
            ("Fortalezas Clave", "key_strengths"),
            ("Brechas Prioritarias", "critical_gaps"),
            ("Hoja de Ruta 30 Dias", "priority_roadmap_30_days"),
        ]:
            items = ai_summary.get(key) or []
            if items:
                elements.append(Paragraph(f"<b>{label}:</b>", body_style))
                for item in items:
                    elements.append(Paragraph(f"• {item}", body_style))
                elements.append(Spacer(1, 4))

        if ai_summary.get("management_conclusion"):
            elements.append(
                Paragraph(f"<b>Conclusion para Alta Direccion:</b> {ai_summary['management_conclusion']}", body_style)
            )

        doc.build(elements)
        return buffer.getvalue()

